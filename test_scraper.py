from pathlib import Path

import pytest

from scraper import parse_cars, save_csv, to_number

PAGE = Path(__file__).with_name("sample_page.html")


@pytest.fixture
def cars():
    return parse_cars(PAGE.read_text(encoding="utf-8"))


def test_finds_all_cars(cars):
    assert len(cars) == 3


def test_reads_first_car(cars):
    assert cars[0] == {"name": "2022 Honda Civic", "price": 21500, "miles": 18200}


def test_missing_price_is_none(cars):
    assert cars[2]["price"] is None


def test_missing_field_does_not_crash():
    html = '<div class="car"><h2 class="name">Test Car</h2></div>'
    assert parse_cars(html) == [{"name": "Test Car", "price": None, "miles": None}]


@pytest.mark.parametrize("text, expected", [
    ("$21,500", 21500),
    ("18,200 miles", 18200),
    ("Call for price", None),
    ("", None),
])
def test_to_number(text, expected):
    assert to_number(text) == expected


def test_price_with_cents():
    assert to_number("$21,500.00") == 21500


def test_save_csv(tmp_path):
    path = tmp_path / "cars.csv"
    save_csv([{"name": "Test Car", "price": None, "miles": 100}], path)
    assert path.read_text(encoding="utf-8").splitlines() == [
        "name,price,miles",
        "Test Car,,100",
    ]
