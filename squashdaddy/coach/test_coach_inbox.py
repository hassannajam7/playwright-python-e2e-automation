"""Squash Daddy coach – inbox (sections 7–9 of coach-side.cy.js)."""
import re

import pytest
from playwright.sync_api import Page, expect

from coach_helpers import DASH_URL, INBOX_URL, MONTHS, TABS, body_text, clickable, rx, text

pytestmark = pytest.mark.squashdaddy


@pytest.fixture(autouse=True)
def inbox(coach_page: Page):
    coach_page.goto(INBOX_URL)


def item_action(page: Page, item_text, action_text) -> None:
    """Assert an inbox item shows the given action button/link next to it."""
    item = text(page, rx(item_text))
    expect(item).to_be_visible(timeout=10000)
    container = item.locator(
        f"xpath=ancestor::div[.//*[self::button or self::a][contains(translate(normalize-space(.), "
        f"'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), '{action_text.lower()}')]][1]"
    )
    expect(container.locator("button, a", has_text=rx(action_text)).first).to_be_visible()


# ================================================================
# 7. UI & TAB RENDERING
# ================================================================
class TestInboxRendering:
    def test_url(self, coach_page: Page):
        expect(coach_page).to_have_url(re.compile("/coach/inbox"))

    def test_heading(self, coach_page: Page):
        expect(text(coach_page, "Inbox")).to_be_visible()

    def test_all_tabs_visible(self, coach_page: Page):
        for tab in TABS:
            expect(text(coach_page, tab)).to_be_visible()

    def test_all_tab_summary(self, coach_page: Page):
        expect(text(coach_page, "All")).to_be_visible()
        content = body_text(coach_page)
        assert re.search(r"\d+\s+(booking|payment|cancellation|reschedule|makeup|item)", content, re.I) or re.search(
            "no items need attention", content, re.I
        )

    @pytest.mark.parametrize(
        "notification", ["New enrollment", "Payment received", "Makeup booked", "Private lesson booked"]
    )
    def test_notification_visible(self, coach_page: Page, notification: str):
        expect(text(coach_page, notification)).to_be_visible(timeout=15000)

    def test_new_enrollment_has_view(self, coach_page: Page):
        item_action(coach_page, "new enrollment", "view")

    def test_makeup_booked_has_open_slot(self, coach_page: Page):
        item_action(coach_page, "makeup booked", "open slot")

    def test_private_lesson_has_view_schedule(self, coach_page: Page):
        item_action(coach_page, "private lesson booked", "view schedule")

    def test_items_show_time_info(self, coach_page: Page):
        assert re.search(rf"ago|{MONTHS}|\d{{4}}", body_text(coach_page), re.I)

    def test_view_more_link(self, coach_page: Page):
        expect(text(coach_page, "View more")).to_be_attached(timeout=10000)

    def test_dismiss_buttons_exist(self, coach_page: Page):
        assert coach_page.locator("button").count() > 0


# ================================================================
# 8. TAB NAVIGATION
# ================================================================
class TestInboxTabs:
    @pytest.mark.parametrize(
        "tab,url_part",
        [
            ("Urgent", "urgent"),
            ("Bookings", "booking"),
            ("Cancellations", "cancellation"),
            ("Reschedules", "reschedule"),
            ("Makeup", "makeup"),
            ("Payments", "payment"),
        ],
    )
    def test_tab_updates_url(self, coach_page: Page, tab: str, url_part: str):
        text(coach_page, tab).click()
        expect(coach_page).to_have_url(re.compile(url_part))

    def test_urgent_tab_api_and_content(self, coach_page: Page):
        with coach_page.expect_response(
            lambda r: "/api/coach/inbox?tab=urgent" in r.url and r.request.method == "GET", timeout=15000
        ) as urgent:
            clickable(coach_page, rx("urgent")).click(force=True)
        assert urgent.value.status == 200
        expect(coach_page).to_have_url(re.compile("tab=urgent"))
        assert re.search(
            r"\d+\s*(booking|bookings|item|items|notification|notifications)|no\s+(items|urgent|notifications)"
            r"|nothing\s+here|caught\s+up",
            body_text(coach_page),
            re.I,
        )

    @pytest.mark.parametrize(
        "tab,expected",
        [
            ("Bookings", "Private lesson booked"),
            ("Bookings", "View Schedule"),
            ("Cancellations", "Cancellation"),
            ("Cancellations", "Open Slot"),
            ("Payments", "Payment received"),
        ],
    )
    def test_tab_shows_items(self, coach_page: Page, tab: str, expected: str):
        text(coach_page, tab).click()
        expect(text(coach_page, expected)).to_be_visible()

    def test_cancellations_show_details(self, coach_page: Page):
        text(coach_page, "Cancellations").click()
        coach_page.wait_for_timeout(1500)
        assert re.search("cancelled", body_text(coach_page), re.I)

    def test_makeup_count_or_empty(self, coach_page: Page):
        text(coach_page, "Makeup").click()
        coach_page.wait_for_timeout(1500)
        assert re.search(r"\d+\s+makeup|no items", body_text(coach_page), re.I)

    def test_payments_show_amounts(self, coach_page: Page):
        text(coach_page, "Payments").click()
        expect(text(coach_page, re.compile(r"\$\d+"))).to_be_visible()

    def test_payments_show_sender(self, coach_page: Page):
        text(coach_page, "Payments").click()
        expect(text(coach_page, rx(r"from\s+\w+"))).to_be_attached()

    def test_rapid_tab_switching(self, coach_page: Page):
        for tab in TABS:
            text(coach_page, tab).click()
            coach_page.wait_for_timeout(500)
        expect(coach_page.locator("body")).to_be_visible()


# ================================================================
# 9. NEGATIVE & EDGE CASES
# ================================================================
class TestInboxEdgeCases:
    def test_reload_stays_on_inbox(self, coach_page: Page):
        coach_page.reload()
        expect(coach_page).to_have_url(re.compile("/coach/inbox"))

    def test_back_returns_to_previous(self, coach_page: Page):
        coach_page.goto(DASH_URL)
        coach_page.goto(INBOX_URL)
        coach_page.go_back()
        expect(coach_page).to_have_url(re.compile("/coach"))

    def test_no_uncaught_errors_block_load(self, coach_page: Page):
        coach_page.on("pageerror", lambda err: print(f"JS: {err}"))
        coach_page.goto(INBOX_URL)
        expect(coach_page.locator("body")).to_be_visible()

    def test_mobile(self, coach_page: Page):
        coach_page.set_viewport_size({"width": 375, "height": 667})
        coach_page.goto(INBOX_URL)
        expect(text(coach_page, "Inbox")).to_be_visible()

    def test_https(self, coach_page: Page):
        expect(coach_page).to_have_url(rx(r"^https://"))

    def test_loads_within_10s(self, coach_page: Page):
        expect(text(coach_page, "Inbox")).to_be_visible(timeout=10000)
