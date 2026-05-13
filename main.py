import argparse
import sys

from scraper import scrape
from scraper.console import log_error, log_success, print_banner, print_summary
from scraper.exporter import OutputFormat, build_output_path, export
from scraper.models import ScrapingResult


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Scrape product data from books.toscrape.com",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument(
        "--max-pages",
        type=int,
        default=None,
        metavar="N",
        help="Stop after N pages (default: all 50)",
    )
    parser.add_argument(
        "--format",
        choices=["csv", "json", "excel"],
        default="csv",
        dest="fmt",
        help="Output file format",
    )
    parser.add_argument(
        "--output-dir",
        default=".",
        metavar="DIR",
        help="Directory to write the output file",
    )
    parser.add_argument(
        "--min-price",
        type=float,
        default=None,
        metavar="PRICE",
        help="Keep only products priced >= PRICE",
    )
    parser.add_argument(
        "--max-price",
        type=float,
        default=None,
        metavar="PRICE",
        help="Keep only products priced <= PRICE",
    )
    parser.add_argument(
        "--min-rating",
        type=int,
        choices=[1, 2, 3, 4, 5],
        default=None,
        metavar="STARS",
        help="Keep only products with rating >= STARS",
    )
    return parser


def _apply_filters(result: ScrapingResult, args: argparse.Namespace) -> ScrapingResult:
    products = result.products
    if args.min_price is not None:
        products = [p for p in products if p.price_gbp >= args.min_price]
    if args.max_price is not None:
        products = [p for p in products if p.price_gbp <= args.max_price]
    if args.min_rating is not None:
        products = [p for p in products if p.rating >= args.min_rating]
    return ScrapingResult(
        products=products,
        pages_scraped=result.pages_scraped,
        pages_failed=result.pages_failed,
    )


def main() -> None:
    args = _build_parser().parse_args()
    print_banner()

    result = scrape(max_pages=args.max_pages)
    result = _apply_filters(result, args)

    if not result.products:
        log_error("No products match the given filters. Exiting.")
        sys.exit(1)

    output_path = build_output_path(args.output_dir, args.fmt)
    export(result.products, output_path, args.fmt)
    log_success(f"Data exported to '{output_path}'.")

    print_summary(result, output_path)


if __name__ == "__main__":
    main()
