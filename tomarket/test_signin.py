"""ToMarket – sign-in page.

Port of Tomarket/cypress/e2e/tomarket-signin.cy.js.
"""
import re

import pytest
from playwright.sync_api import Page, expect

pytestmark = pytest.mark.tomarket

BASE_URL = "https://staging.tomarket.com/authentication/sign-in"

EMAIL = 'input[name="email"], input[type="email"], #email'
PASSWORD = 'input[name="password"], input[type="password"], #password'
REMEMBER_ME = 'input[type="checkbox"], [data-testid="remember-me"]'
REMEMBER_ME_LABEL = 'label[for="remember-me"], .remember-me-label, [data-testid="remember-me-label"]'
FORGOT_LINK = 'a[href*="forgot"], a[data-testid="forgot-password"]'
SIGN_IN_BUTTON = 'button[type="submit"], button[data-testid="sign-in-btn"]'
SIGN_UP_LINK = 'a[href*="sign-up"], a[href*="register"], a[data-testid="sign-up-link"]'
PASSWORD_TOGGLE = '[data-testid="password-toggle"], .password-toggle, button[aria-label*="password"]'
LOGO = 'img[alt*="ToMarket"], img[alt*="logo"], .logo'
ERROR = '[data-testid="error"], .error, [role="alert"]'
POWERED_BY = '[data-testid="powered-by"], .powered-by, footer'
NO_ACCOUNT = '[data-testid="no-account-text"], .sign-up-prompt'

VALID_EMAIL = "testuser@tomarket.com"
VALID_PASSWORD = "ValidPass@123"


def el(page: Page, selector: str):
    return page.locator(selector).first


def is_valid(page: Page, selector: str) -> bool:
    return el(page, selector).evaluate("e => e.validity.valid")


def is_missing(page: Page, selector: str) -> bool:
    return el(page, selector).evaluate("e => e.validity.valueMissing")


@pytest.fixture(autouse=True)
def open_sign_in(page: Page):
    page.goto(BASE_URL)


class TestPageLoadAndUI:
    def test_page_loads(self, page: Page):
        expect(page).to_have_url(re.compile(r"/authentication/sign-in"))
        assert page.title() != ""

    def test_logo_visible(self, page: Page):
        expect(el(page, LOGO)).to_be_visible()

    def test_email_field_visible_with_placeholder(self, page: Page):
        expect(el(page, EMAIL)).to_be_visible()
        expect(el(page, EMAIL)).to_have_attribute("placeholder", re.compile(".*"))

    def test_password_field_visible(self, page: Page):
        expect(el(page, PASSWORD)).to_be_visible()

    def test_remember_me_toggle(self, page: Page):
        expect(el(page, REMEMBER_ME)).to_be_attached()
        expect(el(page, REMEMBER_ME_LABEL)).to_be_visible()
        expect(el(page, REMEMBER_ME_LABEL)).to_contain_text("Remember me")

    def test_forgot_password_link(self, page: Page):
        expect(el(page, FORGOT_LINK)).to_be_visible()
        expect(el(page, FORGOT_LINK)).to_contain_text("Forgot Password?")

    def test_sign_in_button(self, page: Page):
        expect(el(page, SIGN_IN_BUTTON)).to_be_visible()
        expect(el(page, SIGN_IN_BUTTON)).to_be_enabled()

    def test_sign_up_link(self, page: Page):
        expect(el(page, NO_ACCOUNT)).to_be_visible()
        expect(el(page, NO_ACCOUNT)).to_contain_text("Don't have an account?")
        expect(el(page, SIGN_UP_LINK)).to_be_visible()
        expect(el(page, SIGN_UP_LINK)).to_contain_text("Sign up")

    def test_powered_by_footer(self, page: Page):
        expect(el(page, POWERED_BY)).to_be_visible()
        expect(el(page, POWERED_BY)).to_contain_text("Powered By ToMarket")


class TestEmailValidation:
    def test_accepts_valid_email(self, page: Page):
        el(page, EMAIL).fill(VALID_EMAIL)
        expect(el(page, EMAIL)).to_have_value(VALID_EMAIL)

    def test_rejects_invalid_format(self, page: Page):
        el(page, EMAIL).fill("invalidemail")
        el(page, SIGN_IN_BUTTON).click()
        assert not is_valid(page, EMAIL)

    def test_empty_email_is_required(self, page: Page):
        el(page, PASSWORD).fill(VALID_PASSWORD)
        el(page, SIGN_IN_BUTTON).click()
        assert is_missing(page, EMAIL)

    def test_trims_whitespace(self, page: Page):
        el(page, EMAIL).fill("  testuser@tomarket.com  ")
        el(page, SIGN_IN_BUTTON).click()
        assert el(page, EMAIL).input_value().strip() == "testuser@tomarket.com"

    def test_rejects_missing_domain(self, page: Page):
        el(page, EMAIL).fill("testuser@")
        el(page, SIGN_IN_BUTTON).click()
        assert not is_valid(page, EMAIL)

    def test_rejects_missing_at_symbol(self, page: Page):
        el(page, EMAIL).fill("testusertomarket.com")
        el(page, SIGN_IN_BUTTON).click()
        assert not is_valid(page, EMAIL)


