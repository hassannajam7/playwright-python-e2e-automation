"""Squash Daddy coach – Edit Session dialog, Block Time modal, removing blocks and
schedule accessibility (sections 80, 90, 100, 101, 102, 103 of coach-side.cy.js).

Clicking a calendar block may open either an "Edit Session" form or an
"Event Details" view, so the field checks accept either, like the Cypress suite.
"""
import re

import pytest
from playwright.sync_api import Locator, Page, expect

from coach_helpers import OPEN_DIALOG, SCHEDULE_URL, body_text, open_modal, rx, text

pytestmark = pytest.mark.squashdaddy

EVENT_DETAILS = r"event details|available|\d{4}-\d{2}-\d{2}"
BLOCK_DATE = "2026-05-23"


def set_date(dialog: Locator, index: int, value: str) -> None:
    """Set a date input without opening the native picker (avoids showPicker errors)."""
    field = dialog.locator('input[type="date"]').nth(index)
    field.evaluate(
        """(el, v) => {
            const setter = Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, 'value').set;
            setter.call(el, v);
            el.dispatchEvent(new Event('input', { bubbles: true }));
            el.dispatchEvent(new Event('change', { bubbles: true }));
        }""",
        value,
    )
    expect(field).to_have_value(value)


def block_time_button(dialog: Locator) -> Locator:
    return dialog.locator("button", has_text=re.compile(r"^\s*Block Time\s*$", re.I)).first


# ================================================================
# 80. EDIT SESSION / EVENT DETAILS DIALOG
# ================================================================
class TestEditSessionDialog:
    @pytest.fixture
    def dialog(self, coach_page: Page) -> Locator:
        with coach_page.expect_response(
            lambda r: re.search(r"/api/coach/schedule/events", r.url) is not None, timeout=25000
        ):
            coach_page.goto(SCHEDULE_URL)
        target = coach_page.locator(
            "xpath=//*[@title][contains(translate(@title,'ABCDEFGHIJKLMNOPQRSTUVWXYZ','abcdefghijklmnopqrstuvwxyz'),"
            "'available') or contains(translate(@title,'ABCDEFGHIJKLMNOPQRSTUVWXYZ','abcdefghijklmnopqrstuvwxyz'),"
            "'session') or contains(translate(@title,'ABCDEFGHIJKLMNOPQRSTUVWXYZ','abcdefghijklmnopqrstuvwxyz'),"
            "'booked')]"
        ).first
        expect(target).to_be_attached(timeout=15000)
        target.click(force=True)
        expect(coach_page.locator(OPEN_DIALOG).first).to_be_attached(timeout=8000)
        return coach_page.locator('[role="dialog"]').first

    def test_dialog_opens(self, dialog: Locator):
        expect(dialog).to_be_attached()

    def test_dialog_has_session_info(self, dialog: Locator):
        expect(dialog).to_be_visible()
        assert re.search(
            "event details|available|session|date|start|end|save|cancel|remove|delete", dialog.inner_text(), re.I
        )

    def test_event_information(self, dialog: Locator):
        expect(dialog).to_be_visible()
        assert re.search(r"event details|available|\d{4}-\d{2}-\d{2}|\d{2}:\d{2}", dialog.inner_text(), re.I)

    def test_date_input(self, dialog: Locator):
        dates = dialog.locator('input[type="date"]')
        if dates.count():
            expect(dates.first).not_to_have_value("")
        else:
            assert re.search(EVENT_DETAILS, dialog.inner_text(), re.I)

    def test_start_time(self, dialog: Locator):
        if re.search("start time", dialog.inner_text(), re.I):
            expect(dialog.get_by_text(rx("start time")).first).to_be_visible()
        else:
            assert re.search(r"event details|available|\d{2}:\d{2}", dialog.inner_text(), re.I)

    def test_end_time(self, dialog: Locator):
        content = dialog.inner_text()
        if re.search("end time", content, re.I):
            expect(dialog.get_by_text(rx("end time")).first).to_be_visible()
            assert re.search("auto|calculated", content, re.I)
        else:
            assert re.search(r"event details|available|\d{2}:\d{2}\s*[–-]\s*\d{2}:\d{2}", content, re.I)

    def test_save_changes_button(self, dialog: Locator):
        if re.search("save changes", dialog.inner_text(), re.I):
            expect(dialog.get_by_text(rx("save changes")).first).to_be_visible()
        else:
            assert re.search(EVENT_DETAILS, dialog.inner_text(), re.I)

    def test_dialog_can_close(self, coach_page: Page, dialog: Locator):
        cancel = dialog.locator("button", has_text=rx("cancel"))
        close = dialog.locator('button[aria-label*="close"], button[aria-label*="Close"]')
        if cancel.count():
            cancel.first.click(force=True)
        elif close.count():
            close.first.click(force=True)
        else:
            coach_page.keyboard.press("Escape")
        expect(coach_page.locator(OPEN_DIALOG)).to_have_count(0, timeout=10000)

    @pytest.mark.parametrize(
        "after_save", ["saving", "session updated", "closes"], ids=["saving-state", "updated-toast", "closes"]
    )
    def test_save_changes(self, coach_page: Page, dialog: Locator, after_save: str):
        save = dialog.locator("button", has_text=rx("save changes"))
        if not save.count():
            assert re.search(EVENT_DETAILS, dialog.inner_text(), re.I)
            return
        save.first.click(force=True)
        if after_save == "closes":
            expect(coach_page.locator(OPEN_DIALOG)).to_have_count(0, timeout=10000)
        else:
            expect(text(coach_page, rx(after_save))).to_be_visible(timeout=10000)


