import json
import os
import time
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup

# Config

BASE_URL = "https://books.toscrape.com/"
CATEGORY_URL = "https://books.toscrape.com/catalogue/category/books/sequential-art_5/index.html"

MAX_PAGES = 3                 
OUTPUT_DIR = "output"
HTML_BACKUP_DIR = "html_backup"
REQUEST_DELAY = 0.3           

RATING_WORD_TO_NUM = {
    "One": 1,
    "Two": 2,
    "Three": 3,
    "Four": 4,
    "Five": 5,
}

HEADERS = {
    "User-Agent": "Mozilla/5.0 (educational scraping script; contact: example@example.com)"
}

def fetch(url):
    """GET a URL and return (BeautifulSoup, raw_html_text)."""
    resp = requests.get(url, headers=HEADERS, timeout=15)
    resp.raise_for_status()
    resp.encoding = "utf-8"
    return BeautifulSoup(resp.text, "html.parser"), resp.text


def safe_filename(text, max_len=80):
    """Turn a book title into a filesystem-safe filename."""
    keep = "".join(c if c.isalnum() or c in " _-" else "_" for c in text)
    return keep.strip()[:max_len].rstrip("_") or "untitled"


def parse_rating(star_tag):
    """Extract numeric rating (1-5) from the 'star-rating Three' class attribute."""
    classes = star_tag.get("class", [])
    for cls in classes:
        if cls in RATING_WORD_TO_NUM:
            return RATING_WORD_TO_NUM[cls]
    return None

# Core scraping logic

def scrape_category(start_url, max_pages=MAX_PAGES):
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    os.makedirs(HTML_BACKUP_DIR, exist_ok=True)

    books = []
    page_url = start_url
    page_num = 1

    while page_url and page_num <= max_pages:
        print(f"[Page {page_num}] Fetching listing: {page_url}")
        listing_soup, _ = fetch(page_url)

        product_pods = listing_soup.select("article.product_pod")
        print(f"  Found {len(product_pods)} books on this page")

        for pod in product_pods:
            relative_link = pod.h3.a["href"]
            product_url = urljoin(page_url, relative_link)

            time.sleep(REQUEST_DELAY)
            book_soup, book_html = fetch(product_url)

            title = book_soup.h1.get_text(strip=True)
            price = book_soup.select_one("p.price_color").get_text(strip=True)
            availability = book_soup.select_one("p.availability").get_text(strip=True)
            star_tag = book_soup.select_one("p.star-rating")
            star_rating = parse_rating(star_tag)

            # Save raw HTML backup of the product page
            html_path = os.path.join(
                HTML_BACKUP_DIR, f"{safe_filename(title)}.html"
            )
            with open(html_path, "w", encoding="utf-8") as f:
                f.write(book_html)

            books.append(
                {
                    "title": title,
                    "price": price,
                    "availability": availability,
                    "product_page_link": product_url,
                    "star_rating": star_rating,
                }
            )
            print(f"    Saved: {title!r} ({star_rating}★, {price})")

        # Find "next" pagination link
        next_link = listing_soup.select_one("li.next a")
        if next_link:
            page_url = urljoin(page_url, next_link["href"])
            page_num += 1
            time.sleep(REQUEST_DELAY)
        else:
            page_url = None

    return books

# Output writers
def save_json(books, path):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(books, f, indent=2, ensure_ascii=False)

# Entry point
if __name__ == "__main__":
    scraped_books = scrape_category(CATEGORY_URL, MAX_PAGES)

    json_path = os.path.join(OUTPUT_DIR, "sequential_art_books.json")

    save_json(scraped_books, json_path)

    print(f"\nDone. Scraped {len(scraped_books)} books.")
    print(f"  JSON: {json_path}")
    print(f"  HTML backups: {HTML_BACKUP_DIR}/")