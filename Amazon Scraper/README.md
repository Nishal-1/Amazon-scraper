# Amazon Scraper

A web scraper that captures product search results from [www.amazon.com](https://www.amazon.com) using **Selenium 4** and **BeautifulSoup**.

![](images/csv_results_demo.PNG)

![](images/amazon_page.PNG)

---

## Prerequisites

- **Python 3.10+**
- **Google Chrome** (recommended) or **Microsoft Edge** browser installed
- No manual driver download needed — Selenium Manager handles it automatically

## Installation

```bash
# Clone the repository
git clone https://github.com/your-username/Amazon-Scraper.git
cd Amazon-Scraper

# Install dependencies
pip install -r requirements.txt
```

## Usage

```bash
# Basic usage
python amazon_scraper.py "dell laptop"

# Limit to 5 pages
python amazon_scraper.py "wireless mouse" --pages 5

# Use Edge browser instead of Chrome
python amazon_scraper.py "mechanical keyboard" --browser edge

# Custom output filename
python amazon_scraper.py "gaming monitor" --output monitors.csv

# Show the browser window (disable headless mode)
python amazon_scraper.py "usb hub" --no-headless
```

### CLI Options

| Option | Default | Description |
|---|---|---|
| `search_term` | *(required)* | Product search query |
| `--pages` | `20` | Maximum number of result pages to scrape |
| `--browser` | `chrome` | Browser to use (`chrome` or `edge`) |
| `--output` | auto-generated | Output CSV filename |
| `--no-headless` | `False` | Show the browser window |

## Output

Results are saved to a CSV file with the following columns:

| Column | Description |
|---|---|
| `description` | Product title |
| `price` | Product price (whole number) |
| `rating` | Star rating (e.g. "4.5 out of 5 stars") |
| `review_count` | Number of reviews |
| `url` | Direct link to the product page |

## Tech Stack

- **[Selenium 4](https://www.selenium.dev/)** — Browser automation with built-in driver management
- **[BeautifulSoup 4](https://www.crummy.com/software/BeautifulSoup/)** — HTML parsing (imported for advanced use cases)
- **[lxml](https://lxml.de/)** — Fast XML/HTML parser backend

## Features

- 🌐 Supports **Google Chrome** and **Microsoft Edge**
- 🛡️ **Anti-bot detection** measures (Custom User-Agent, automation flag hiding)
- ⏱️ Smart loading using **WebDriverWait** explicit waits
- 🖥️ **CLI interface** for easy searching and configuration
- 📝 **Structured logging** for tracking progress and errors
- 🆕 Built with Selenium's modern `--headless=new` engine

## License

This project was built for educational purposes and personal use.


