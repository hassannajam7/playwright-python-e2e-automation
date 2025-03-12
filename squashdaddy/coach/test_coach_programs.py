"""Squash Daddy coach – Add Program wizard and programs list (sections 21–28 of coach-side.cy.js).

Wizard: What -> When (schedule) -> How Much (pricing) -> Policies -> Review & Create.
"""
import re

import pytest
from playwright.sync_api import Page, expect

from coach_helpers import BASE, body_text, rx, text

pytestmark = pytest.mark.squashdaddy

PROGRAMS_LIST_URL = f"{BASE}/coach/products"
PROGRAM_NAME = 'input[placeholder*="Summer"], input[placeholder*="Elite"], input[placeholder*="program"]'
DESCRIPTION = 'textarea[placeholder*="describe"], textarea[placeholder*="program"]'
START_DATE = "2026-05-17"
END_DATE = "2026-05-24"


# ── wizard steps ───────────────────────────────────────────────────
def go_to_create_program(page: Page) -> None:
    page.goto(PROGRAMS_LIST_URL)
    add = text(page, "Add Program")
    expect(add).to_be_visible()
    add.click()
    expect(page).to_have_url(re.compile("/coach/products"))
    expect(text(page, "Create New Program")).to_be_visible()


def program_name(page: Page):
    return page.locator(PROGRAM_NAME).first


def complete_step_what(page: Page, name: str = "Test Program") -> None:
    program_name(page).fill(name)
    next_button = text(page, "Next: Schedule")
    expect(next_button).to_be_enabled()
    next_button.click()


def fill_step_when(page: Page) -> None:
    text(page, "Once a week").click(force=True)
    dates = page.locator('input[type="date"]')
    dates.nth(0).fill(START_DATE)
    dates.nth(1).fill(END_DATE)
    text(page, rx("days of week")).locator("xpath=ancestor::div[1]").locator("button").first.click(force=True)
    text(page, "30 min").click(force=True)
    text(page, "Start Time").locator("xpath=ancestor::div[1]").locator(
        'button, select, [role="combobox"]'
    ).first.click(force=True)
    page.locator('[role="option"]').first.click(force=True)


def complete_step_when(page: Page) -> None:
    fill_step_when(page)
    next_button = text(page, "Next: Pricing")
    expect(next_button).to_be_enabled()
    next_button.click()
    expect(text(page, "Pricing & Sign-Up Options")).to_be_visible(timeout=10000)


def complete_step_pricing(page: Page) -> None:
    text(page, "Whole Offering").locator("xpath=ancestor::div[1]").click()
    price = page.locator('input[type="number"]')
    if price.count() > 0:
        price.first.fill("100")
    next_button = text(page, "Next: Policies")
    expect(next_button).to_be_enabled()
    next_button.click()
    expect(text(page, "Policies")).to_be_visible()


def reach_review(page: Page) -> None:
    go_to_create_program(page)
    complete_step_what(page)
    complete_step_when(page)
    complete_step_pricing(page)
    text(page, "Review & Create").click()


# ================================================================
# 21. STEP 1: WHAT — UI & RENDERING
# ================================================================
class TestStepWhatRendering:
    @pytest.fixture(autouse=True)
    def create_page(self, coach_page: Page):
        go_to_create_program(coach_page)

    def test_url(self, coach_page: Page):
        expect(coach_page).to_have_url(re.compile("/coach/products"))

    @pytest.mark.parametrize(
        "content",
        [
            "Create New Program",
            "Program Details",
            "Sign up based on skill level?",
            "Back to Programs",
        ],
    )
    def test_text_visible(self, coach_page: Page, content: str):
        expect(text(coach_page, content)).to_be_visible()

    def test_progress_bar_steps(self, coach_page: Page):
        for step in ("What", "When", "How Much", "Policies"):
            expect(text(coach_page, step)).to_be_visible()

    def test_step_what_active(self, coach_page: Page):
        expect(text(coach_page, "What")).to_be_visible()

    def test_program_name_field(self, coach_page: Page):
        expect(text(coach_page, "Program Name")).to_be_visible()
        expect(program_name(coach_page)).to_be_attached()

    def test_description_field(self, coach_page: Page):
        expect(text(coach_page, "Description")).to_be_visible()
        expect(coach_page.locator(DESCRIPTION).first).to_be_attached()

    def test_program_type_cards(self, coach_page: Page):
        for card in ("Program Type", "Clinic", "Summer Camp", "Private Lesson"):
            expect(text(coach_page, card)).to_be_visible()

    def test_clinic_default(self, coach_page: Page):
        expect(text(coach_page, "Clinic")).to_be_visible()

    def test_visibility_section(self, coach_page: Page):
        expect(text(coach_page, "Visibility")).to_be_visible()
        expect(text(coach_page, "Shared with Club")).to_be_visible()

    def test_parent_preview(self, coach_page: Page):
        expect(text(coach_page, rx("parent preview"))).to_be_visible(timeout=10000)
        expect(text(coach_page, rx("untitled program"))).to_be_visible(timeout=10000)


