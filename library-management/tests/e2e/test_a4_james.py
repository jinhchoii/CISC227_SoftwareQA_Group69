import os

from playwright.sync_api import Page, expect


BASE_URL = os.getenv("BASE_URL", "http://127.0.0.1:5000")


def test_add_book_successfully(page: Page):
    page.goto(f"{BASE_URL}/ui/books")

    page.get_by_label("Title").fill("A4 Test Book")
    page.get_by_label("Author").fill("James Choi")
    page.get_by_label("ISBN").fill("A4-001")
    page.get_by_label("Total Copies").fill("2")

    page.get_by_role("button", name="Add Book").click()

    expect(page.get_by_text("A4 Test Book")).to_be_visible()
    expect(page.get_by_text("James Choi")).to_be_visible()
    expect(page.get_by_text("A4-001")).to_be_visible()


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