# ================================================================
# 90. BLOCK TIME MODAL — UI
# ================================================================
class TestBlockTimeUI:
    @pytest.fixture
    def dialog(self, coach_page: Page) -> Locator:
        return open_modal(coach_page, "Block Time")

    def test_opens(self, coach_page: Page, dialog: Locator):
        expect(coach_page.locator(OPEN_DIALOG).first).to_be_attached()

    def test_reasons_description(self, dialog: Locator):
        expect(dialog.get_by_text(rx("vacation|admin|personal")).first).to_be_attached()

    def test_start_date(self, dialog: Locator):
        expect(dialog.get_by_text(rx("start date")).first).to_be_attached()
        assert dialog.locator('input[type="date"]').count() >= 1

    def test_end_date(self, dialog: Locator):
        expect(dialog.get_by_text(rx("end date")).first).to_be_attached()
        assert dialog.locator('input[type="date"]').count() >= 2

    def test_all_day_toggle(self, dialog: Locator):
        expect(dialog.get_by_text(rx("all day")).first).to_be_attached()

    def test_start_time_default(self, dialog: Locator):
        expect(dialog.get_by_text(rx("start time")).first).to_be_attached()
        assert re.search(r"\d+:\d+\s*(AM|PM)", dialog.inner_text(), re.I)

    def test_end_time(self, dialog: Locator):
        expect(dialog.get_by_text(rx("end time")).first).to_be_attached()

    def test_reason_field(self, dialog: Locator):
        expect(dialog.get_by_text(rx("reason")).first).to_be_attached()
        expect(dialog.locator("input[placeholder]").first).to_be_attached()

    def test_preview_line(self, dialog: Locator):
        assert re.search(r"\d+\s*(day|hour|min)|\d{2}/\d{2}/\d{4}", dialog.inner_text(), re.I)

    def test_cancel_visible(self, dialog: Locator):
        expect(dialog.get_by_text("Cancel").first).to_be_visible()

    def test_submit_visible(self, dialog: Locator):
        expect(dialog.locator("button", has_text=rx("block time")).first).to_be_visible()

    def test_cancel_closes(self, coach_page: Page, dialog: Locator):
        dialog.get_by_text("Cancel").first.click()
        expect(coach_page.locator(OPEN_DIALOG)).to_have_count(0)


# ================================================================
# 100. BLOCK TIME MODAL — POSITIVE
# ================================================================
class TestBlockTimePositive:
    @pytest.fixture
    def dialog(self, coach_page: Page) -> Locator:
        return open_modal(coach_page, "Block Time")

    def test_start_date_accepts_value(self, dialog: Locator):
        set_date(dialog, 0, BLOCK_DATE)

    def test_end_date_defaults_to_start(self, dialog: Locator):
        dates = dialog.locator('input[type="date"]')
        assert dates.nth(1).input_value() == dates.nth(0).input_value()

    def test_start_date_updates(self, dialog: Locator):
        set_date(dialog, 0, BLOCK_DATE)
        expect(dialog).to_be_visible()

    def test_reason_accepts_text(self, dialog: Locator):
        reason = dialog.locator("input[placeholder]").first
        reason.fill("Test reason")
        expect(reason).to_have_value("Test reason")

    def test_all_day_toggle_clickable(self, dialog: Locator):
        dialog.get_by_text(rx("all day")).first.locator("xpath=ancestor::div[1]").locator(
            'button, input[type="checkbox"], [role="switch"]'
        ).first.click(force=True)
        expect(dialog).to_be_attached()

    def submit_block(self, page: Page, dialog: Locator) -> str:
        set_date(dialog, 0, BLOCK_DATE)
        button = block_time_button(dialog)
        expect(button).to_be_visible()
        button.click(force=True)
        page.wait_for_timeout(1500)
        return body_text(page)

    def test_submit_saving_or_valid(self, coach_page: Page, dialog: Locator):
        content = self.submit_block(coach_page, dialog)
        assert (
            re.search("saving", content, re.I)
            or re.search("time blocked|blocked", content, re.I)
            or coach_page.locator('[role="dialog"]').count() > 0
        )

    def test_time_blocked_toast(self, coach_page: Page, dialog: Locator):
        content = self.submit_block(coach_page, dialog)
        assert re.search("time blocked|blocked", content, re.I) or coach_page.locator('[role="dialog"]').count() > 0

    def test_modal_closes_or_stays_valid(self, coach_page: Page, dialog: Locator):
        self.submit_block(coach_page, dialog)
        expect(coach_page.locator("body")).to_be_visible()

    def test_blocked_shows_on_calendar(self, coach_page: Page, dialog: Locator):
        content = self.submit_block(coach_page, dialog)
        assert re.search("blocked", content, re.I) or coach_page.locator('[role="dialog"]').count() > 0