# ================================================================
# 22. STEP 1: WHAT — POSITIVE
# ================================================================
class TestStepWhatPositive:
    @pytest.fixture(autouse=True)
    def create_page(self, coach_page: Page):
        go_to_create_program(coach_page)

    def test_program_name_accepts_text(self, coach_page: Page):
        program_name(coach_page).fill("Test Program")
        expect(program_name(coach_page)).to_have_value("Test Program")

    def test_name_updates_preview(self, coach_page: Page):
        coach_page.set_viewport_size({"width": 1440, "height": 900})
        program_name(coach_page).fill("abc")
        expect(text(coach_page, rx("parent preview"))).to_be_attached(timeout=10000)
        expect(text(coach_page, rx("abc"))).to_be_attached(timeout=10000)

    def test_description_accepts_text(self, coach_page: Page):
        field = coach_page.locator(DESCRIPTION).first
        field.fill("This is a test description")
        expect(field).to_have_value("This is a test description")

    @pytest.mark.parametrize("program_type", ["Summer Camp", "Private Lesson"])
    def test_select_program_type(self, coach_page: Page, program_type: str):
        text(coach_page, program_type).click()
        expect(text(coach_page, program_type)).to_be_visible()

    def test_reselect_clinic(self, coach_page: Page):
        text(coach_page, "Summer Camp").click()
        text(coach_page, "Clinic").click()
        expect(text(coach_page, "Clinic")).to_be_visible()

    @pytest.mark.parametrize("content", ["Coaches on this program", "MoinTest Coach (you)"])
    def test_coaches_section(self, coach_page: Page, content: str):
        program_name(coach_page).fill("abc")
        expect(text(coach_page, content)).to_be_visible()

    def test_next_schedule_visible(self, coach_page: Page):
        expect(text(coach_page, "Next: Schedule")).to_be_visible()

    def test_next_schedule_enabled_when_named(self, coach_page: Page):
        program_name(coach_page).fill("Test Program")
        expect(text(coach_page, "Next: Schedule")).to_be_enabled()

    def test_back_to_programs(self, coach_page: Page):
        text(coach_page, "Back to Programs").click()
        expect(coach_page).to_have_url(re.compile("/coach/products"))


# ================================================================
# 23. STEP 1: WHAT — NEGATIVE
# ================================================================
class TestStepWhatNegative:
    @pytest.fixture(autouse=True)
    def create_page(self, coach_page: Page):
        go_to_create_program(coach_page)

    def next_schedule(self, page: Page):
        return page.locator("button", has_text=rx(r"next:\s*schedule")).first

    def test_empty_name_blocks_next(self, coach_page: Page):
        expect(self.next_schedule(coach_page)).to_be_disabled(timeout=10000)
        expect(text(coach_page, rx("program details"))).to_be_visible()
        expect(coach_page.get_by_text(rx("schedule details|step 2"))).to_have_count(0)

    def test_whitespace_name_blocks_next(self, coach_page: Page):
        program_name(coach_page).fill("   ")
        expect(program_name(coach_page)).to_have_value("   ")
        expect(self.next_schedule(coach_page)).to_be_disabled(timeout=10000)
        expect(text(coach_page, rx("program details"))).to_be_visible()

    def test_xss_in_name(self, coach_page: Page):
        program_name(coach_page).fill('<script>alert("xss")</script>')
        assert "<script>alert" not in coach_page.locator("body").inner_html()

    def test_very_long_name(self, coach_page: Page):
        program_name(coach_page).fill("A" * 200)
        expect(coach_page.locator("body")).to_be_visible()


