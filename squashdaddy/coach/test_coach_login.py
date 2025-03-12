"""Squash Daddy coach – login (sections 1–2 of coach-side.cy.js)."""
import re

import pytest
from playwright.sync_api import Page, expect

from coach_helpers import ERROR_MARKERS, LOGIN_URL, body_text, has, rx, text
from helpers import env

pytestmark = pytest.mark.squashdaddy

EMAIL = 'input[type="email"]'
PASSWORD = 'input[type="password"]'
SUBMIT = 'button[type="submit"]'


@pytest.fixture(autouse=True)
def open_login(page: Page):
    page.goto(LOGIN_URL)
    expect(page.locator(EMAIL).first).to_be_attached(timeout=10000)


def sign_in(page: Page, email: str | None = None, password: str | None = None, enter: bool = False):
    if email is not None:
        page.locator(EMAIL).first.fill(email)
    if password is not None:
        page.locator(PASSWORD).first.fill(password)
    if enter:
        page.locator(PASSWORD).first.press("Enter")
    else:
        page.locator(SUBMIT).first.click()


# 1. Positive
class TestCoachLoginPositive:
    def test_login_page_returns_200(self, page: Page):
        assert page.request.get(LOGIN_URL).status == 200

    def test_valid_credentials_redirect_to_coach(self, page: Page):
        sign_in(page, env("COACH_EMAIL"), env("COACH_PASSWORD"))
        expect(page).to_have_url(re.compile("/coach"), timeout=20000)

    def test_signed_in_toast(self, page: Page):
        sign_in(page, env("COACH_EMAIL"), env("COACH_PASSWORD"))
        expect(text(page, "Signed in successfully")).to_be_visible(timeout=10000)

    def test_avatar_initials_after_login(self, page: Page):
        sign_in(page, env("COACH_EMAIL"), env("COACH_PASSWORD"))
        expect(text(page, "MS")).to_be_visible(timeout=15000)

    def test_password_eye_toggle(self, page: Page):
        secret = env("COACH_PASSWORD")
        page.locator(PASSWORD).first.fill(secret)
        page.locator(PASSWORD).first.locator("xpath=ancestor::div[1]").locator(
            'button, [role="button"]'
        ).first.click(force=True)
        expect(page.locator(f"{PASSWORD}, input[type='text']").first).to_have_value(secret)

    def test_session_persists_after_reload(self, page: Page):
        sign_in(page, env("COACH_EMAIL"), env("COACH_PASSWORD"))
        expect(page).to_have_url(re.compile("/coach"), timeout=20000)
        page.reload()
        expect(page).to_have_url(re.compile("/coach"))

    def test_enter_submits_form(self, page: Page):
        sign_in(page, env("COACH_EMAIL"), env("COACH_PASSWORD"), enter=True)
        expect(page).to_have_url(re.compile("/coach"), timeout=20000)


# 2. Negative
class TestCoachLoginNegative:
    def test_empty_form_shows_error(self, page: Page):
        page.locator(SUBMIT).first.click()
        assert re.search("required|invalid|enter|field", body_text(page), re.I) or has(page, ERROR_MARKERS)

    def test_wrong_password(self, page: Page):
        sign_in(page, env("COACH_EMAIL"), "WrongPass@999")
        page.wait_for_timeout(2000)
        has_error = re.search("invalid|incorrect|wrong|credentials|failed", body_text(page), re.I) or has(
            page, '[class*="error"],[role="alert"]'
        )
        assert has_error or has(page, EMAIL)

    def test_unknown_email(self, page: Page):
        sign_in(page, "nobody@fakeemail.com", env("COACH_PASSWORD"))
        page.wait_for_timeout(2000)
        assert re.search("invalid|not found|no account|credentials|failed", body_text(page), re.I) or has(page, EMAIL)

    @pytest.mark.parametrize(
        "bad_email",
        ["notanemail", "moin sultan@snapdev.ai", "' OR '1'='1@test.com"],
        ids=["no-at-sign", "spaces", "sql-injection"],
    )
    def test_bad_email_stays_on_login(self, page: Page, bad_email: str):
        sign_in(page, bad_email, env("COACH_PASSWORD"))
        expect(page.locator(EMAIL).first).to_be_attached()

    def test_missing_password(self, page: Page):
        sign_in(page, env("COACH_EMAIL"))
        expect(page.locator(PASSWORD).first).to_be_attached()

    def test_missing_email(self, page: Page):
        sign_in(page, password=env("COACH_PASSWORD"))
        expect(page.locator(EMAIL).first).to_be_attached()

    def test_xss_in_email_not_executed(self, page: Page):
        sign_in(page, '<script>alert("xss")</script>@test.com')
        assert "<script>alert" not in page.locator("body").inner_html()

    def test_served_over_https(self, page: Page):
        expect(page).to_have_url(rx(r"^https://"))
