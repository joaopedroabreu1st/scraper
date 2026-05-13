# E-Commerce Price Scraper

> A production-quality Python web scraper that extracts product data from e-commerce sites and exports clean, analysis-ready reports — built as a portfolio demonstration of professional scraping practices.

---

## Problem

Manually tracking prices across hundreds of products is time-consuming and error-prone. Businesses need automated, reliable data pipelines to monitor competitors, conduct market research, and feed pricing engines — but most off-the-shelf tools are expensive or inflexible.

## Solution

This scraper crawls **all 50 pages** of [books.toscrape.com](https://books.toscrape.com/) (a legal sandbox that mirrors real e-commerce structure), extracts structured product data, and writes a timestamped report in seconds — ready for Excel, Google Sheets, or any analytics pipeline.

---

## Features

- **Full pagination** — automatically follows every "next" link until the catalogue ends
- **Retry with backoff** — up to 3 retries with exponential backoff on failed requests
- **Resilient parsing** — bad or malformed products are skipped with a warning; the run never crashes
- **Multiple export formats** — CSV, JSON, or Excel (`.xlsx`)
- **CLI filters** — filter results by price range and star rating before export
- **Colored terminal output** — blue progress, green success, red errors, yellow warnings
- **Run summary** — total products, pages scraped, average price, average rating
- **Polite scraping** — 0.5 s delay between requests + realistic User-Agent header
- **Type-annotated, PEP 8 compliant** — production-grade code quality throughout

---

## Tech Stack

| Tool | Purpose |
|------|---------|
| `Python 3.10+` | Core language |
| `requests` | HTTP client |
| `BeautifulSoup4` | HTML parsing |
| `pandas` | DataFrame + CSV/Excel export |
| `openpyxl` | Excel file writer |
| `colorama` | Cross-platform terminal colours |
| `lxml` | Fast HTML parser backend |

---

## Installation

```bash
# 1. Clone the repository
git clone https://github.com/YOUR_USERNAME/ecommerce-price-scraper.git
cd ecommerce-price-scraper

# 2. Create and activate a virtual environment
python -m venv venv

# Windows
venv\Scripts\activate

# macOS / Linux
source venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt
```

---

## Usage

```bash
# Scrape all pages, export to CSV (default)
python main.py

# Export as JSON
python main.py --format json

# Export as Excel
python main.py --format excel

# Scrape only the first 5 pages
python main.py --max-pages 5

# Filter: books priced between £10 and £30, rated 4 stars or above
python main.py --min-price 10 --max-price 30 --min-rating 4

# Save output to a specific directory
python main.py --output-dir ./data

# Combine flags
python main.py --format excel --min-rating 5 --output-dir ./data
```

### All CLI options

| Flag | Default | Description |
|------|---------|-------------|
| `--format` | `csv` | Output format: `csv`, `json`, `excel` |
| `--max-pages N` | all | Stop after N pages |
| `--output-dir DIR` | `.` | Directory to write the output file |
| `--min-price PRICE` | — | Keep only products priced >= PRICE |
| `--max-price PRICE` | — | Keep only products priced <= PRICE |
| `--min-rating STARS` | — | Keep only products with rating >= STARS (1–5) |

---

## Sample Terminal Output

```
====================================================
  E-Commerce Price Scraper  |  books.toscrape.com
====================================================

[INFO] Scraping page 1: https://books.toscrape.com/
[OK]   Page 1: 20/20 products
[INFO] Scraping page 2: https://books.toscrape.com/catalogue/page-2.html
[OK]   Page 2: 20/20 products
...
[OK]   Page 50: 20/20 products
[OK]   Data exported to 'products_20260508_143022.csv'.

====================================================
  SCRAPING COMPLETE
====================================================
  Total products   : 1000
  Pages scraped    : 50
  Pages failed     : 0
  Average price    : £35.07
  Average rating   : 2.99 / 5
  Output file      : products_20260508_143022.csv
====================================================
```

---

## CSV / Excel Output Schema

| Column | Type | Example |
|--------|------|---------|
| `title` | string | A Light in the Attic |
| `price_gbp` | float | 51.77 |
| `rating` | int (1–5) | 3 |
| `availability` | string | In stock |
| `url` | string | https://books.toscrape.com/catalogue/... |

---

## Project Structure

```
ecommerce-price-scraper/
├── scraper/
│   ├── __init__.py     # public API: scrape()
│   ├── config.py       # constants and configuration
│   ├── models.py       # Product and ScrapingResult dataclasses
│   ├── console.py      # colored logging and summary output
│   ├── client.py       # HTTP session with retry + backoff
│   ├── parser.py       # HTML parsing logic
│   ├── crawler.py      # pagination loop
│   └── exporter.py     # CSV / JSON / Excel export
├── main.py             # CLI entry point (argparse)
├── requirements.txt    # pinned dependencies
├── README.md           # this file
└── .gitignore
```

---

## Use Cases

- **Price monitoring** — schedule recurring runs to track competitor pricing over time
- **Market research** — aggregate product catalogues for category-level analysis
- **Data pipelines** — feed clean output into Excel, Power BI, or Tableau dashboards
- **E-commerce analytics** — combine with SQL or pandas to surface pricing insights
- **Portfolio / learning** — demonstrates production scraping patterns for client projects

---

## Author

**João Pedro Abreu**  
Computer Science Student at UNIFEG  
Python Developer specialised in Web Scraping & Automation

> Open to freelance projects on [Upwork](https://www.upwork.com/). If you need reliable, production-quality scrapers or automation scripts, let's talk.

---

## License

This project is licensed under the [MIT License](https://opensource.org/licenses/MIT) — use it freely, modify it, ship it.
