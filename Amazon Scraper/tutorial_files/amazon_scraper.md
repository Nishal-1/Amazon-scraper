
# How I Built This Amazon Web Scraper (Selenium 4)
The goal of this project was to build a robust web scraper that extracts product search results from www.amazon.com. 

## Prerequisites
Some basic working knowledge of [Selenium](https://www.selenium.dev/) and [BeautifulSoup](https://www.crummy.com/software/BeautifulSoup/) is assumed. **Selenium 4** includes Selenium Manager, which automatically downloads the correct browser driver — no manual driver download required.

### Install Dependencies
```bash
pip install selenium beautifulsoup4 lxml
```

## Startup the WebDriver
To begin, import the required project libraries:
```python
import csv
from selenium import webdriver
from selenium.webdriver.chrome.options import Options as ChromeOptions
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from bs4 import BeautifulSoup
```

Initialize an instance of the WebDriver:
```python
# Google Chrome (recommended)
options = ChromeOptions()
options.add_argument("--headless=new")       # new headless mode (full browser engine)
options.add_argument("--window-size=1920,1080")
driver = webdriver.Chrome(options=options)

# Microsoft Edge (alternative)
from selenium.webdriver.edge.options import Options as EdgeOptions
options = EdgeOptions()
options.add_argument("--headless=new")
driver = webdriver.Edge(options=options)
```

> **What changed?** In Selenium 3 you needed `msedge.selenium_tools` for Edge and `options.headless = True`. In Selenium 4, Edge and Chrome are built-in, and the new headless mode is `--headless=new`.

Now that the WebDriver has started, navigate to Amazon's website:
```python
url = 'https://www.amazon.com'
driver.get(url)
```

## Perform a product search
There are a few ways to conduct a product search. The first is to automate the browser by finding the input element, inserting the search text, and sending a RETURN key command. However, this kind of automation is unnecessarily complex and creates potential for failure. Instead, we can embed the search term directly into the URL.

The search URL for "ultrawide monitor" looks like this:
```
https://www.amazon.com/s?k=ultrawide+monitor&ref=nb_sb_noss_2
```

Let's define a function to generate this URL:
```python
def get_url(search_text):
    """Generate a URL from search text."""
    template = 'https://www.amazon.com/s?k={}&ref=nb_sb_noss_1'
    search_term = search_text.replace(' ', '+')
    return template.format(search_term)
```

Now try it out:
```python
url = get_url('ultrawide monitor')
driver.get(url)
```
This should navigate to the ultrawide monitor search results.

## Survey page content and structure
Next, survey the page content and structure. The key observations:
- There are sponsored results mixed with actual results
- There are sections that are obviously ads
- There are multiple pages of results to navigate

## Extract collection
We want to extract all product cards from the page. In Selenium 4, we use the `find_elements()` method with `By` locators:

```python
# Selenium 4 syntax (modern)
cards = driver.find_elements(By.XPATH, '//div[@data-component-type="s-search-result"]')
```

> **What changed?** The old `find_elements_by_xpath(...)` method is deprecated and removed. Use `find_elements(By.XPATH, ...)` instead. This applies to all locator strategies:
>
> | Old (Removed) | New (Selenium 4) |
> |---|---|
> | `find_element_by_xpath(x)` | `find_element(By.XPATH, x)` |
> | `find_element_by_id(x)` | `find_element(By.ID, x)` |
> | `find_element_by_css_selector(x)` | `find_element(By.CSS_SELECTOR, x)` |
> | `find_elements_by_xpath(x)` | `find_elements(By.XPATH, x)` |

Alternatively, you can use BeautifulSoup for more resilient parsing:
```python
soup = BeautifulSoup(driver.page_source, 'html.parser')
results = soup.find_all('div', {'data-component-type': 's-search-result'})
```

## Prototype the record
Now let's prototype extracting data from a single card. Using Selenium 4 syntax:
```python
card = cards[0]

# Description and URL
link = card.find_element(By.XPATH, './/h2/a')
description = link.text.strip()
url = link.get_attribute('href')
```

For the price:
```python
try:
    price = card.find_element(By.XPATH, './/span[@class="a-price-whole"]').text
except Exception:
    price = None
```

For the rating and review count:
```python
try:
    rating_el = card.find_element(By.XPATH, './/span[contains(@aria-label, "out of")]')
    rating = rating_el.get_attribute('aria-label')
except Exception:
    rating = ''

try:
    review_el = card.find_element(
        By.XPATH,
        './/span[contains(@aria-label, "out of")]/following-sibling::span'
    )
    review_count = review_el.get_attribute('aria-label')
except Exception:
    review_count = ''
```

## Generalize the pattern
Now let's generalize the extraction into a reusable function with proper error handling:

```python
from selenium.common.exceptions import NoSuchElementException

def extract_card_data(card):
    """Extract and return data from a single search result card."""

    # Description and URL
    try:
        link = card.find_element(By.XPATH, './/h2/a')
        description = link.text.strip()
        url = link.get_attribute('href')
    except NoSuchElementException:
        return None

    # Price (skip items without a price)
    try:
        price = card.find_element(By.XPATH, './/span[@class="a-price-whole"]').text
    except NoSuchElementException:
        return None

    # Rating
    try:
        rating_el = card.find_element(By.XPATH, './/span[contains(@aria-label, "out of")]')
        rating = rating_el.get_attribute('aria-label')
    except NoSuchElementException:
        rating = ''

    # Review count
    try:
        review_el = card.find_element(
            By.XPATH,
            './/span[contains(@aria-label, "out of")]/following-sibling::span'
        )
        review_count = review_el.get_attribute('aria-label')
    except NoSuchElementException:
        review_count = ''

    return description, price, rating, review_count, url
```

Apply it to all cards:
```python
records = []
cards = driver.find_elements(By.XPATH, '//div[@data-component-type="s-search-result"]')

for card in cards:
    record = extract_card_data(card)
    if record:
        records.append(record)
```

## Getting the next page
Amazon allows a maximum of 20 pages of search results. We can add a `page` query parameter to the URL. Let's update our URL function:

```python
def get_url(search_text):
    """Generate a URL from search text."""
    template = 'https://www.amazon.com/s?k={}&ref=nb_sb_noss_1'
    search_term = search_text.replace(' ', '+')
    url = template.format(search_term)
    url += '&page={}'
    return url
```

## Using explicit waits (best practice)
Instead of using `sleep()` to wait for pages to load, Selenium 4 provides explicit waits:

```python
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException

def wait_for_results(driver, timeout=10):
    """Wait until product cards are present on the page."""
    try:
        WebDriverWait(driver, timeout).until(
            EC.presence_of_all_elements_located(
                (By.XPATH, '//div[@data-component-type="s-search-result"]')
            )
        )
        return True
    except TimeoutException:
        return False
```

## Anti-bot detection (important!)
Amazon has aggressive bot detection. Add these options to avoid being blocked:

```python
options = ChromeOptions()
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

# Hide the webdriver flag
driver.execute_script(
    "Object.defineProperty(navigator, 'webdriver', {get: () => undefined})"
)
```

## Putting it all together

```python
"""
    Amazon Web Scraper (Selenium 4)
"""
import csv
import logging
from random import uniform
from time import sleep

from selenium import webdriver
from selenium.webdriver.chrome.options import Options as ChromeOptions
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import (
    NoSuchElementException,
    TimeoutException,
    WebDriverException,
)

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
)


def get_url(search_text):
    """Generate a URL from search text."""
    template = 'https://www.amazon.com/s?k={}&ref=nb_sb_noss_1'
    search_term = search_text.replace(' ', '+')
    url = template.format(search_term)
    url += '&page={}'
    return url


def extract_card_data(card):
    """Extract and return data from a single search result card."""
    try:
        link = card.find_element(By.XPATH, './/h2/a')
        description = link.text.strip()
        url = link.get_attribute('href')
    except NoSuchElementException:
        return None

    try:
        price = card.find_element(By.XPATH, './/span[@class="a-price-whole"]').text
    except NoSuchElementException:
        return None

    try:
        rating_el = card.find_element(By.XPATH, './/span[contains(@aria-label, "out of")]')
        rating = rating_el.get_attribute('aria-label')
    except NoSuchElementException:
        rating = ''

    try:
        review_el = card.find_element(
            By.XPATH,
            './/span[contains(@aria-label, "out of")]/following-sibling::span'
        )
        review_count = review_el.get_attribute('aria-label')
    except NoSuchElementException:
        review_count = ''

    return description, price, rating, review_count, url


def create_webdriver():
    """Create a Chrome WebDriver with anti-detection measures."""
    options = ChromeOptions()
    options.add_argument("--headless=new")
    options.add_argument("--window-size=1920,1080")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--disable-blink-features=AutomationControlled")
    options.add_argument(f"user-agent={USER_AGENT}")
    options.add_experimental_option("excludeSwitches", ["enable-automation"])
    options.add_experimental_option("useAutomationExtension", False)

    driver = webdriver.Chrome(options=options)
    driver.execute_script(
        "Object.defineProperty(navigator, 'webdriver', {get: () => undefined})"
    )
    return driver


def main(search_term):
    """Run main program routine."""
    driver = create_webdriver()
    records = []
    url = get_url(search_term)

    for page in range(1, 21):
        logger.info("Scraping page %d...", page)

        try:
            driver.get(url.format(page))
        except WebDriverException as exc:
            logger.error("Failed to load page %d: %s", page, exc)
            continue

        # Wait for results to load
        try:
            WebDriverWait(driver, 10).until(
                EC.presence_of_all_elements_located(
                    (By.XPATH, '//div[@data-component-type="s-search-result"]')
                )
            )
        except TimeoutException:
            logger.warning("No results on page %d — stopping.", page)
            break

        cards = driver.find_elements(
            By.XPATH, '//div[@data-component-type="s-search-result"]'
        )
        for card in cards:
            record = extract_card_data(card)
            if record:
                records.append(record)

        sleep(uniform(0.5, 2.5))  # random delay

    driver.quit()

    # Save results
    with open('results.csv', 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['Description', 'Price', 'Rating', 'ReviewCount', 'Url'])
        writer.writerows(records)

    logger.info("Scraped %d records for '%s'", len(records), search_term)


# Run the main program
main('ultrawide monitor')
```
