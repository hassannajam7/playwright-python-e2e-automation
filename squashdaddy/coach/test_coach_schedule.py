"""Squash Daddy coach – schedule page, week navigation and Add Session modal
(sections 29, 30, 40, 50, 60, 70 of coach-side.cy.js).

The Add Session modal has changed shape over time, so several tests only check
a field when the modal currently shows it, exactly like the Cypress suite.
"""
import re

import pytest
from playwright.sync_api import Locator, Page, expect

from coach_helpers import OPEN_DIALOG, SCHEDULE_URL, open_modal, rx, text

pytestmark = pytest.mark.squashdaddy

DATE_RANGE = re.compile(r"\w+ \d+ [–-] \w+ \d+,?\s*\d{4}")


def open_schedule(page: Page) -> None:
    with page.expect_response(lambda r: re.search(r"/api/coach/schedule/stats", r.url) is not None, timeout=15000):
        page.goto(SCHEDULE_URL)


def week_buttons(page: Page) -> Locator:
    return text(page, "This Week").locator("xpath=ancestor::div[1]").locator("button")




def dialog_text(dialog: Locator) -> str:
    return dialog.inner_text()


def field_control(dialog: Locator, label_pattern: str) -> Locator:
    return (
        dialog.get_by_text(rx(label_pattern)).first.locator("xpath=ancestor::div[1]")
        .locator('select, [role="combobox"], button').first
    )


# ================================================================
# 29. PAGE LOAD & UI RENDERING
# ================================================================
class TestScheduleRendering:
    @pytest.fixture(autouse=True)
    def schedule(self, coach_page: Page):
        open_schedule(coach_page)

    def test_url(self, coach_page: Page):
        expect(coach_page).to_have_url(re.compile("/coach/schedule"))

    @pytest.mark.parametrize(
        "content",
        [
            "Schedule", "Calendar", "Daily Roster", "Courts", "Attendance log",
            "Settings", "This Week", "Add Session", "Block Time",
        ],
    )
    def test_text_visible(self, coach_page: Page, content: str):
        expect(text(coach_page, content)).to_be_visible()

    @pytest.mark.parametrize("card", ["available", "booked", "utilization", "blocked", "courts", "court util"])
    def test_stat_card(self, coach_page: Page, card: str):
        expect(text(coach_page, rx(card))).to_be_visible(timeout=10000)

    @pytest.mark.parametrize(
        "selector",
        [
            r".border-emerald-500\/30 > .text-base",
            r".border-violet-500\/30 > .text-base",
            r".border-cyan-500\/30 > .text-base",
            r".border-amber-500\/30 > .text-base",
            r".border-purple-500\/30 > .text-base",
        ],
        ids=["available", "booked", "utilization-blocked", "courts", "court-util"],
    )
    def test_stat_value_numeric(self, coach_page: Page, selector: str):
        value = coach_page.locator(selector).first
        expect(value).to_be_visible(timeout=10000)
        expect(value).to_have_text(re.compile(r"\d+"))

    def test_week_date_range(self, coach_page: Page):
        expect(text(coach_page, "This Week")).to_be_visible()
        expect(text(coach_page, DATE_RANGE)).to_be_attached()

    def test_prev_week_button(self, coach_page: Page):
        expect(week_buttons(coach_page).first).to_be_attached()

    def test_next_week_button(self, coach_page: Page):
        expect(week_buttons(coach_page).last).to_be_attached()

    def test_day_columns(self, coach_page: Page):
        for day in ("Sun", "Mon", "Sat"):
            expect(text(coach_page, day)).to_be_attached()

    def test_time_labels(self, coach_page: Page):
        for label in ("12 AM", "6 AM", "12 PM"):
            expect(text(coach_page, label)).to_be_attached()

    def test_https(self, coach_page: Page):
        expect(coach_page).to_have_url(rx(r"^https://"))

    def test_no_real_js_errors(self, coach_page: Page):
        errors = []
        coach_page.on("pageerror", lambda err: errors.append(str(err)))
        coach_page.goto(SCHEDULE_URL)
        expect(coach_page.locator("body")).to_be_visible()
        real = [e for e in errors if "ResizeObserver" not in e and "Script error" not in e]
        assert not real, real


