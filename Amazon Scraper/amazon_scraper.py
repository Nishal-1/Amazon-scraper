"""
    Amazon Web Scraper - Selenium 4.x, BeautifulSoup, CLI
"""
import csv, re, sys, argparse, logging
from time import sleep
from datetime import datetime
from random import uniform

from selenium import webdriver
from selenium.webdriver.chrome.options import Options as ChromeOptions
from selenium.webdriver.edge.options import Options as EdgeOptions
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import NoSuchElementException, TimeoutException, WebDriverException

logging.basicConfig(level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s", stream=sys.stdout)
logger = logging.getLogger(__name__)

USER_AGENT = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36")
BASE_URL = "https://www.amazon.com/s?k={}&ref=nb_sb_noss_1"

CSV_HEADER = [
    "asin","product_name","product_type","brand","color",
    "processor","ram","storage","display","os",
    "battery","camera","dpi","vram","connectivity","refresh_rate",
    "feature_1","feature_2","feature_3",
    "price","original_price","discount","rating","review_count",
    "prime","sponsored","image_url","url",
]

_TYPE_RULES = [
    ("Laptop",     r"\blaptop\b|\bnotebook\b|\bmacbook\b|\bchromebook\b"),
    ("Phone",      r"\bphone\b|\bsmartphone\b|\biphone\b|\bgalaxy\s+[a-z]\d|\bpixel\s+\d|\bmoto\s+[gep]\b|\bmotorola\b|\boneplus\b|\bnokia\b|\boppo\b|\bvivo\b|\brealme\b|\bredmi\b|\bmi\s+\d"),
    ("Tablet",     r"\btablet\b|\bipad\b|\bfire\s+hd\b"),
    ("GPU",        r"\bgpu\b|\bgraphics\s+card\b|\bgeforce\b|\bradeon\b|\brtx\b|\bgtx\b|\barc\b"),
    ("Monitor",    r"\bmonitor\b"),
    ("TV",         r"\b(?:smart\s+)?tv\b|\btelevision\b|\boled\s+tv\b|\bqled\b"),
    ("Mouse",      r"\bgaming\s+mouse\b|\boptical\s+mouse\b|\bwireless\s+mouse\b|\bmouse\b"),
    ("Keyboard",   r"\bkeyboard\b"),
    ("Headphones", r"\bheadphones?\b|\bearbuds?\b|\bearphones?\b|\bheadset\b"),
    ("Speaker",    r"\bspeaker\b|\bsoundbar\b"),
    ("Camera",     r"\b(?:dslr|mirrorless|action\s+cam|gopro|digital\s+camera)\b"),
    ("Printer",    r"\bprinter\b|\bscanner\b"),
    ("Storage",    r"\bexternal\s+(?:ssd|hdd|hard\s+drive)\b|\bflash\s+drive\b|\bsd\s+card\b"),
    ("Charger",    r"\bcharger\b|\bpower\s+bank\b|\bpower\s+adapter\b"),
    ("Smart Home", r"\becho\b|\bamazon\s+echo\b|\bsmart\s+(?:plug|bulb|switch|home)\b|\bgoogle\s+home\b"),
    ("Wearable",   r"\bsmartwatch\b|\bfitbit\b|\bsmart\s+band\b"),
    ("Networking", r"\brouter\b|\bmodem\b|\bwifi\s+extender\b"),
]

def detect_product_type(text):
    if "|" in text: name = text.split("|")[0]
    elif ":" in text and not re.search(r"\d:\d", text): name = text.split(":")[0]
    else: name = text.split(",")[0]
    tl = name.lower()
    for label, pattern in _TYPE_RULES:
        if re.search(pattern, tl): return label
    return "Other"

_SPEC_EXTRACTORS = [
    ("vram",         re.compile(r"\b\d+\s*gb\s+gddr\d*\b|\b\d+\s*gb\s+vram\b|\b\d+gb\s+gddr\d*", re.I)),
    ("ram",          re.compile(r"\b\d+\s*gb\s+(?:ddr\d*|lpddr\d*)\s*(?:ram)?\b|\b\d+\s*gb\s+ram\b|\b\d+gb\s+ram\b", re.I)),
    ("storage",      re.compile(r"\b\d+\s*(?:tb|gb)\s+(?:ssd|nvme|hdd|emmc|ufs|storage|hard\s*drive)\b", re.I)),
    ("processor",    re.compile(
        r"(?:\d+[\s-]cores?\s+)?(?:intel\s+core\s+ultra\s+\d[\w\-]*|intel\s+core\s+[im]\d[\w\-]*"
        r"|intel\s+core\s+\d[\w\-]*|intel\s+(?:celeron|pentium)\s+[\w\-]+"
        r"|amd\s+ryzen\s+\d+\s+(?:pro\s+)?\d+[\w]*|amd\s+ryzen\s+\d+[\w\-]*"
        r"|amd\s+athlon\s+[\w\-]+|apple\s+m\d[\w\s]*|snapdragon\s+[\w\-]+|mediatek\s+[\w\-]+)", re.I)),
    ("display",      re.compile(
        r'\b\d+(?:\.\d+)?\s*(?:"|inch|â€[^a-z]?|â€œ|"|â€)|\bfhd\b|\bqhd\b|\buhd\b|\b2k\b|\b4k\b|\b8k\b'
        r'|\b\d{3,4}\s*x\s*\d{3,4}\b|\boled\b|\bamoled\b|\bips\b|\bqled\b|\btouchscreen\b', re.I)),
    ("os",           re.compile(r"windows\s+\d+|macos\s*\w*|android\s+\d+|ios\s+\d+|chrome\s*os|linux", re.I)),
    ("battery",      re.compile(r"\b\d+\s*mah\b|\b\d+\s*wh\b|\b\d+\s*h(?:ou?r)?\s+battery", re.I)),
    ("camera",       re.compile(r"\b\d+\s*mp\b|\b\d+\s*megapixel", re.I)),
    ("dpi",          re.compile(r"\b\d+[kK]?\s*dpi\b", re.I)),
    ("refresh_rate", re.compile(r"\b\d+\s*hz\b", re.I)),
    ("connectivity", re.compile(r"\bwi-?fi\s*\d*|\bwireless\b|\bwired\b|\bbluetooth\b|\busb[\s-]?c\b", re.I)),
]
_SPEC_NAMES = [n for n,_ in _SPEC_EXTRACTORS]

_COLOR_WORDS = ["classic black","classic white","cloud blue","space gray","rose gold","midnight black",
    "pearl white","titanium black","titanium gray","phantom black","phantom white","graphite",
    "midnight","silver","black","white","gray","grey","blue","red","green","pink","purple",
    "gold","yellow","orange","brown","beige","navy","teal","coral"]

def _extract_color(tokens):
    for i in range(len(tokens)-1,-1,-1):
        tl = tokens[i].lower()
        if len(tokens[i]) < 35 and any(c in tl for c in _COLOR_WORDS):
            return tokens[i], tokens[:i]+tokens[i+1:]
    return "", list(tokens)

def parse_description(text):
    specs = {n:"" for n in _SPEC_NAMES}
    if "|" in text:
        parts = [p.strip() for p in text.split("|") if p.strip()]
        product_name, specs_str = parts[0], ", ".join(parts[1:])
    elif ":" in text and not re.search(r"\d:\d", text):
        name_part, specs_str = text.split(":", 1)
        product_name = name_part.strip()
    else:
        cp = [p.strip() for p in text.split(",") if p.strip()]
        ss = re.compile(r"^\d+\s*(?:GB|TB|MB|GHz|MHz|[Kk]?DPI|mAh|Hz\b|W\b|mm\b|MP\b|inch)|^(?:Windows|Intel|AMD|Ryzen|Apple\s+M|Snapdragon|FHD|QHD|UHD|OLED|AMOLED|4K|2K)", re.I)
        if cp and not ss.search(cp[0]):
            product_name, specs_str = cp[0], ", ".join(cp[1:])
        else:
            product_name, specs_str = text, ""
    specs_str = re.sub(r"\s+[--]\s+", ", ", specs_str)
    tokens = [t.strip() for t in specs_str.split(",") if t.strip() and t.strip().lower() != product_name.lower() and len(t.strip()) > 1]
    color, tokens = _extract_color(tokens)
    unmatched = []
    for token in tokens:
        remaining = token.strip()
        any_match = False
        for name, pat in _SPEC_EXTRACTORS:
            if not specs[name]:
                m = pat.search(remaining)
                if m:
                    specs[name] = m.group(0).strip()
                    remaining = (remaining[:m.start()] + remaining[m.end():]).strip(" ,;-")
                    any_match = True
        if remaining and len(remaining) > 2:
            unmatched.append(remaining)
        elif not any_match:
            unmatched.append(token.strip())
    feats = (unmatched[:3] + ["","",""])[:3]
    specs["feature_1"], specs["feature_2"], specs["feature_3"] = feats
    return product_name, color, specs

_GENERIC_WORDS = {"the","a","an","new","best","top","premium","ultra","pro","plus","max","mini",
    "lite","slim","gaming","wireless","wired","smart","portable","compact","fast","high","low",
    "dual","multi"}

def _infer_brand(product_name):
    words = product_name.split()
    if not words: return ""
    first = words[0]
    if first[0].isdigit() or first.lower() in _GENERIC_WORDS: return ""
    return first if first[0].isupper() else ""

def generate_filename(search_term):
    return "_".join(search_term.split()) + "_" + datetime.now().strftime("%Y%m%d_%H%M%S") + ".csv"

def save_data_to_csv(records, filename):
    with open(filename, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(CSV_HEADER)
        writer.writerows(records)
    logger.info("Saved %d records to %s", len(records), filename)

def create_webdriver(browser="chrome", headless=True):
    options = EdgeOptions() if browser == "edge" else ChromeOptions()
    if headless: options.add_argument("--headless=new")
    options.add_argument("--window-size=1920,1080")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--disable-blink-features=AutomationControlled")
    options.add_argument(f"user-agent={USER_AGENT}")
    options.add_experimental_option("excludeSwitches", ["enable-automation"])
    options.add_experimental_option("useAutomationExtension", False)
    driver = webdriver.Edge(options=options) if browser == "edge" else webdriver.Chrome(options=options)
    driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
    return driver

def generate_url(search_term, page):
    url = BASE_URL.format(search_term.replace(" ", "+"))
    return url + (f"&page={page}" if page > 1 else "")

def _text(card, xpath):
    try: return card.find_element(By.XPATH, xpath).text.strip()
    except NoSuchElementException: return ""

def _content(card, xpath):
    try: return (card.find_element(By.XPATH, xpath).get_attribute("textContent") or "").strip()
    except NoSuchElementException: return ""

def _attr(card, xpath, attr):
    try: return card.find_element(By.XPATH, xpath).get_attribute(attr) or ""
    except NoSuchElementException: return ""

def extract_card_data(card):
    asin = card.get_attribute("data-asin") or ""
    try:
        link = card.find_element(By.XPATH, './/a[contains(@class,"a-text-normal")]')
    except NoSuchElementException:
        try: link = card.find_element(By.XPATH, ".//h2/a")
        except NoSuchElementException: return None
    description = link.text.strip()
    if not description: return None
    url = link.get_attribute("href") or ""
    product_name, color, specs = parse_description(description)
    product_type = detect_product_type(description)
    brand = (_content(card, './/h2[contains(@class,"a-size-mini")]//span[contains(@class,"a-color-base")]')
             or _text(card, './/h2[contains(@class,"a-size-mini")]//span[contains(@class,"a-color-base")]')
             or _infer_brand(product_name))
    whole = _text(card, './/span[@class="a-price-whole"]')
    if whole:
        fraction = _text(card, './/span[@class="a-price-fraction"]')
        price = f"{whole}.{fraction}" if fraction else whole
    else:
        price = _text(card, './/div[contains(@class,"a-color-secondary")]//span[contains(@class,"a-color-base")]') or "N/A"
    original_price = (_content(card, './/span[@data-a-strike="true"]//span[@class="a-offscreen"]')
                      or _content(card, './/span[contains(@class,"a-text-price")]//span[@class="a-offscreen"]'))
    discount = (_text(card, './/span[contains(@class,"savingsPercentage")]')
                or _text(card, './/span[contains(@class,"a-color-price") and string-length(normalize-space(text())) < 8 and contains(text(),"%")]'))
    raw_rating = (_content(card, './/span[@class="a-icon-alt"]')
                  or _attr(card, './/span[contains(@aria-label,"out of 5 stars")]', "aria-label"))
    m = re.search(r"([\d.]+)\s+out of", raw_rating)
    rating = m.group(1) if m else raw_rating.strip()
    raw_rc = _text(card, './/span[contains(@class,"puis-normal-weight-text") and contains(@class,"s-underline-text")]')
    review_count = raw_rc.strip("()") if raw_rc else ""
    try:
        card.find_element(By.XPATH, './/*[contains(@aria-label,"Amazon Prime") or contains(@class,"s-prime") or contains(@class,"a-icon-prime")]')
        prime = "Yes"
    except NoSuchElementException: prime = "No"
    try:
        card.find_element(By.XPATH, './/span[contains(@class,"a-color-secondary") and normalize-space(text())="Sponsored"]')
        sponsored = "Yes"
    except NoSuchElementException:
        try:
            card.find_element(By.XPATH, './/span[contains(@class,"puis-label-popover-default") and normalize-space(text())="Sponsored"]')
            sponsored = "Yes"
        except NoSuchElementException: sponsored = "No"
    image_url = _attr(card, './/img[contains(@class,"s-image")]', "src")
    return (asin, product_name, product_type, brand, color,
            specs["processor"], specs["ram"], specs["storage"], specs["display"], specs["os"],
            specs["battery"], specs["camera"], specs["dpi"], specs["vram"], specs["connectivity"], specs["refresh_rate"],
            specs["feature_1"], specs["feature_2"], specs["feature_3"],
            price, original_price, discount, rating, review_count, prime, sponsored, image_url, url)

def collect_product_cards(driver):
    return driver.find_elements(By.XPATH, '//div[@data-component-type="s-search-result"]')

def wait_for_results(driver, timeout=10):
    try:
        WebDriverWait(driver, timeout).until(EC.presence_of_all_elements_located(
            (By.XPATH, '//div[@data-component-type="s-search-result"]')))
        return True
    except TimeoutException:
        logger.warning("Timed out waiting for results.")
        return False

def sleep_random(min_sec=0.5, max_sec=2.5):
    sleep(uniform(min_sec, max_sec))

def run(search_term, max_pages=20, browser="chrome", headless=True, output=None):
    filename = output or generate_filename(search_term)
    logger.info("Starting scrape for '%s' (up to %d pages)", search_term, max_pages)
    logger.info("Launching %s browser (headless=%s)...", browser, headless)
    try:
        driver = create_webdriver(browser=browser, headless=headless)
    except WebDriverException as exc:
        logger.error("Could not start browser: %s", exc)
        logger.error("Make sure Chrome is installed and chromedriver matches your Chrome version.")
        logger.error("Or try: python amazon_scraper.py TERM --browser edge")
        return []
    except Exception as exc:
        logger.error("Unexpected error starting browser: %s", exc)
        return []
    records = []
    try:
        for page in range(1, max_pages + 1):
            url = generate_url(search_term, page)
            logger.info("Page %d: %s", page, url)
            try: driver.get(url)
            except WebDriverException as exc:
                logger.error("Failed to load page %d: %s", page, exc)
                continue
            if not wait_for_results(driver):
                logger.warning("No results on page %d - stopping.", page)
                break
            cards = collect_product_cards(driver)
            page_count = 0
            for card in cards:
                record = extract_card_data(card)
                if record:
                    records.append(record)
                    page_count += 1
            logger.info("Extracted %d products from page %d", page_count, page)
            sleep_random()
    except KeyboardInterrupt:
        logger.info("Scraping interrupted by user.")
    finally:
        driver.quit()
    if records:
        save_data_to_csv(records, filename)
    else:
        logger.warning("No records were scraped.")
    logger.info("Finished - scraped %d records for '%s'", len(records), search_term)
    return records

def parse_args():
    p = argparse.ArgumentParser(description="Amazon Product Scraper")
    p.add_argument("search_term", help="Search query, e.g. laptop")
    p.add_argument("--pages", type=int, default=20, help="Max pages (default 20)")
    p.add_argument("--browser", choices=["chrome", "edge"], default="chrome")
    p.add_argument("--output", default=None, help="Output CSV filename")
    p.add_argument("--no-headless", action="store_true", help="Show browser window")
    return p.parse_args()

if __name__ == "__main__":
    args = parse_args()
    run(search_term=args.search_term, max_pages=args.pages,
        browser=args.browser, headless=not args.no_headless, output=args.output)
