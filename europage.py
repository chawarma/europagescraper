import time
import pandas as pd
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By

# CONFIG
driver_path = "C:/Users/ilias/OneDrive/Bureau/PythonProject/chromedriver-win64/chromedriver.exe"
options = Options()
driver = webdriver.Chrome(service=Service(driver_path), options=options)

all_links = []

# LOOP SUR 50 PAGES EN CHANGANT L'URL
for page in range(1, 52):
    print(f"🔄 Scraping page {page}...")
    url = f"https://www.europages.co.uk/en/search/page/{page}?q=Contract furniture"
    driver.get(url)
    time.sleep(5)

    # Scroll (optionnel)
    for _ in range(2):
        driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
        time.sleep(1)

    # EXTRAIRE LES BLOCS
    company_blocks = driver.find_elements(By.CSS_SELECTOR, 'div[data-test="company"]')

    for block in company_blocks:
        try:
            link = block.find_element(By.CSS_SELECTOR, 'a.text-navy-100').get_attribute("href")
            if link:
                all_links.append(link)
        except:
            continue

driver.quit()

# SUPPRIMER LES DOUBLONS
all_links = list(set(all_links))

# SAUVEGARDE
df = pd.DataFrame(all_links, columns=["Fiche entreprise"])
df.to_csv("europages_Contract furniture", index=False)
print(f"✅ {len(all_links)} links extracted and saved in 'europages_hotel furniture.csv'")
