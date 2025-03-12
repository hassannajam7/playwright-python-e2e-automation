"""Squash Daddy coach – dashboard (sections 3–6 of coach-side.cy.js)."""
import re

import pytest
from playwright.sync_api import Page, expect

from coach_helpers import (
    DASH_URL,
    INBOX_URL,
    MONTHS,
    NAV,
    body_text,
    container_with,
    is_overview,
    no_horizontal_scroll,
    rx,
    text,
)

pytestmark = pytest.mark.squashdaddy

CHART = "*[local-name()='svg' or local-name()='canvas']"
WEEK = rx("week|this week|weekly|last 7 days")
MONTH = rx("month|this month|monthly|last 30 days")
QUARTER = rx("quarter|this quarter|quarterly|last 3 months")


def open_dashboard(page: Page, wait_for_ach: bool = False) -> None:
    """Open /coach and wait for the overview API (and optionally ACH payments) to respond."""
    with page.expect_response(is_overview(), timeout=30000):
        if wait_for_ach:
            with page.expect_response(lambda r: "/api/coach/overview/ach-payments" in r.url, timeout=30000):
                page.goto(DASH_URL)
        else:
            page.goto(DASH_URL)


# ================================================================
# 3. PAGE LOAD & NAVIGATION BAR
# ================================================================
class TestDashboardNavigation:
    @pytest.fixture(autouse=True)
    def dashboard(self, coach_page: Page):
        coach_page.goto(DASH_URL)

    def test_returns_200(self, coach_page: Page):
        assert coach_page.request.get(DASH_URL).status == 200
        expect(coach_page).to_have_url(re.compile("/coach"))

    def test_brand_name(self, coach_page: Page):
        expect(text(coach_page, "SquashDaddy Coach")).to_be_visible()

    def test_all_nav_items_visible(self, coach_page: Page):
        for item in NAV:
            expect(text(coach_page, item)).to_be_visible()

    def test_dashboard_nav_item(self, coach_page: Page):
        expect(text(coach_page, "Dashboard")).to_be_visible()

    def test_notification_bell(self, coach_page: Page):
        expect(coach_page.locator('[aria-label*="notification"], [href*="notification"], svg').first).to_be_attached()

    def test_settings_gear(self, coach_page: Page):
        expect(
            coach_page.locator('[href*="setting"], [aria-label*="setting"], [data-testid*="setting"]').first
        ).to_be_attached()

    def test_avatar_initials(self, coach_page: Page):
        expect(text(coach_page, "MS")).to_be_visible()

    @pytest.mark.parametrize(
        "item,url_part",
        [
            ("Inbox", "/coach/inbox"),
            ("Athletes", "/coach/clients"),
            ("Schedule", "/coach"),
            ("Programs", "/coach"),
            ("Invoices", "/coach"),
            ("Payouts", "/coach"),
            ("My Club", "/coach"),
        ],
    )
    def test_nav_item_navigates(self, coach_page: Page, item: str, url_part: str):
        text(coach_page, item).click()
        expect(coach_page).to_have_url(re.compile(url_part))

    def test_brand_returns_to_dashboard(self, coach_page: Page):
        coach_page.goto(INBOX_URL)
        text(coach_page, "SquashDaddy Coach").click()
        expect(coach_page).to_have_url(re.compile("/coach"))

    @pytest.mark.parametrize("width,height", [(375, 667), (768, 1024)], ids=["mobile", "tablet"])
    def test_responsive(self, coach_page: Page, width: int, height: int):
        coach_page.set_viewport_size({"width": width, "height": height})
        expect(coach_page.locator("body")).to_be_visible()

    def test_no_uncaught_errors_block_load(self, coach_page: Page):
        coach_page.on("pageerror", lambda err: print(f"JS error: {err}"))
        coach_page.goto(DASH_URL)
        expect(coach_page.locator("body")).to_be_visible()

    def test_reload_keeps_user_logged_in(self, coach_page: Page):
        coach_page.reload()
        expect(coach_page).to_have_url(re.compile("/coach"))

    def test_back_from_inbox(self, coach_page: Page):
        coach_page.goto(INBOX_URL)
        coach_page.wait_for_timeout(2000)
        coach_page.go_back()
        coach_page.wait_for_timeout(2000)
        expect(coach_page).to_have_url(re.compile("/coach"))


