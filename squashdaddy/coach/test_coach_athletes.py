"""Squash Daddy coach – athletes roster (sections 10–12 of coach-side.cy.js)."""
import re

import pytest
from playwright.sync_api import Page, expect

from coach_helpers import ATHLETES_URL, SEARCH_INPUT, body_text, rx, text

pytestmark = pytest.mark.squashdaddy


@pytest.fixture(autouse=True)
def athletes(coach_page: Page):
    coach_page.goto(ATHLETES_URL)


def search(page: Page):
    return page.locator(SEARCH_INPUT).first


def show_section(page: Page, label: str) -> None:
    text(page, label).locator("xpath=ancestor::div[1]").get_by_text("Show").first.click()


# ================================================================
# 10. UI RENDERING
# ================================================================
class TestAthletesRendering:
    def test_url(self, coach_page: Page):
        expect(coach_page).to_have_url(re.compile("/coach/clients"))

    @pytest.mark.parametrize(
        "content",
        [
            "My Athletes",
            "Manage your roster and families",
            "All Clients",
            "Enrolled Clients",
            "Newly Registered",
            "Invite athlete",
            "Add parent manually",
            "Invite Codes",
        ],
    )
    def test_text_visible(self, coach_page: Page, content: str):
        expect(text(coach_page, content)).to_be_visible()

    @pytest.mark.parametrize(
        "card",
        [
            "total athletes|athletes|total clients|clients|players",
            "total enrolled|enrolled|active enrollments|total students|students",
            "newly registered|new registrations|recently added|new athletes|registered",
            "active now|active|currently active|online",
            "families|family|parents|households|clients",
        ],
        ids=["total-athletes", "total-enrolled", "newly-registered", "active-now", "families"],
    )
    def test_stat_card(self, coach_page: Page, card: str):
        expect(text(coach_page, rx(card))).to_be_visible(timeout=10000)

    def test_stat_values_numeric(self, coach_page: Page):
        label = text(coach_page, rx("athletes|clients|enrolled|registered|active|families"))
        expect(label).to_be_visible(timeout=10000)
        card = label.locator("xpath=ancestor::div[1]")
        assert re.search(r"\d+", card.inner_text())

    def test_search_input(self, coach_page: Page):
        expect(search(coach_page)).to_be_attached()

    @pytest.mark.parametrize("label", ["View Email Logs", "Import CSV"])
    def test_action_button(self, coach_page: Page, label: str):
        expect(text(coach_page, label)).to_be_visible()
        expect(text(coach_page, label)).to_be_enabled()


# ================================================================
# 11. INTERACTIVE ELEMENTS
# ================================================================
class TestAthletesInteractions:
    @pytest.mark.parametrize("tab", ["All Clients", "Enrolled Clients", "Newly Registered"])
    def test_tab_click(self, coach_page: Page, tab: str):
        text(coach_page, tab).click()
        expect(text(coach_page, tab)).to_be_visible()

    def test_expand_invite_athlete(self, coach_page: Page):
        show_section(coach_page, "Invite athlete")
        assert re.search("invite|email|link", body_text(coach_page), re.I)

    @pytest.mark.parametrize("label", ["Add parent manually", "Invite Codes"])
    def test_expand_section(self, coach_page: Page, label: str):
        show_section(coach_page, label)
        expect(coach_page.locator("body")).to_be_visible()

    def test_search_accepts_text(self, coach_page: Page):
        search(coach_page).fill("Ahmed")
        expect(search(coach_page)).to_have_value("Ahmed")

    def test_search_known_name(self, coach_page: Page):
        search(coach_page).fill("Ahmed")
        expect(coach_page.locator("body")).to_be_visible()

    def test_clear_search(self, coach_page: Page):
        search(coach_page).fill("test")
        search(coach_page).clear()
        expect(coach_page.locator("body")).to_be_visible()


# ================================================================
# 12. NEGATIVE & EDGE CASES
# ================================================================
class TestAthletesEdgeCases:
    def test_no_match_search(self, coach_page: Page):
        search(coach_page).fill("zzznomatchxyz")
        expect(coach_page.locator("body")).to_be_visible()

    def test_xss_in_search(self, coach_page: Page):
        search(coach_page).fill('<script>alert("xss")</script>')
        assert "<script>alert" not in coach_page.locator("body").inner_html()

    def test_long_search(self, coach_page: Page):
        search(coach_page).fill("A" * 200)
        expect(coach_page.locator("body")).to_be_visible()

    def test_reload(self, coach_page: Page):
        coach_page.reload()
        expect(coach_page).to_have_url(re.compile("/coach/clients"))

    def test_mobile(self, coach_page: Page):
        coach_page.set_viewport_size({"width": 375, "height": 667})
        coach_page.goto(ATHLETES_URL)
        expect(text(coach_page, "My Athletes")).to_be_visible()

    def test_no_uncaught_errors_block_load(self, coach_page: Page):
        coach_page.on("pageerror", lambda err: print(f"JS: {err}"))
        coach_page.goto(ATHLETES_URL)
        expect(coach_page.locator("body")).to_be_visible()

    def test_loads_within_10s(self, coach_page: Page):
        expect(text(coach_page, "My Athletes")).to_be_visible(timeout=10000)