# ================================================================
# 24. STEP 2: WHEN — SCHEDULE
# ================================================================
class TestStepWhen:
    @pytest.fixture(autouse=True)
    def schedule_step(self, coach_page: Page):
        go_to_create_program(coach_page)
        complete_step_what(coach_page)
        expect(text(coach_page, "Schedule")).to_be_visible()

    @pytest.mark.parametrize(
        "content",
        ["Schedule", "When", "Once a week", "Court / Location", "Back", "Next: Pricing", "Continuous"],
    )
    def test_text_visible(self, coach_page: Page, content: str):
        expect(text(coach_page, content)).to_be_visible()

    def test_frequency_options(self, coach_page: Page):
        for option in (
            "Frequency", "Once a week", "Twice a week", "Daily", "Bi-weekly",
            "Monthly", "One-time", "Custom", "On Request",
        ):
            expect(text(coach_page, option)).to_be_visible()

    def test_select_daily(self, coach_page: Page):
        text(coach_page, "Daily").click()
        expect(text(coach_page, "Daily")).to_be_visible()

    def test_program_duration_dates(self, coach_page: Page):
        for label in ("Program Duration", "Start Date", "End Date"):
            expect(text(coach_page, label)).to_be_visible()
        assert coach_page.locator('input[type="date"]').count() >= 2

    def test_end_date_hint(self, coach_page: Page):
        start = coach_page.locator('input[type="date"]').first
        start.fill(START_DATE)
        start.blur()
        expect(text(coach_page, rx("at least 7 days|7 days after|minimum end date|end date"))).to_be_attached(
            timeout=10000
        )

    def test_schedule_mode(self, coach_page: Page):
        for option in ("Schedule Mode", "Continuous", "Pick weeks"):
            expect(text(coach_page, option)).to_be_visible()

    def test_days_of_week(self, coach_page: Page):
        content = body_text(coach_page)
        has_section = re.search("days of week|select days|repeat on|choose days|weekly schedule|days", content, re.I)
        has_days = re.search(
            "monday|tuesday|wednesday|thursday|friday|saturday|sunday|M.*T.*W.*T.*F.*S.*S", content, re.I | re.S
        )
        assert has_section or has_days

    def test_session_durations(self, coach_page: Page):
        for option in (
            "Session Duration", "30 min", "45 min", "60 min", "90 min",
            "120 min", "150 min", "Half Day", "Full Day",
        ):
            expect(text(coach_page, option)).to_be_visible()

    def test_select_30_min(self, coach_page: Page):
        text(coach_page, "30 min").click()
        expect(text(coach_page, "30 min")).to_be_visible()

    def test_start_time_control(self, coach_page: Page):
        expect(text(coach_page, "Start Time")).to_be_visible()
        assert coach_page.locator('select, [role="combobox"], [placeholder*="time"]').count() > 0

    def test_court_dropdown(self, coach_page: Page):
        expect(text(coach_page, "Court / Location")).to_be_visible()
        assert coach_page.locator('[placeholder*="court"], [placeholder*="Court"]').count() > 0 or (
            "Court" in body_text(coach_page)
        )

    def test_back_returns_to_step_1(self, coach_page: Page):
        coach_page.locator("button, a", has_text=re.compile(r"^\s*Back\s*$", re.I)).first.click()
        expect(coach_page).to_have_url(re.compile("/coach/products/create"))
        expect(text(coach_page, rx("program details"))).to_be_visible(timeout=10000)

    def test_preview_shows_dates(self, coach_page: Page):
        dates = coach_page.locator('input[type="date"]')
        dates.nth(0).fill(START_DATE)
        dates.nth(1).fill(END_DATE)
        expect(text(coach_page, "May 17, 2026")).to_be_attached()


# ================================================================
# 25. STEP 3: HOW MUCH — PRICING
# ================================================================
class TestStepPricing:
    @pytest.fixture(autouse=True)
    def pricing_step(self, coach_page: Page):
        go_to_create_program(coach_page)
        complete_step_what(coach_page)
        complete_step_when(coach_page)

    @pytest.mark.parametrize(
        "content",
        [
            "Pricing & Sign-Up Options",
            "How Much",
            "Per Week",
            "Offer lesson packages?",
            "Next: Policies",
        ],
    )
    def test_text_visible(self, coach_page: Page, content: str):
        expect(text(coach_page, content)).to_be_visible()

    @pytest.mark.parametrize(
        "option,description",
        [
            ("Whole Offering", "One payment for the entire program duration"),
            ("Per Session", "Pay per individual session"),
            ("Trial", "Let new players try before committing"),
            ("Drop-in", "Allow casual attendance without enrollment"),
        ],
    )
    def test_pricing_option(self, coach_page: Page, option: str, description: str):
        expect(text(coach_page, option)).to_be_visible()
        expect(text(coach_page, description)).to_be_visible()

    def test_whole_offering_expands_price(self, coach_page: Page):
        text(coach_page, "Whole Offering").locator("xpath=ancestor::div[1]").click()
        expect(text(coach_page, "Price per session")).to_be_attached()

    def test_back_returns_to_schedule(self, coach_page: Page):
        text(coach_page, "Back").click()
        expect(text(coach_page, "Schedule")).to_be_visible()