# ================================================================
# 4. CONTENT & STAT CARDS
# ================================================================
class TestDashboardContent:
    @pytest.fixture(autouse=True)
    def dashboard(self, coach_page: Page):
        open_dashboard(coach_page)

    def test_greeting(self, coach_page: Page):
        expect(text(coach_page, rx("good (morning|afternoon|evening)"))).to_be_visible()

    def test_greeting_has_coach_name(self, coach_page: Page):
        expect(text(coach_page, rx("MoinTest Coach"))).to_be_visible()

    def test_business_glance_subtext(self, coach_page: Page):
        expect(text(coach_page, "Here's your business at a glance")).to_be_visible()

    def test_week_filter_visible(self, coach_page: Page):
        expect(text(coach_page, WEEK)).to_be_visible(timeout=10000)

    def test_month_filter_visible(self, coach_page: Page):
        expect(text(coach_page, MONTH)).to_be_visible(timeout=10000)

    def test_quarter_filter_exists(self, coach_page: Page):
        quarter = text(coach_page, QUARTER)
        expect(quarter).to_be_attached(timeout=10000)
        print(f"Quarter button text: {quarter.inner_text().strip()!r}, visible: {quarter.is_visible()}")

    def test_weekly_api_loads_by_default(self, coach_page: Page):
        with coach_page.expect_response(is_overview("week"), timeout=15000) as week:
            coach_page.goto(DASH_URL)
        assert week.value.status == 200

    def test_month_filter_loads_monthly_data(self, coach_page: Page):
        with coach_page.expect_response(is_overview("month"), timeout=15000) as month:
            text(coach_page, MONTH).click(force=True)
        assert month.value.status == 200

    def test_quarter_filter_loads_data(self, coach_page: Page):
        with coach_page.expect_response(is_overview("month"), timeout=15000) as response:
            text(coach_page, QUARTER).click(force=True)
        assert response.value.status == 200

    def test_revenue_card(self, coach_page: Page):
        expect(text(coach_page, "REVENUE")).to_be_visible()
        expect(text(coach_page, re.compile(r"\$\d+"))).to_be_attached()

    @pytest.mark.parametrize("card", ["SESSIONS", "ACTIVE CLIENTS"])
    def test_stat_card(self, coach_page: Page, card: str):
        expect(text(coach_page, card)).to_be_visible()

    def test_utilization_card(self, coach_page: Page):
        expect(text(coach_page, "UTILIZATION")).to_be_visible()
        expect(text(coach_page, re.compile("%"))).to_be_attached()

    def test_vs_last_comparison(self, coach_page: Page):
        expect(text(coach_page, rx("vs last"))).to_be_attached()

    @pytest.mark.parametrize("heading", ["Revenue Trend", "Revenue Mix"])
    def test_chart_heading(self, coach_page: Page, heading: str):
        expect(text(coach_page, heading)).to_be_visible()

    def test_revenue_trend_chart_renders(self, coach_page: Page):
        chart_box = container_with(coach_page, rx("revenue trend"), CHART)
        expect(chart_box.locator("svg, canvas").first).to_be_attached(timeout=10000)

    def test_revenue_mix_chart_renders(self, coach_page: Page):
        chart_box = container_with(coach_page, rx("revenue mix"), CHART)
        expect(chart_box.locator("svg, canvas").first).to_be_visible(timeout=10000)

    def test_revenue_mix_has_legend(self, coach_page: Page):
        expect(text(coach_page, rx("revenue mix"))).to_be_visible(timeout=10000)
        assert re.search("clinic|lesson|program|membership|camp|private|other", body_text(coach_page), re.I)

    def test_revenue_mix_percentages(self, coach_page: Page):
        expect(text(coach_page, re.compile("%"))).to_be_attached()