# ================================================================
# 30. TAB NAVIGATION
# ================================================================
class TestScheduleTabs:
    @pytest.fixture(autouse=True)
    def schedule(self, coach_page: Page):
        open_schedule(coach_page)

    @pytest.mark.parametrize("tab", ["Daily Roster", "Courts", "Attendance log", "Settings"])
    def test_tab_click(self, coach_page: Page, tab: str):
        text(coach_page, tab).click()
        expect(text(coach_page, tab)).to_be_visible()

    def test_back_to_calendar(self, coach_page: Page):
        text(coach_page, "Daily Roster").click()
        text(coach_page, "Calendar").click()
        expect(text(coach_page, "Calendar")).to_be_visible()


# ================================================================
# 40. WEEK NAVIGATION
# ================================================================
class TestWeekNavigation:
    @pytest.fixture(autouse=True)
    def schedule(self, coach_page: Page):
        open_schedule(coach_page)

    def test_this_week_default(self, coach_page: Page):
        expect(text(coach_page, "This Week")).to_be_visible()

    def test_next_week(self, coach_page: Page):
        week_buttons(coach_page).last.click()
        expect(coach_page.locator("body")).to_be_visible()

    def test_previous_week(self, coach_page: Page):
        week_buttons(coach_page).first.click()
        expect(coach_page.locator("body")).to_be_visible()

    def test_this_week_returns(self, coach_page: Page):
        week_buttons(coach_page).last.click()
        text(coach_page, "This Week").click()
        expect(text(coach_page, "This Week")).to_be_visible()

    def test_date_range_changes(self, coach_page: Page):
        original = text(coach_page, DATE_RANGE).inner_text()
        week_buttons(coach_page).last.click()
        expect(text(coach_page, DATE_RANGE)).not_to_have_text(original)


# ================================================================
# 50. ADD SESSION MODAL — UI RENDERING
# ================================================================
class TestAddSessionModalUI:
    @pytest.fixture
    def dialog(self, coach_page: Page) -> Locator:
        return open_modal(coach_page, "Add Session")

    def test_modal_opens(self, dialog: Locator):
        expect(dialog).to_be_visible()
        expect(dialog).to_contain_text("Add Session")

    def test_description(self, dialog: Locator):
        assert re.search("one-off|extra session|makeup|bonus clinic|special date", dialog_text(dialog), re.I)

    def test_basic_controls(self, dialog: Locator):
        expect(dialog).to_contain_text("Add Session")
        expect(dialog.locator("button", has_text=rx("cancel")).first).to_be_visible()
        expect(dialog.locator("button", has_text=re.compile(r"^\s*add session\s*$", re.I)).first).to_be_visible()

    @pytest.mark.parametrize(
        "label,check",
        [
            ("product", "control"),
            ("label", "text-input"),
            ("start time", r"\d+:\d+\s*(AM|PM)"),
            ("duration", r"\d+\s*min"),
            ("end time", "auto|calculated"),
            ("court assignment|court", None),
        ],
        ids=["product", "label", "start-time", "duration", "end-time", "court-assignment"],
    )
    def test_optional_field(self, dialog: Locator, label: str, check):
        if not re.search(label, dialog_text(dialog), re.I):
            expect(dialog.get_by_text("Add Session").first).to_be_visible()
            return
        expect(dialog.get_by_text(rx(label)).first).to_be_visible()
        if check == "control":
            expect(dialog.locator('select, [role="combobox"], [role="listbox"]').first).to_be_attached()
        elif check == "text-input":
            expect(dialog.locator('input[placeholder], input[type="text"]').first).to_be_attached()
        elif check:
            assert re.search(check, dialog_text(dialog), re.I)

    def test_optional_date_input(self, dialog: Locator):
        if dialog.locator('input[type="date"]').count():
            expect(dialog.locator('input[type="date"]').first).to_be_attached()
        else:
            expect(dialog.get_by_text("Add Session").first).to_be_visible()

    def test_cancel_button(self, dialog: Locator):
        expect(dialog.locator("button", has_text=rx("cancel")).first).to_be_visible()

    def test_submit_button(self, dialog: Locator):
        expect(dialog.locator("button", has_text=re.compile(r"^\s*add session\s*$", re.I)).first).to_be_visible()

    def test_cancel_closes(self, coach_page: Page, dialog: Locator):
        dialog.locator("button", has_text=rx("cancel")).first.click()
        expect(coach_page.locator('[role="dialog"]')).to_have_count(0)

    def test_close_button_closes(self, coach_page: Page, dialog: Locator):
        close_aria = dialog.locator('button[aria-label*="close"]')
        close_x = dialog.locator("button", has_text=re.compile(r"^\s*×\s*$"))
        if close_aria.count():
            close_aria.first.click(force=True)
        elif close_x.count():
            close_x.first.click(force=True)
        else:
            dialog.locator("button", has_text=rx("cancel")).first.click(force=True)
        expect(coach_page.locator('[role="dialog"]')).to_have_count(0)