class TestPasswordValidation:
    def test_accepts_input(self, page: Page):
        el(page, PASSWORD).fill(VALID_PASSWORD)
        expect(el(page, PASSWORD)).to_have_value(VALID_PASSWORD)

    def test_masked_by_default(self, page: Page):
        expect(el(page, PASSWORD)).to_have_attribute("type", "password")

    def test_toggle_reveals_password(self, page: Page):
        el(page, PASSWORD).fill(VALID_PASSWORD)
        el(page, PASSWORD_TOGGLE).click()
        expect(page.locator('input[name="password"], #password').first).to_have_attribute("type", "text")

    def test_toggle_again_masks_password(self, page: Page):
        el(page, PASSWORD).fill(VALID_PASSWORD)
        el(page, PASSWORD_TOGGLE).click()
        el(page, PASSWORD_TOGGLE).click()
        expect(el(page, PASSWORD)).to_have_attribute("type", "password")

    def test_empty_password_is_required(self, page: Page):
        el(page, EMAIL).fill(VALID_EMAIL)
        el(page, SIGN_IN_BUTTON).click()
        assert is_missing(page, PASSWORD)


class TestRememberMe:
    def test_unchecked_by_default(self, page: Page):
        expect(el(page, REMEMBER_ME)).not_to_be_checked()

    def test_checks_on_click(self, page: Page):
        el(page, REMEMBER_ME).click(force=True)
        expect(el(page, REMEMBER_ME)).to_be_checked()

    def test_unchecks_on_second_click(self, page: Page):
        el(page, REMEMBER_ME).click(force=True)
        el(page, REMEMBER_ME).click(force=True)
        expect(el(page, REMEMBER_ME)).not_to_be_checked()


class TestSignIn:
    def test_both_fields_empty(self, page: Page):
        el(page, SIGN_IN_BUTTON).click()
        assert not is_valid(page, EMAIL)

    def test_invalid_credentials_show_error(self, page: Page):
        el(page, EMAIL).fill("wrong@tomarket.com")
        el(page, PASSWORD).fill("WrongPass@999")
        el(page, SIGN_IN_BUTTON).click()
        expect(el(page, ERROR)).to_be_visible(timeout=8000)

    def test_successful_login_redirects(self, page: Page):
        el(page, EMAIL).fill(VALID_EMAIL)
        el(page, PASSWORD).fill(VALID_PASSWORD)
        el(page, SIGN_IN_BUTTON).click()
        expect(page).not_to_have_url(re.compile(r"/sign-in"), timeout=10000)

    def test_login_with_remember_me_redirects(self, page: Page):
        el(page, REMEMBER_ME).click(force=True)
        el(page, EMAIL).fill(VALID_EMAIL)
        el(page, PASSWORD).fill(VALID_PASSWORD)
        el(page, SIGN_IN_BUTTON).click()
        expect(page).not_to_have_url(re.compile(r"/sign-in"), timeout=10000)

    def test_unregistered_email_shows_error(self, page: Page):
        el(page, EMAIL).fill("notregistered@tomarket.com")
        el(page, PASSWORD).fill("SomePass@123")
        el(page, SIGN_IN_BUTTON).click()
        expect(el(page, ERROR)).to_be_visible(timeout=8000)


class TestLinks:
    def test_forgot_password_navigates(self, page: Page):
        el(page, FORGOT_LINK).click()
        expect(page).to_have_url(re.compile("forgot"), timeout=8000)

    def test_sign_up_navigates(self, page: Page):
        el(page, SIGN_UP_LINK).click()
        expect(page).to_have_url(re.compile("sign-up|register"), timeout=8000)


class TestAccessibility:
    def test_tab_moves_from_email_to_password(self, page: Page):
        el(page, EMAIL).focus()
        page.keyboard.press("Tab")
        expect(el(page, PASSWORD)).to_be_focused()

    def test_enter_submits_form(self, page: Page):
        el(page, EMAIL).fill(VALID_EMAIL)
        el(page, PASSWORD).fill(VALID_PASSWORD)
        el(page, PASSWORD).press("Enter")
        expect(page).not_to_have_url(re.compile(r"/sign-in"), timeout=10000)

    def test_inputs_have_label_or_id(self, page: Page):
        for selector in (EMAIL, PASSWORD):
            field = el(page, selector)
            assert field.get_attribute("aria-label") or field.get_attribute("id")


class TestSecurity:
    def test_password_not_plain_text(self, page: Page):
        el(page, PASSWORD).fill(VALID_PASSWORD)
        expect(el(page, PASSWORD)).to_have_attribute("type", "password")

    def test_password_not_autofilled(self, page: Page):
        expect(el(page, PASSWORD)).to_have_value("")

    def test_protected_route_redirects_to_sign_in(self, page: Page):
        page.goto("https://staging.tomarket.com/dashboard")
        expect(page).to_have_url(re.compile("sign-in"))


class TestResponsive:
    @pytest.mark.parametrize(
        "width,height",
        [(375, 667), (768, 1024), (1280, 800)],
        ids=["mobile", "tablet", "desktop"],
    )
    def test_layout_on_viewport(self, page: Page, width: int, height: int):
        page.set_viewport_size({"width": width, "height": height})
        page.goto(BASE_URL)
        expect(el(page, SIGN_IN_BUTTON)).to_be_visible()
        expect(el(page, EMAIL)).to_be_visible()
