import os
from uuid import uuid4

from playwright.sync_api import Page, expect

BASE_URL = os.getenv("BASE_URL", "http://127.0.0.1:5000")


def open_members_page(page: Page) -> None:
    page.goto(BASE_URL)
    page.get_by_role("link", name="Members", exact=True).click()
    expect(page.get_by_role("heading", name="Members", exact=True)).to_be_visible()


def test_add_member_shows_name_and_email_in_table(page: Page) -> None:
    token = uuid4().hex
    name = f"E2E Member {token}"
    email = f"member-{token}@example.com"

    open_members_page(page)
    page.get_by_label("Name", exact=True).fill(name)
    page.get_by_label("Email", exact=True).fill(email)
    page.get_by_role("button", name="Add Member", exact=True).click()

    table = page.get_by_role("table")
    row = table.get_by_role("row").filter(
        has=page.get_by_role("cell", name=name, exact=True)
    )
    expect(row.get_by_role("cell", name=email, exact=True)).to_be_visible()


def test_invalid_email_blocks_member_creation(page: Page) -> None:
    name = f"E2E Invalid Email {uuid4().hex}"

    open_members_page(page)
    page.get_by_label("Name", exact=True).fill(name)
    email_input = page.get_by_label("Email", exact=True)
    email_input.fill("missing-at-sign.example.com")
    page.get_by_role("button", name="Add Member", exact=True).click()

    expect(email_input).to_be_focused()
    assert email_input.evaluate("(input) => input.validity.typeMismatch")
    assert email_input.evaluate("(input) => input.validationMessage")

    page.reload()
    table = page.get_by_role("table")
    expect(table).to_be_visible()
    expect(table.get_by_role("cell", name=name, exact=True)).to_have_count(0)