# ================================================================
# 26. STEP 4: POLICIES
# ================================================================
class TestStepPolicies:
    @pytest.fixture(autouse=True)
    def policies_step(self, coach_page: Page):
        go_to_create_program(coach_page)
        complete_step_what(coach_page)
        complete_step_when(coach_page)
        complete_step_pricing(coach_page)

    @pytest.mark.parametrize("content", ["Policies", "Review & Create"])
    def test_text_visible(self, coach_page: Page, content: str):
        expect(text(coach_page, content)).to_be_visible()

    def test_policies_step_active(self, coach_page: Page):
        expect(text(coach_page, "Policies")).to_be_visible()

    @pytest.mark.parametrize(
        "toggle,description",
        [
            ("Make-up Sessions", "Allow players to make up missed sessions"),
            ("Downgrade Allowed", "Allow enrolled players to switch to a lower-tier program"),
        ],
    )
    def test_policy_toggle(self, coach_page: Page, toggle: str, description: str):
        expect(text(coach_page, toggle)).to_be_visible()
        expect(text(coach_page, description)).to_be_visible()

    def test_cancellation_policy_default(self, coach_page: Page):
        expect(text(coach_page, "Cancellation Policy")).to_be_visible()
        expect(text(coach_page, "48-hour notice")).to_be_visible()

    def test_max_capacity_default(self, coach_page: Page):
        expect(text(coach_page, "Max Capacity")).to_be_visible()
        expect(text(coach_page, "Maximum number of players that can enroll")).to_be_visible()
        expect(coach_page.locator('input[placeholder="20"], input[value="20"]').first).to_be_attached()

    def test_status_active(self, coach_page: Page):
        expect(text(coach_page, "Status")).to_be_visible()
        expect(text(coach_page, "Active")).to_be_visible()

    def test_back_returns_to_pricing(self, coach_page: Page):
        text(coach_page, "Back").click()
        expect(coach_page.locator("body")).to_be_visible()
        expect(coach_page).to_have_url(re.compile("/coach"))

    def test_makeup_toggle_clickable(self, coach_page: Page):
        coach_page.locator(".toggle-track").first.click(force=True)
        expect(coach_page.locator("body")).to_be_visible()


# ================================================================
# 27. REVIEW & CREATE — HAPPY PATH
# ================================================================
class TestReviewAndCreate:
    def test_review_shows_sections(self, coach_page: Page):
        reach_review(coach_page)
        for section in ("When", "How Much", "Policies"):
            expect(text(coach_page, section)).to_be_visible()

    @pytest.mark.parametrize("button_label", ["Confirm & Create Program", "Back to Edit"])
    def test_review_buttons(self, coach_page: Page, button_label: str):
        reach_review(coach_page)
        expect(text(coach_page, button_label)).to_be_visible()

    def test_creating_state(self, coach_page: Page):
        reach_review(coach_page)
        text(coach_page, "Confirm & Create Program").click()
        expect(text(coach_page, rx("creating"))).to_be_visible(timeout=5000)

    def test_program_created_toast(self, coach_page: Page):
        reach_review(coach_page)
        text(coach_page, "Confirm & Create Program").click()
        expect(text(coach_page, "Program created!")).to_be_visible(timeout=15000)

    def test_redirects_to_list(self, coach_page: Page):
        reach_review(coach_page)
        text(coach_page, "Confirm & Create Program").click()
        expect(coach_page).to_have_url(re.compile("/coach/products"), timeout=15000)

    def test_list_tabs(self, coach_page: Page):
        coach_page.goto(PROGRAMS_LIST_URL)
        expect(text(coach_page, "Published")).to_be_visible()
        expect(text(coach_page, "Unpublished")).to_be_visible()

    def test_list_add_program_button(self, coach_page: Page):
        coach_page.goto(PROGRAMS_LIST_URL)
        expect(text(coach_page, "Add Program")).to_be_visible()


# ================================================================
# 28. PROGRAMS LIST PAGE
# ================================================================
class TestProgramsList:
    @pytest.fixture(autouse=True)
    def programs_list(self, coach_page: Page):
        coach_page.goto(PROGRAMS_LIST_URL)

    def test_url(self, coach_page: Page):
        expect(coach_page).to_have_url(re.compile("/coach/products"))

    @pytest.mark.parametrize("content", ["Programs", "Published", "Unpublished"])
    def test_text_visible(self, coach_page: Page, content: str):
        expect(text(coach_page, content)).to_be_visible()

    def test_add_program_button(self, coach_page: Page):
        expect(text(coach_page, "Add Program")).to_be_visible()
        expect(text(coach_page, "Add Program")).to_be_enabled()

    def test_card_details(self, coach_page: Page):
        for detail in ("Duration", "Capacity", "Price"):
            expect(text(coach_page, detail)).to_be_attached()

    def test_card_actions(self, coach_page: Page):
        for action in ("Roster", "Edit", "Clone", "Unpublish"):
            expect(text(coach_page, action)).to_be_attached()

    def test_type_badge(self, coach_page: Page):
        expect(text(coach_page, rx("Clinic|Summer Camp|Private Lesson"))).to_be_attached()

    def test_add_program_opens_create(self, coach_page: Page):
        text(coach_page, "Add Program").click()
        expect(coach_page).to_have_url(re.compile("/coach/products"))
        expect(text(coach_page, "Create New Program")).to_be_visible()
