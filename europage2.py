import time
import pandas as pd
import re
import requests
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from bs4 import BeautifulSoup

# === CONFIGURATION SELENIUM ===
driver_path = "C:/Users/ilias/OneDrive/Bureau/PythonProject/chromedriver-win64/chromedriver.exe"

options = Options()
# options.add_argument("--headless")
driver = webdriver.Chrome(service=Service(driver_path), options=options)
wait = WebDriverWait(driver, 10)

# === CHARGEMENT DES LIENS ===
df_links = pd.read_csv("europages_Contract furniture")
links = df_links["Fiche entreprise"].dropna().unique().tolist()[:1750]

# === FILTRES À EXCLURE ===
DOMAINS_TO_EXCLUDE = [
    "sentry.wixpress.com", "next.wixpress.com", "wixpress.com",
    "noreply", "no-reply", "example.com", "cloudfront.net",
    "fmpub.net", "placeholder.com"
]
FILE_EXTENSIONS = ['.jpg', '.jpeg', '.png', '.gif', '.webp', '.svg']

# === EXTRACTION EMAILS À PARTIR DU SITE WEB ===
def extract_emails_from_website(site_url):
    try:
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/134 Safari/537.36"
        }
        res = requests.get(site_url, headers=headers, timeout=10)
        raw_emails = re.findall(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}", res.text)
        emails = []
        for e in set(raw_emails):
            if any(e.lower().endswith(ext) for ext in FILE_EXTENSIONS):
                continue
            if any(bad in e.lower() for bad in DOMAINS_TO_EXCLUDE):
                continue
            emails.append(e)
        return emails
    except:
        return []

# === SCRAPING PRINCIPAL ===
results = []

for i, url in enumerate(links, 1):
    try:
        print(f"🔄 [{i}/{len(links)}] Visiting: {url}")
        driver.get(url)

        if i == 1:
            input("🕵️ click on enter after passing the robot check...")

        time.sleep(1)
        soup = BeautifulSoup(driver.page_source, "html.parser")

        # === NOM ===
        try:
            name = soup.select_one("a.company-name").get_text(strip=True)
        except:
            name = ""

        # === PAYS ===
        try:
            spans = soup.select("div.flex.gap-1.items-center span")
            country = ""
            for s in spans:
                txt = s.get_text(strip=True)
                if txt and len(txt) > 3 and txt[0].isupper():
                    country = txt
                    break
        except:
            country = ""

        # === SITE WEB ===
        try:
            site = soup.select_one("a.website-button")["href"]
        except:
            site = ""

        # === TÉLÉPHONE === (click puis extraction)
        try:
            phone = ""

            # 1. Cliquer sur le bouton "Phone number"
            phone_button = driver.find_element(By.XPATH, "//button[contains(., 'Phone number')]")
            phone_button.click()
            time.sleep(1)  # Laisse le temps au numéro d'apparaître

            # 2. Récupérer le numéro affiché
            soup = BeautifulSoup(driver.page_source, "html.parser")
            phone_span = soup.find("span", string=re.compile(r"^\+\d{7,}"))
            phone = phone_span.get_text(strip=True) if phone_span else ""

        except Exception as e:
            print(f"❌ no phone number : {e}")
            phone = ""

        # === EMAILS ===
        if site:
            emails = extract_emails_from_website(site)
            if emails:
                for email in emails:
                    results.append({
                        "Name": name,
                        "Country": country,
                        "Phone": phone,
                        "Email": email
                    })
            else:
                # pas d'email, mais on garde le reste
                results.append({
                    "Name": name,
                    "Country": country,
                    "Phone": phone,
                    "Email": ""
                })
        else:
            # pas de site, on garde quand même le téléphone
            results.append({
                "Name": name,
                "Country": country,
                "Phone": phone,
                "Email": ""
            })

        time.sleep(1)

    except Exception as e:
        print(f"⚠️ Erreur sur {url} : {e}")
        continue

# === SAUVEGARDE ===
driver.quit()
df = pd.DataFrame(results).drop_duplicates()
df.to_excel("europages_Contract furniture_with_phone.xlsx", index=False)
print("✅ Done: europages_Contract furniture_with_phone.xlsx")
