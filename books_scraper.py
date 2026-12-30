"""Scrape book title, price, rating and stock status from books.toscrape.com."""
import csv
import sys
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup

START_URL = "https://books.toscrape.com/"
RATINGS = {"One": 1, "Two": 2, "Three": 3, "Four": 4, "Five": 5}
FIELDS = ["title", "price_gbp", "rating", "in_stock"]


def parse_books(html):
    """Return one dictionary per book on a listing page."""
    soup = BeautifulSoup(html, "html.parser")
    books = []
    for card in soup.select("article.product_pod"):
        stars = card.select_one("p.star-rating")["class"][-1]
        books.append({
            "title": card.select_one("h3 a")["title"],
            "price_gbp": float(card.select_one(".price_color").get_text().strip().lstrip("£")),
            "rating": RATINGS.get(stars),
            "in_stock": "In stock" in card.select_one(".availability").get_text(),
        })
    return books


def next_page(html, current_url):
    """Return the address of the next page, or None on the last page."""
    link = BeautifulSoup(html, "html.parser").select_one("li.next a")
    return urljoin(current_url, link["href"]) if link else None


def scrape(max_pages=3):
    """Download up to max_pages listing pages and return all their books."""
    url, books, pages = START_URL, [], 0
    while url and pages < max_pages:
        response = requests.get(url, timeout=20)
        response.raise_for_status()
        response.encoding = "utf-8"
        found = parse_books(response.text)
        books += found
        pages += 1
        print(f"Page {pages}: {len(found)} books from {url}")
        url = next_page(response.text, url)
    return books


def quality_problems(books):
    """Return a list of data quality problems. An empty list means all good."""
    if not books:
        return ["no books found"]
    problems = []
    for row, book in enumerate(books, start=1):
        if not book["title"].strip():
            problems.append(f"row {row}: empty title")
        if book["price_gbp"] <= 0:
            problems.append(f"row {row}: price is not positive")
        if book["rating"] not in range(1, 6):
            problems.append(f"row {row}: rating is not 1 to 5")
    return problems


def save_csv(books, path):
    """Write the books to a CSV file."""
    with open(path, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(books)


if __name__ == "__main__":
    books = scrape()
    save_csv(books, "books.csv")
    print(f"Saved {len(books)} books to books.csv")
    problems = quality_problems(books)
    print(f"Data quality problems: {len(problems)}")
    for problem in problems:
        print(problem)
    sys.exit(1 if problems else 0)
