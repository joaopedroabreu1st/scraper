import time
import csv
import sys
from datetime import datetime
from dataclasses import dataclass, fields
from typing import Optional
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup
import pandas as pd
from colorama import init, Fore, Style

init(autoreset=True)

BASE_URL = "https://books.toscrape.com/"
REQUEST_DELAY = 0.5  # seconds between page requests
HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/124.0.0.0 Safari/537.36"
    )
}

RATING_MAP = {
    "One": 1,
    "Two": 2,
    "Three": 3,
    "Four": 4,
    "Five": 5,
}


@dataclass
class Product:
    title: str
    price_gbp: float
    rating: int
    availability: str
    url: str


def log_info(message: str) -> None:
    """Print a blue informational message."""
    print(f"{Fore.BLUE}[INFO]{Style.RESET_ALL} {message}")


def log_success(message: str) -> None:
    """Print a green success message."""
    print(f"{Fore.GREEN}[OK]{Style.RESET_ALL}   {message}")


def log_warning(message: str) -> None:
    """Print a yellow warning message."""
    print(f"{Fore.YELLOW}[WARN]{Style.RESET_ALL} {message}")


def log_error(message: str) -> None:
    """Print a red error message."""
    print(f"{Fore.RED}[ERR]{Style.RESET_ALL}  {message}")


def fetch_page(session: requests.Session, url: str) -> Optional[BeautifulSoup]:
    """
    Fetch a page and return a BeautifulSoup object, or None on failure.

    Applies the configured request delay before every fetch.
    """
    time.sleep(REQUEST_DELAY)
    try:
        response = session.get(url, headers=HEADERS, timeout=10)
        response.raise_for_status()
        return BeautifulSoup(response.text, "html.parser")
    except requests.RequestException as exc:
        log_error(f"Failed to fetch {url}: {exc}")
        return None


def parse_product(article: BeautifulSoup, page_url: str) -> Optional[Product]:
    """
    Parse a single product <article> tag into a Product dataclass.

    Returns None if any required field cannot be extracted.
    """
    try:
        title = article.h3.a["title"]

        raw_price = article.select_one("p.price_color").text.strip()
        price_gbp = float(raw_price.replace("£", "").replace("Â", "").strip())

        rating_word = article.p["class"][1]
        rating = RATING_MAP.get(rating_word, 0)

        availability = article.select_one("p.availability").text.strip()

        relative_url = article.h3.a["href"].replace("../", "")
        url = urljoin(BASE_URL + "catalogue/", relative_url)

        return Product(
            title=title,
            price_gbp=price_gbp,
            rating=rating,
            availability=availability,
            url=url,
        )
    except Exception as exc:
        log_warning(f"Skipping product on {page_url}: {exc}")
        return None


def get_next_page_url(soup: BeautifulSoup, current_url: str) -> Optional[str]:
    """
    Return the absolute URL of the next catalogue page, or None if on the last page.
    """
    next_btn = soup.select_one("li.next > a")
    if not next_btn:
        return None
    base = current_url.rsplit("/", 1)[0] + "/"
    return urljoin(base, next_btn["href"])


def scrape_all_products() -> list[Product]:
    """
    Crawl every page of books.toscrape.com and return all scraped products.
    """
    products: list[Product] = []
    session = requests.Session()
    current_url: Optional[str] = BASE_URL
    page_num = 0

    while current_url:
        page_num += 1
        log_info(f"Scraping page {page_num}: {current_url}")

        soup = fetch_page(session, current_url)
        if soup is None:
            log_error(f"Aborting — could not load page {page_num}.")
            break

        articles = soup.select("article.product_pod")
        page_products = [parse_product(a, current_url) for a in articles]
        valid = [p for p in page_products if p is not None]

        products.extend(valid)
        log_success(f"Page {page_num}: {len(valid)}/{len(articles)} products scraped.")

        current_url = get_next_page_url(soup, current_url)

    return products


def build_output_filename() -> str:
    """Return a timestamped CSV filename."""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    return f"products_{timestamp}.csv"


def export_to_csv(products: list[Product], filename: str) -> None:
    """
    Export the product list to a CSV file using pandas for clean formatting.
    """
    column_names = [f.name for f in fields(Product)]
    rows = [[getattr(p, f.name) for f in fields(Product)] for p in products]
    df = pd.DataFrame(rows, columns=column_names)
    df.to_csv(filename, index=False, encoding="utf-8")


def print_summary(products: list[Product], filename: str) -> None:
    """Print a formatted summary of the scraping run."""
    total = len(products)
    avg_price = sum(p.price_gbp for p in products) / total if total else 0
    avg_rating = sum(p.rating for p in products) / total if total else 0

    print()
    print(f"{Fore.CYAN}{'='*52}{Style.RESET_ALL}")
    print(f"{Fore.CYAN}  SCRAPING COMPLETE — SUMMARY{Style.RESET_ALL}")
    print(f"{Fore.CYAN}{'='*52}{Style.RESET_ALL}")
    print(f"  Total products scraped : {Fore.GREEN}{total}{Style.RESET_ALL}")
    print(f"  Average price          : {Fore.GREEN}£{avg_price:.2f}{Style.RESET_ALL}")
    print(f"  Average rating         : {Fore.GREEN}{avg_rating:.2f} / 5{Style.RESET_ALL}")
    print(f"  Output file            : {Fore.GREEN}{filename}{Style.RESET_ALL}")
    print(f"{Fore.CYAN}{'='*52}{Style.RESET_ALL}")
    print()


def main() -> None:
    """Entry point — orchestrates the full scrape-export-summarise pipeline."""
    print()
    print(f"{Fore.CYAN}{'='*52}{Style.RESET_ALL}")
    print(f"{Fore.CYAN}  E-Commerce Price Scraper  |  books.toscrape.com{Style.RESET_ALL}")
    print(f"{Fore.CYAN}{'='*52}{Style.RESET_ALL}")
    print()

    products = scrape_all_products()

    if not products:
        log_error("No products were scraped. Exiting.")
        sys.exit(1)

    filename = build_output_filename()
    export_to_csv(products, filename)
    log_success(f"Data exported to '{filename}'.")

    print_summary(products, filename)


if __name__ == "__main__":
    main()