# ================================================================
# 60. ADD SESSION MODAL — POSITIVE
# ================================================================
class TestAddSessionModalPositive:
    @pytest.fixture
    def dialog(self, coach_page: Page) -> Locator:
        dialog = open_modal(coach_page, "Add Session")
        expect(dialog).to_be_visible(timeout=10000)
        return dialog

    def test_label_accepts_text(self, dialog: Locator):
        field = dialog.locator('input[placeholder], input[type="text"]')
        if field.count():
            field.first.fill("Test Label", force=True)
            expect(field.first).to_have_value("Test Label")
        else:
            expect(dialog.get_by_text("Add Session").first).to_be_visible()

    def test_date_accepts_value(self, dialog: Locator):
        field = dialog.locator('input[type="date"]')
        if field.count():
            field.first.fill("2026-05-22", force=True)
            expect(field.first).not_to_have_value("")
        else:
            expect(dialog.get_by_text("Add Session").first).to_be_visible()

    def test_change_start_time(self, coach_page: Page, dialog: Locator):
        if not re.search("start time", dialog_text(dialog), re.I):
            expect(dialog.get_by_text("Add Session").first).to_be_visible()
            return
        control = field_control(dialog, "start time")
        if control.evaluate("e => e.tagName") == "SELECT":
            control.select_option(index=2, force=True)
        else:
            control.click(force=True)
            options = coach_page.locator('[role="option"]')
            if options.count() > 2:
                options.nth(2).click(force=True)
        expect(coach_page.locator('[role="dialog"]').first).to_be_attached()

    def test_court_dropdown_opens(self, coach_page: Page, dialog: Locator):
        if not re.search("court assignment|court", dialog_text(dialog), re.I):
            expect(dialog.get_by_text("Add Session").first).to_be_visible()
            return
        field_control(dialog, "court assignment|court").click(force=True)
        expect(coach_page.locator("body")).to_be_visible()

    def test_court_can_change(self, coach_page: Page, dialog: Locator):
        if not re.search("court assignment|court", dialog_text(dialog), re.I):
            expect(dialog.get_by_text("Add Session").first).to_be_visible()
            return
        field_control(dialog, "court assignment|court").click(force=True)
        options = coach_page.locator('[role="option"]')
        if options.count() > 1:
            options.nth(1).click(force=True)
        expect(coach_page.locator('[role="dialog"]').first).to_be_attached()

    def submit_if_possible(self, dialog: Locator) -> bool:
        date = dialog.locator('input[type="date"]')
        submit = dialog.locator("button", has_text=re.compile(r"^\s*add session\s*$", re.I))
        if not (date.count() and submit.count()):
            expect(dialog.get_by_text("Add Session").first).to_be_visible()
            return False
        date.first.fill("2026-05-22", force=True)
        submit.first.click(force=True)
        return True

    def test_full_add_session_flow(self, coach_page: Page, dialog: Locator):
        if self.submit_if_possible(dialog):
            expect(text(coach_page, rx("session added|success"))).to_be_visible(timeout=10000)

    def test_modal_closes_after_add(self, coach_page: Page, dialog: Locator):
        if self.submit_if_possible(dialog):
            expect(coach_page.locator(OPEN_DIALOG)).to_have_count(0, timeout=10000)


# ================================================================
# 70. ADD SESSION MODAL — NEGATIVE
# ================================================================
class TestAddSessionModalNegative:
    @pytest.fixture
    def dialog(self, coach_page: Page) -> Locator:
        return open_modal(coach_page, "Add Session")

    def test_xss_in_label(self, coach_page: Page, dialog: Locator):
        field = dialog.locator('input[placeholder], input[type="text"]')
        if field.count():
            field.first.fill('<script>alert("xss")</script>', force=True)
        assert "<script>alert" not in coach_page.locator("body").inner_html()

    def test_cancel_does_not_save(self, coach_page: Page, dialog: Locator):
        field = dialog.locator('input[placeholder], input[type="text"]')
        if field.count():
            field.first.fill("Should Not Save", force=True)
        dialog.locator("button", has_text=rx("cancel")).first.click(force=True)
        expect(coach_page.locator('[role="dialog"]')).to_have_count(0)
        expect(coach_page.get_by_text(rx("session added"))).to_have_count(0)
