import os
from uuid import uuid4

from playwright.sync_api import Page, expect


BASE_URL = os.getenv("BASE_URL", "http://127.0.0.1:5000")


def test_add_book_successfully(page: Page):
    token = uuid4().hex
    title = f"A4 Test Book {token}"
    isbn = f"A4-{token}"

    page.goto(f"{BASE_URL}/ui/books")

    page.get_by_label("Title").fill(title)
    page.get_by_label("Author").fill("James Choi")
    page.get_by_label("ISBN").fill(isbn)
    page.get_by_label("Total Copies").fill("2")

    page.get_by_role("button", name="Add Book").click()

    table = page.get_by_role("table")
    row = table.get_by_role("row").filter(
        has=page.get_by_role("cell", name=title, exact=True)
    )

    expect(row.get_by_role("cell", name=title, exact=True)).to_be_visible()
    expect(row.get_by_role("cell", name="James Choi", exact=True)).to_be_visible()
    expect(row.get_by_role("cell", name=isbn, exact=True)).to_be_visible()


def test_book_zero_copies_is_rejected(page: Page):
    page.goto(f"{BASE_URL}/ui/books")

    copies = page.get_by_label("Total Copies")

    page.get_by_label("Title").fill("Invalid A4 Book")
    page.get_by_label("Author").fill("James Choi")
    page.get_by_label("ISBN").fill("A4-INVALID")
    copies.fill("0")

    page.get_by_role("button", name="Add Book").click()

    assert copies.evaluate("element => element.validity.rangeUnderflow")
    expect(page.get_by_text("Invalid A4 Book", exact=True)).not_to_be_visible()