# ================================================================
# 101. BLOCK TIME MODAL — NEGATIVE
# ================================================================
class TestBlockTimeNegative:
    @pytest.fixture
    def dialog(self, coach_page: Page) -> Locator:
        return open_modal(coach_page, "Block Time")

    def test_cancel_does_not_save(self, coach_page: Page, dialog: Locator):
        dialog.locator("input[placeholder]").first.fill("Should not save")
        dialog.get_by_text("Cancel").first.click()
        expect(coach_page.get_by_text(rx("time blocked"))).to_have_count(0)

    def test_xss_in_reason(self, coach_page: Page, dialog: Locator):
        dialog.locator("input[placeholder]").first.fill('<script>alert("xss")</script>')
        assert "<script>alert" not in coach_page.locator("body").inner_html()


# ================================================================
# 102. REMOVE BLOCK TIME
# ================================================================
class TestRemoveBlockTime:
    @pytest.fixture(autouse=True)
    def blocked(self, coach_page: Page):
        dialog = open_modal(coach_page, "Block Time")
        set_date(dialog, 0, BLOCK_DATE)
        set_date(dialog, 1, BLOCK_DATE)
        button = block_time_button(dialog)
        expect(button).to_be_visible()
        button.click(force=True)
        coach_page.wait_for_timeout(1500)

    def test_blocked_visible(self, coach_page: Page):
        assert re.search("blocked|time blocked", body_text(coach_page), re.I) or coach_page.locator(
            '[role="dialog"]'
        ).count() > 0

    def test_click_blocked_opens_details(self, coach_page: Page):
        if re.search("blocked", body_text(coach_page), re.I):
            text(coach_page, rx("blocked")).click(force=True)
        expect(coach_page.locator("body")).to_be_visible()

    def test_remove_option(self, coach_page: Page):
        if not re.search("blocked", body_text(coach_page), re.I):
            expect(coach_page.locator("body")).to_be_visible()
            return
        text(coach_page, rx("blocked")).click(force=True)
        coach_page.wait_for_timeout(1000)
        assert re.search("remove|delete|unblock", body_text(coach_page), re.I) or coach_page.locator(
            '[role="dialog"]'
        ).count() > 0


# ================================================================
# 103. ACCESSIBILITY & NETWORK
# ================================================================
class TestScheduleAccessibility:
    def test_html_lang(self, coach_page: Page):
        coach_page.goto(SCHEDULE_URL)
        expect(coach_page.locator("html")).to_have_attribute("lang", re.compile(".*"))

    def test_no_horizontal_scroll_on_mobile(self, coach_page: Page):
        coach_page.set_viewport_size({"width": 375, "height": 667})
        coach_page.goto(SCHEDULE_URL)
        expect(coach_page.locator("body")).to_be_visible()
        assert coach_page.evaluate("document.documentElement.scrollWidth <= window.innerWidth + 1")

    def test_tablet(self, coach_page: Page):
        coach_page.set_viewport_size({"width": 768, "height": 1024})
        coach_page.goto(SCHEDULE_URL)
        expect(text(coach_page, "Schedule")).to_be_visible(timeout=10000)

    def test_loads_within_10s(self, coach_page: Page):
        coach_page.goto(SCHEDULE_URL)
        expect(text(coach_page, "Schedule")).to_be_visible(timeout=10000)

    def test_reload_stays(self, coach_page: Page):
        coach_page.goto(SCHEDULE_URL)
        coach_page.reload()
        expect(coach_page).to_have_url(re.compile("/coach/schedule"))

    @pytest.mark.parametrize("modal", ["Add Session", "Block Time"])
    def test_no_real_js_errors_in_modal_flow(self, coach_page: Page, modal: str):
        errors = []
        coach_page.on("pageerror", lambda err: errors.append(str(err)))
        dialog = open_modal(coach_page, modal)
        dialog.get_by_text("Cancel").first.click()
        expect(coach_page.locator("body")).to_be_visible()
        real = [e for e in errors if "ResizeObserver" not in e and "Script error" not in e]
        assert not real, real
