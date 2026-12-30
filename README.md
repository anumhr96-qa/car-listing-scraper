# Car Listing Scraper (Demo Project)

Two small scrapers with pytest checks.

## Car listings

`scraper.py` reads car name, price and miles from a saved sample page, with checks
for missing or unreadable fields. Results are saved to `cars.csv`. The sample data is made up.

## Live website

`books_scraper.py` downloads the first 3 pages of https://books.toscrape.com, a public site
made for scraping practice. It saves title, price, rating and stock status to `books.csv`
and checks the data for empty titles, bad prices and bad ratings.

## Run

    pip install -r requirements.txt
    python scraper.py
    python books_scraper.py
    pytest

GitHub Actions runs the tests and the live scraper on every push.
