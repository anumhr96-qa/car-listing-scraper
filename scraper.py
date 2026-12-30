"""Read car name, price and miles from a saved dealer page."""
import csv
import re
from pathlib import Path

from bs4 import BeautifulSoup


def to_number(text):
    """Turn '$21,500.00' into 21500. Return None if there are no digits."""
    match = re.search(r"\d[\d,]*", text)
    return int(match.group().replace(",", "")) if match else None


def read_text(card, selector):
    """Return the text of one field, or '' if the field is missing."""
    element = card.select_one(selector)
    return element.get_text(strip=True) if element else ""


def parse_cars(html):
    """Return one dictionary per car on the page."""
    soup = BeautifulSoup(html, "html.parser")
    cars = []
    for card in soup.select("div.car"):
        cars.append({
            "name": read_text(card, ".name"),
            "price": to_number(read_text(card, ".price")),
            "miles": to_number(read_text(card, ".miles")),
        })
    return cars


def save_csv(cars, path):
    """Write the cars to a CSV file. A missing value becomes an empty cell."""
    with open(path, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=["name", "price", "miles"])
        writer.writeheader()
        writer.writerows(cars)


if __name__ == "__main__":
    page = Path(__file__).with_name("sample_page.html")
    cars = parse_cars(page.read_text(encoding="utf-8"))
    save_csv(cars, "cars.csv")
    print(f"Saved {len(cars)} cars to cars.csv")
