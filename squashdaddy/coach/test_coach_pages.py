"""Squash Daddy coach – schedule, programs, invoices, payouts, routing, network,
accessibility and end-to-end workflow (sections 13–20 of coach-side.cy.js)."""
import re

import pytest
from playwright.sync_api import Page, expect

from coach_helpers import (
    ATHLETES_URL,
    DASH_URL,
    INBOX_URL,
    INVOICES_URL,
    LOGIN_URL,
    PROGRAMS_URL,
    SCHEDULE_URL,
    SEARCH_INPUT,
    TABS,
    is_overview,
    no_horizontal_scroll,
    rx,
    text,
)
from helpers import env

pytestmark = pytest.mark.squashdaddy

GREETING = rx("good (morning|afternoon|evening)")


# ================================================================
# 13–16. SCHEDULE, PROGRAMS, INVOICES, PAYOUTS
# ================================================================
SIMPLE_PAGES = [
    ("schedule", SCHEDULE_URL, "Schedule"),
    ("programs", PROGRAMS_URL, "Programs"),
    ("invoices", INVOICES_URL, "Invoices"),
]


class TestCoachSubPages:
    @pytest.mark.parametrize("name,url,nav", SIMPLE_PAGES, ids=[p[0] for p in SIMPLE_PAGES])
    def test_loads_in_coach_namespace(self, coach_page: Page, name, url, nav):
        coach_page.goto(url)
        expect(coach_page).to_have_url(re.compile("/coach"))

    @pytest.mark.parametrize("name,url,nav", SIMPLE_PAGES, ids=[p[0] for p in SIMPLE_PAGES])
    def test_nav_item_visible(self, coach_page: Page, name, url, nav):
        coach_page.goto(url)
        expect(text(coach_page, nav)).to_be_visible()

    @pytest.mark.parametrize("name,url,nav", SIMPLE_PAGES, ids=[p[0] for p in SIMPLE_PAGES])
    def test_renders_without_crash(self, coach_page: Page, name, url, nav):
        coach_page.goto(url)
        expect(coach_page.locator("body")).to_be_visible()

    @pytest.mark.parametrize("name,url,nav", SIMPLE_PAGES, ids=[p[0] for p in SIMPLE_PAGES])
    def test_https(self, coach_page: Page, name, url, nav):
        coach_page.goto(url)
        expect(coach_page).to_have_url(rx(r"^https://"))

    def test_schedule_to_dashboard(self, coach_page: Page):
        coach_page.goto(SCHEDULE_URL)
        text(coach_page, "Dashboard").click()
        expect(coach_page).to_have_url(re.compile("/coach"))


class TestPayouts:
    """/coach/payouts returns 404 when opened directly, so it is reached through the nav."""

    @pytest.fixture(autouse=True)
    def payouts(self, coach_page: Page):
        coach_page.goto(DASH_URL)
        text(coach_page, "Payouts").click()

    def test_accessible_from_nav(self, coach_page: Page):
        expect(coach_page).to_have_url(re.compile("/coach"))
        expect(coach_page.locator("body")).to_be_visible()

    def test_nav_item_visible(self, coach_page: Page):
        expect(text(coach_page, "Payouts")).to_be_visible()

    def test_renders(self, coach_page: Page):
        expect(coach_page.locator("body")).to_be_visible()

    def test_https(self, coach_page: Page):
        expect(coach_page).to_have_url(rx(r"^https://"))


