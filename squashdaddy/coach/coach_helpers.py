"""Shared constants and helpers for the Squash Daddy coach-side suites."""
import os
import re

from playwright.sync_api import Locator, Page, expect

BASE = os.getenv("BASE_URL", "https://squashdaddy-v2-staging.onrender.com")
LOGIN_URL = f"{BASE}/login"
DASH_URL = f"{BASE}/coach"
INBOX_URL = f"{BASE}/coach/inbox"
ATHLETES_URL = f"{BASE}/coach/clients"
SCHEDULE_URL = f"{BASE}/coach/schedule"
PROGRAMS_URL = f"{BASE}/coach/products"
INVOICES_URL = f"{BASE}/coach/invoices"
PAYOUTS_URL = f"{BASE}/coach/payouts"

NAV = ["Dashboard", "Inbox", "Athletes", "Schedule", "Programs", "Invoices", "Payouts", "My Club"]
TABS = ["All", "Urgent", "Bookings", "Cancellations", "Reschedules", "Makeup", "Payments"]

SEARCH_INPUT = 'input[placeholder*="Search"], input[placeholder*="athlete"], input[placeholder*="search"]'
ERROR_MARKERS = '[class*="error"],[aria-invalid="true"],[role="alert"]'
MONTHS = "Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec"
OPEN_DIALOG = '[role="dialog"][data-state="open"]'


def rx(pattern: str) -> re.Pattern:
    return re.compile(pattern, re.I)


def text(page: Page, value) -> Locator:
    """First element containing the text (string or regex), like cy.contains()."""
    return page.get_by_text(value).first


def clickable(page: Page, value) -> Locator:
    """First button or link containing the text, like cy.contains('button, a', ...)."""
    return page.locator("button, a", has_text=value).first


def body_text(page: Page) -> str:
    return page.locator("body").inner_text()


def has(page: Page, selector: str) -> bool:
    return page.locator(selector).count() > 0


def container_with(page: Page, label, inner_selector: str) -> Locator:
    """Closest ancestor of the label element that also contains `inner_selector`."""
    return (
        text(page, label)
        .locator(f"xpath=ancestor::*[.//{inner_selector}][1]")
        .first
    )


def no_horizontal_scroll(page: Page) -> bool:
    return page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")


def is_overview(period: str | None = None):
    def check(response) -> bool:
        if "/api/coach/overview" not in response.url or response.request.method != "GET":
            return False
        return period is None or f"period={period}" in response.url

    return check


def open_modal(page: Page, trigger: str) -> Locator:
    """Open a schedule modal (Add Session / Block Time) and return the dialog."""
    page.goto(SCHEDULE_URL)
    button = text(page, trigger)
    expect(button).to_be_visible(timeout=15000)
    button.click()
    expect(page.locator(f'{OPEN_DIALOG}, [role="dialog"]').first).to_be_attached(timeout=10000)
    return page.locator('[role="dialog"]').first