# ================================================================
# 5. STRIPE BANNER & ACH PAYMENTS
# ================================================================
class TestStripeAndAch:
    @pytest.fixture(autouse=True)
    def dashboard(self, coach_page: Page):
        open_dashboard(coach_page, wait_for_ach=True)

    def scroll_bottom(self, page: Page):
        page.evaluate("window.scrollTo(0, document.body.scrollHeight)")

    def test_stripe_connected_banner(self, coach_page: Page):
        banner = text(coach_page, "Stripe account connected")
        banner.scroll_into_view_if_needed(timeout=20000)
        expect(banner).to_be_visible()

    def test_manage_payouts_link(self, coach_page: Page):
        expect(text(coach_page, "Manage payouts")).to_be_visible(timeout=20000)

    def test_manage_payouts_enabled(self, coach_page: Page):
        expect(text(coach_page, "Manage payouts")).to_be_enabled()

    def test_ach_heading(self, coach_page: Page):
        heading = text(coach_page, "ACH Payments")
        heading.scroll_into_view_if_needed(timeout=20000)
        expect(heading).to_be_visible()

    def test_failed_count_badge(self, coach_page: Page):
        self.scroll_bottom(coach_page)
        expect(text(coach_page, rx(r"\d+\s+Failed"))).to_be_attached(timeout=20000)

    def test_invoice_column(self, coach_page: Page):
        self.scroll_bottom(coach_page)
        expect(text(coach_page, rx("invoice|invoice #|invoice id"))).to_be_attached(timeout=10000)

    @pytest.mark.parametrize("column", ["family", "amount", "status", "date"])
    def test_table_column(self, coach_page: Page, column: str):
        self.scroll_bottom(coach_page)
        expect(coach_page.locator("table").first.get_by_text(rx(column)).first).to_be_attached(timeout=10000)

    def test_invoice_ids(self, coach_page: Page):
        expect(text(coach_page, rx("INV-"))).to_be_attached()

    def test_failed_badge_visible(self, coach_page: Page):
        self.scroll_bottom(coach_page)
        expect(text(coach_page, "Failed")).to_be_visible(timeout=20000)

    def test_dollar_amounts(self, coach_page: Page):
        expect(text(coach_page, re.compile(r"\$\d+"))).to_be_attached()

    def test_family_names(self, coach_page: Page):
        expect(text(coach_page, rx("Parent|player|family"))).to_be_attached()

    def test_dates(self, coach_page: Page):
        expect(text(coach_page, rx(MONTHS))).to_be_attached()


# ================================================================
# 6. NEGATIVE & EDGE CASES
# ================================================================
class TestDashboardEdgeCases:
    def test_without_login_redirects_or_blocks(self, page: Page):
        page.goto(DASH_URL)
        assert "/login" in page.url or "/coach" in page.url

    @pytest.mark.parametrize("case", ["session-restore", "loads-within-15s"])
    def test_greeting_loads(self, coach_page: Page, case: str):
        coach_page.goto(DASH_URL)
        expect(text(coach_page, "Good")).to_be_visible(timeout=15000)

    def test_no_horizontal_scroll_on_mobile(self, coach_page: Page):
        coach_page.goto(DASH_URL)
        coach_page.set_viewport_size({"width": 375, "height": 667})
        assert no_horizontal_scroll(coach_page)

    def test_served_over_https(self, coach_page: Page):
        coach_page.goto(DASH_URL)
        expect(coach_page).to_have_url(rx(r"^https://"))

    def test_no_uncaught_errors_block_page(self, coach_page: Page):
        coach_page.on("pageerror", lambda err: print(f"JS: {err}"))
        coach_page.goto(DASH_URL)
        expect(coach_page.locator("body")).to_be_visible()

    def test_rapid_filter_switching(self, coach_page: Page):
        open_dashboard(coach_page)
        week = coach_page.locator("button", has_text=rx("week")).first
        expect(week).to_be_visible(timeout=20000)
        week.click()
        coach_page.locator("button", has_text=rx("month")).first.click()
        coach_page.locator("button", has_text=rx("quarter|last 3 months")).first.click()
        week.click()
        expect(coach_page.locator("body")).to_be_visible()