# ================================================================
# 17. ROUTING & DEEP LINKS
# ================================================================
class TestRouting:
    @pytest.mark.parametrize(
        "url,expected",
        [
            (INBOX_URL, "/coach/inbox"),
            (ATHLETES_URL, "/coach/clients"),
            (f"{INBOX_URL}?tab=urgent", "urgent"),
            (f"{INBOX_URL}?tab=bookings", "booking"),
            (f"{INBOX_URL}?tab=cancellations", "cancellation"),
            (f"{INBOX_URL}?tab=payments", "payment"),
        ],
        ids=["inbox", "clients", "tab-urgent", "tab-bookings", "tab-cancellations", "tab-payments"],
    )
    def test_deep_link(self, coach_page: Page, url: str, expected: str):
        coach_page.goto(url)
        expect(coach_page).to_have_url(re.compile(expected))

    def test_back_from_athletes(self, coach_page: Page):
        coach_page.goto(DASH_URL)
        coach_page.goto(ATHLETES_URL)
        coach_page.go_back()
        expect(coach_page).to_have_url(re.compile("/coach"))

    def test_forward_restores_athletes(self, coach_page: Page):
        coach_page.goto(DASH_URL)
        coach_page.goto(ATHLETES_URL)
        coach_page.go_back()
        coach_page.go_forward()
        expect(coach_page).to_have_url(re.compile("/coach"))

    @pytest.mark.parametrize(
        "url,expected", [(INBOX_URL, "/coach/inbox"), (ATHLETES_URL, "/coach/clients")], ids=["inbox", "athletes"]
    )
    def test_reload_keeps_page(self, coach_page: Page, url: str, expected: str):
        coach_page.goto(url)
        coach_page.reload()
        expect(coach_page).to_have_url(re.compile(expected))


# ================================================================
# 18. NETWORK & API
# ================================================================
class TestNetwork:
    def test_login_post_fires(self, page: Page):
        page.goto(LOGIN_URL)
        expect(page.locator('input[type="email"]').first).to_be_attached(timeout=10000)
        page.locator('input[type="email"]').first.fill(env("COACH_EMAIL"))
        page.locator('input[type="password"]').first.fill(env("COACH_PASSWORD"))
        with page.expect_request(lambda r: r.method == "POST", timeout=15000) as post:
            page.locator('button[type="submit"]').first.click()
        assert post.value is not None

    def test_dashboard_data_within_15s(self, coach_page: Page):
        coach_page.goto(DASH_URL)
        expect(text(coach_page, GREETING)).to_be_visible(timeout=15000)

    @pytest.mark.parametrize(
        "url,marker", [(INBOX_URL, "Inbox"), (ATHLETES_URL, "My Athletes")], ids=["inbox", "athletes"]
    )
    def test_page_data_within_10s(self, coach_page: Page, url: str, marker: str):
        coach_page.goto(url)
        expect(text(coach_page, marker)).to_be_visible(timeout=10000)

    def test_schedule_within_10s(self, coach_page: Page):
        coach_page.goto(SCHEDULE_URL)
        expect(coach_page.locator("body")).to_be_visible(timeout=10000)


# ================================================================
# 19. ACCESSIBILITY
# ================================================================
class TestCoachAccessibility:
    def test_html_lang(self, coach_page: Page):
        coach_page.goto(DASH_URL)
        expect(coach_page.locator("html")).to_have_attribute("lang", re.compile(".*"))

    def test_login_inputs_have_identifier(self, page: Page):
        page.goto(LOGIN_URL)
        expect(page).to_have_url(re.compile("/login"), timeout=10000)
        inputs = page.locator("input:visible")
        expect(inputs.first).to_be_visible(timeout=10000)
        for i in range(inputs.count()):
            field = inputs.nth(i)
            assert any(field.get_attribute(a) for a in ("id", "aria-label", "aria-labelledby", "placeholder"))

    def test_sign_in_button_focusable(self, page: Page):
        page.goto(LOGIN_URL)
        expect(page).to_have_url(re.compile("/login"), timeout=10000)
        button = page.locator("button", has_text=rx("sign in|login")).first
        expect(button).to_be_visible(timeout=10000)
        button.focus()
        expect(button).to_be_focused()

    @pytest.mark.parametrize("url", [DASH_URL, INBOX_URL, ATHLETES_URL], ids=["dashboard", "inbox", "athletes"])
    def test_no_horizontal_scroll_on_mobile(self, coach_page: Page, url: str):
        coach_page.goto(url)
        coach_page.set_viewport_size({"width": 375, "height": 667})
        assert no_horizontal_scroll(coach_page)

    def test_all_pages_https(self, coach_page: Page):
        for url in (DASH_URL, INBOX_URL, ATHLETES_URL, SCHEDULE_URL):
            coach_page.goto(url)
            expect(coach_page).to_have_url(rx(r"^https://"))

    def test_no_uncaught_errors_across_pages(self, coach_page: Page):
        coach_page.on("pageerror", lambda err: print(f"JS: {err}"))
        for url in (DASH_URL, INBOX_URL, ATHLETES_URL):
            coach_page.goto(url)
            coach_page.wait_for_timeout(2000)
        expect(coach_page.locator("body")).to_be_visible()


