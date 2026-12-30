import pytest

from books_scraper import next_page, parse_books, quality_problems, save_csv

# Small made-up page with the same structure as a books.toscrape.com listing.
HTML = """
<article class="product_pod">
  <p class="star-rating Three"></p>
  <h3><a href="x.html" title="A Made-up Book: The Full Title">A Made-up ...</a></h3>
  <p class="price_color">£51.77</p>
  <p class="instock availability">
      In stock
  </p>
</article>
<ul><li class="next"><a href="catalogue/page-2.html">next</a></li></ul>
"""

GOOD = {"title": "Test Book", "price_gbp": 10.0, "rating": 4, "in_stock": True}


def test_reads_one_book():
    assert parse_books(HTML) == [{
        "title": "A Made-up Book: The Full Title",
        "price_gbp": 51.77,
        "rating": 3,
        "in_stock": True,
    }]


def test_next_page_address_is_absolute():
    url = next_page(HTML, "https://books.toscrape.com/")
    assert url == "https://books.toscrape.com/catalogue/page-2.html"


def test_last_page_has_no_next():
    assert next_page("<html></html>", "https://books.toscrape.com/") is None


def test_good_data_has_no_problems():
    assert quality_problems([GOOD]) == []


def test_empty_result_is_a_problem():
    assert quality_problems([]) == ["no books found"]


@pytest.mark.parametrize("field, bad", [("title", " "), ("price_gbp", 0), ("rating", None)])
def test_bad_value_is_reported(field, bad):
    assert len(quality_problems([{**GOOD, field: bad}])) == 1


def test_save_csv(tmp_path):
    path = tmp_path / "books.csv"
    save_csv([GOOD], path)
    assert path.read_text(encoding="utf-8").splitlines() == [
        "title,price_gbp,rating,in_stock",
        "Test Book,10.0,4,True",
    ]
