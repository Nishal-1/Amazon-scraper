"""Debug script to check what Amazon returns."""
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
import time

options = Options()
options.add_argument("--headless=new")
options.add_argument("--window-size=1920,1080")
options.add_argument("--disable-blink-features=AutomationControlled")
options.add_argument(
    "user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
)
options.add_experimental_option("excludeSwitches", ["enable-automation"])
options.add_experimental_option("useAutomationExtension", False)

driver = webdriver.Chrome(options=options)
driver.execute_script(
    "Object.defineProperty(navigator, 'webdriver', {get: () => undefined})"
)
driver.get("https://www.amazon.com/s?k=dell+laptop&ref=nb_sb_noss_1")
time.sleep(5)

print("PAGE TITLE:", driver.title)
print("URL:", driver.current_url)
print("PAGE LENGTH:", len(driver.page_source))

src = driver.page_source.lower()
if "captcha" in src:
    print(">>> CAPTCHA DETECTED <<<")
if "robot" in src:
    print(">>> ROBOT CHECK DETECTED <<<")
if "not a robot" in src:
    print(">>> NOT-A-ROBOT CHECK <<<")

cards = driver.find_elements(By.XPATH, '//div[@data-component-type="s-search-result"]')
print("PRODUCT CARDS FOUND:", len(cards))

alt = driver.find_elements(By.CSS_SELECTOR, ".s-result-item")
print("ALT (.s-result-item):", len(alt))

with open("debug_page.html", "w", encoding="utf-8") as f:
    f.write(driver.page_source)
print("Saved page source to debug_page.html")

driver.quit()