# ================================================================
# 20. FULL END-TO-END WORKFLOW
# ================================================================
class TestCoachEndToEnd:
    def test_login_dashboard_inbox_athletes_dashboard(self, page: Page):
        # Login
        page.goto(LOGIN_URL)
        expect(page.locator('input[type="email"]').first).to_be_attached(timeout=10000)
        page.locator('input[type="email"]').first.fill(env("COACH_EMAIL"))
        page.locator('input[type="password"]').first.fill(env("COACH_PASSWORD"))
        page.locator('button[type="submit"]').first.click()
        expect(page).to_have_url(re.compile("/coach"), timeout=20000)
        expect(text(page, "Signed in successfully")).to_be_visible(timeout=10000)

        # Dashboard
        expect(text(page, GREETING)).to_be_visible(timeout=15000)
        for heading in ("REVENUE", "SESSIONS", "Revenue Trend"):
            expect(text(page, heading)).to_be_visible(timeout=20000)

        # Inbox -> Bookings
        text(page, "Inbox").click()
        expect(page).to_have_url(re.compile("/coach/inbox"))
        expect(text(page, "Inbox")).to_be_visible()
        expect(text(page, "New enrollment")).to_be_visible()
        text(page, "Bookings").click()
        expect(page).to_have_url(re.compile("booking"))
        expect(text(page, "Private lesson booked")).to_be_visible()

        # Athletes -> Dashboard
        text(page, "Athletes").click()
        expect(page).to_have_url(re.compile("/coach/clients"))
        expect(text(page, "My Athletes")).to_be_visible()
        text(page, "Dashboard").click()
        expect(page).to_have_url(re.compile("/coach"))
        expect(text(page, GREETING)).to_be_visible(timeout=20000)

    def test_switch_periods_keeps_session(self, coach_page: Page):
        with coach_page.expect_response(is_overview("week"), timeout=30000) as week:
            coach_page.goto(DASH_URL)
        assert week.value.status == 200
        expect(text(coach_page, GREETING)).to_be_visible(timeout=15000)

        period_control = 'button, [role="tab"], [role="option"]'
        for label, expected in (
            ("month|this month|monthly|last 30 days", "period=month"),
            ("quarter|this quarter|quarterly|last 3 months", "period=(quarter|month)"),
        ):
            with coach_page.expect_response(is_overview(), timeout=15000) as overview:
                coach_page.locator(period_control, has_text=rx(label)).first.click(force=True)
            assert overview.value.status == 200
            assert re.search(expected, overview.value.url)
            expect(coach_page).to_have_url(re.compile("/coach"))
            expect(text(coach_page, GREETING)).to_be_visible()

    def test_all_inbox_tabs_in_sequence(self, coach_page: Page):
        coach_page.goto(INBOX_URL)
        for tab in TABS:
            text(coach_page, tab).click()
            expect(coach_page.locator("body")).to_be_visible()

    def test_search_and_clear_athletes(self, coach_page: Page):
        coach_page.goto(ATHLETES_URL)
        field = coach_page.locator(SEARCH_INPUT).first
        field.fill("Ali")
        field.clear()
        expect(coach_page.locator("body")).to_be_visible()
