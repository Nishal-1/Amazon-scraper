# Amazon Scraper

A web scraper built with Python and Selenium that collects product data from Amazon search results. You can search for any product and it saves everything to a CSV file.

![](images/csv_results_demo.PNG)

![](images/amazon_page.PNG)

---

## Requirements

- Python 3.8+
- Google Chrome or Microsoft Edge
- Selenium (`pip install selenium`)

## Installation

```bash
git clone https://github.com/Nishal-1/Amazon-scraper.git
cd Amazon-scraper
pip install -r requirements.txt
```

## How to Use

```bash
# Basic search
python amazon_scraper.py "gaming laptop"

# Limit pages
python amazon_scraper.py "wireless mouse" --pages 3

# Use Edge browser (easier on Windows, no extra setup)
python amazon_scraper.py "iphone" --browser edge

# Deep mode - visits each product page to fill in all details
python amazon_scraper.py "gaming laptop" --deep --pages 2

# Show the browser while it runs
python amazon_scraper.py "headphones" --no-headless

# Custom output file name
python amazon_scraper.py "rtx 4090" --output gpu.csv
```

### Options

| Option | Default | Description |
|---|---|---|
| `search_term` | required | What you want to search |
| `--pages` | 20 | How many pages to scrape |
| `--browser` | chrome | chrome or edge |
| `--output` | auto | CSV file name |
| `--no-headless` | off | Show the browser window |
| `--deep` | off | Visit each product page for full details |

## What Gets Saved

Each product is saved as a row in a CSV file with these columns:

| Column | What it contains |
|---|---|
| `asin` | Amazon product ID |
| `product_name` | Product name |
| `product_type` | Laptop, Phone, Mouse, GPU, etc. |
| `brand` | Brand name |
| `color` | Color of the product |
| `processor` | CPU info |
| `ram` | RAM size |
| `storage` | Storage size |
| `display` | Screen size and type |
| `os` | Operating system |
| `battery` | Battery capacity |
| `camera` | Camera megapixels |
| `dpi` | DPI (for mice) |
| `vram` | GPU memory |
| `connectivity` | Wireless, Wired, Bluetooth, Wi-Fi |
| `refresh_rate` | Screen refresh rate in Hz |
| `feature_1/2/3` | Extra specs (works for any product type) |
| `currency` | INR, USD, GBP, etc. |
| `price` | Price as a number |
| `original_price` | Original price before discount |
| `discount` | Discount percentage |
| `rating` | Star rating |
| `review_count` | Number of reviews |
| `prime` | Yes or No |
| `sponsored` | Yes or No |
| `image_url` | Product image link |
| `url` | Product page link |
| `search_term` | What was searched |
| `scraped_date` | Date it was scraped |

Columns that don't apply to a product are left blank. For example, `dpi` will be blank for laptops and `processor` will be blank for books.

## Deep Mode

By default the scraper only reads from the search results page which is fast but sometimes leaves some columns blank.

With `--deep` it opens every product page individually and pulls the full specs from Amazon's details table. This fills in all the missing columns but takes longer (around 3-4 seconds per product).

```bash
python amazon_scraper.py "laptop" --pages 2 --deep
```

## Notes

- If you get no results, Amazon might be blocking the request. Try running with `--no-headless` to see what the browser is showing.
- On Windows, using `--browser edge` is the easiest option since Edge comes pre-installed and doesn't need a separate driver.
- The scraper adds random delays between requests to avoid getting blocked.

## License

Built for learning and personal use.
