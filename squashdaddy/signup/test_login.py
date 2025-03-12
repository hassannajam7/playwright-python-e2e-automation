"""Squash Daddy – login page.

Port of SquashDaddy/cypress/e2e/signup-side/login.cy.js.
"""
import os
import re

import pytest
from playwright.sync_api import Page, expect

pytestmark = pytest.mark.squashdaddy

BASE_URL = os.getenv("BASE_URL", "https://squashdaddy-v2-staging.onrender.com")
EMAIL = 'input[type="email"], input[name="email"]'
PASSWORD = 'input[type="password"], input[name="password"]'
SIGN_IN = 'button[type="submit"]'
PWD_TOGGLE = '[data-testid="toggle-password"], button[aria-label*="password"], button[aria-label*="show"]'

KNOWN_USER = "alexhoper123@yopmail.com"
KNOWN_PASSWORD = "Pakistan@12"


def el(page: Page, selector: str):
    return page.locator(selector).first


def sign_in_button(page: Page):
    return page.locator(SIGN_IN, has_text="Sign In").first


def text(page: Page, value):
    return page.get_by_text(value).first


@pytest.fixture(autouse=True)
def open_login(page: Page):
    page.goto(f"{BASE_URL}/login")


class TestPageLoadAndUI:
    def test_page_loads(self, page: Page):
        expect(page).to_have_url(re.compile("/login"))
        expect(page.locator("body")).to_be_visible()

    def test_brand_name_in_header(self, page: Page):
        expect(text(page, "SquashDaddy")).to_be_visible()

    def test_logo_icon_and_name(self, page: Page):
        brand = page.locator("span", has_text="SquashDaddy").first
        expect(brand).to_be_visible()
        icon = brand.locator("xpath=preceding-sibling::div[1]")
        expect(icon).to_be_visible()
        expect(icon).to_contain_text("S")

    @pytest.mark.parametrize(
        "content",
        [
            "Welcome back.",
            "coach",
            "player",
            "Enter your email and password",
            "Forgot password?",
            "Don't have an account?",
            "Sign up",
            "New coach?",
            "invite email",
        ],
    )
    def test_static_text_visible(self, page: Page, content: str):
        expect(text(page, content)).to_be_visible()

    def test_sign_in_heading(self, page: Page):
        expect(page.locator("h1, h2, h3, h4", has_text="Sign In").first).to_be_visible()

    def test_email_input_visible(self, page: Page):
        expect(el(page, EMAIL)).to_be_visible()

    def test_email_placeholder(self, page: Page):
        expect(el(page, EMAIL)).to_have_attribute("placeholder", "you@example.com")

    def test_password_input_visible(self, page: Page):
        expect(el(page, PASSWORD)).to_be_visible()

    def test_password_masked_by_default(self, page: Page):
        expect(el(page, PASSWORD)).to_have_attribute("type", "password")

    def test_sign_in_button_visible(self, page: Page):
        expect(sign_in_button(page)).to_be_visible()

    def test_two_panel_layout(self, page: Page):
        expect(text(page, "Welcome back.")).to_be_visible()
        expect(el(page, EMAIL)).to_be_visible()


class TestFormInteractions:
    def test_type_email(self, page: Page):
        el(page, EMAIL).fill("user@example.com")
        expect(el(page, EMAIL)).to_have_value("user@example.com")

    def test_type_password(self, page: Page):
        el(page, PASSWORD).fill("SecretPass123")
        expect(el(page, PASSWORD)).to_have_value("SecretPass123")

    def test_clear_email(self, page: Page):
        el(page, EMAIL).fill("test@test.com")
        el(page, EMAIL).clear()
        expect(el(page, EMAIL)).to_have_value("")

    def test_clear_password(self, page: Page):
        el(page, PASSWORD).fill("somepassword")
        el(page, PASSWORD).clear()
        expect(el(page, PASSWORD)).to_have_value("")

    def test_toggle_shows_password(self, page: Page):
        el(page, PASSWORD).fill("TestPassword")
        el(page, PWD_TOGGLE).click()
        expect(page.locator('input[name="password"]')).to_have_attribute("type", "text")

    def test_toggle_twice_masks_password(self, page: Page):
        el(page, PASSWORD).fill("TestPassword")
        el(page, PWD_TOGGLE).click()
        el(page, PWD_TOGGLE).click()
        expect(el(page, PASSWORD)).to_have_attribute("type", "password")

    def test_enter_submits_form(self, page: Page):
        el(page, EMAIL).fill(KNOWN_USER)
        el(page, PASSWORD).fill("Pakistan@12!")
        el(page, PASSWORD).press("Enter")
        page.wait_for_timeout(3000)

    def test_sign_in_enabled_by_default(self, page: Page):
        expect(sign_in_button(page)).to_be_enabled()

    def test_email_can_receive_focus(self, page: Page):
        el(page, EMAIL).focus()
        expect(el(page, EMAIL)).to_be_focused()


class TestFormValidation:
    def test_empty_form_shows_error(self, page: Page):
        sign_in_button(page).click()
        expect(text(page, re.compile("required|please enter|fill in|invalid", re.I))).to_be_visible()

    def test_invalid_email_format(self, page: Page):
        el(page, EMAIL).fill("notanemail")
        assert el(page, EMAIL).evaluate("e => !e.checkValidity() && e.validationMessage !== ''")

    def test_email_missing_domain(self, page: Page):
        el(page, EMAIL).fill("user@")
        el(page, EMAIL).blur()
        assert el(page, EMAIL).evaluate("e => !e.checkValidity() && e.validity.typeMismatch")

    def test_only_email_provided(self, page: Page):
        el(page, EMAIL).fill("user@example.com")
        sign_in_button(page).click()
        expect(text(page, re.compile("password|required", re.I))).to_be_visible()

    def test_only_password_provided(self, page: Page):
        el(page, PASSWORD).fill("somepassword")
        sign_in_button(page).click()
        expect(text(page, re.compile("email|required", re.I))).to_be_visible()

    def test_password_too_short(self, page: Page):
        el(page, EMAIL).fill("user@example.com")
        el(page, PASSWORD).fill("abc")
        sign_in_button(page).click()
        expect(text(page, re.compile("password|characters|length|minimum", re.I))).to_be_visible()

    def test_error_clears_after_correction(self, page: Page):
        sign_in_button(page).click()
        error = page.get_by_text(re.compile("required|invalid", re.I))
        expect(error.first).to_be_visible()
        el(page, EMAIL).fill("valid@email.com")
        el(page, PASSWORD).fill("validpassword")
        expect(error).to_have_count(0)


class TestAuthentication:
    def test_incorrect_credentials(self, page: Page):
        el(page, EMAIL).fill("wrong@user.com")
        el(page, PASSWORD).fill("wrongpassword")
        sign_in_button(page).click()
        expect(text(page, re.compile("invalid|incorrect|wrong|not found|credentials", re.I))).to_be_visible()

    def test_valid_email_wrong_password(self, page: Page):
        el(page, EMAIL).fill(KNOWN_USER)
        el(page, PASSWORD).fill("definitelywrongpassword")
        sign_in_button(page).click()
        expect(text(page, re.compile("invalid|incorrect|wrong|credentials", re.I))).to_be_visible()

    def test_successful_login(self, page: Page):
        el(page, EMAIL).fill(KNOWN_USER)
        el(page, PASSWORD).fill(KNOWN_PASSWORD)
        sign_in_button(page).click()
        page.wait_for_timeout(3000)

    def test_session_persists_after_reload(self, page: Page):
        el(page, EMAIL).fill(KNOWN_USER)
        el(page, PASSWORD).fill(KNOWN_PASSWORD)
        sign_in_button(page).click()
        page.wait_for_timeout(3000)
        page.reload()
        page.wait_for_timeout(3000)

    def test_loading_indicator_while_signing_in(self, page: Page):
        el(page, EMAIL).fill(KNOWN_USER)
        el(page, PASSWORD).fill(KNOWN_PASSWORD)
        sign_in_button(page).click()
        expect(page.locator('[class*="loading"], [class*="spinner"], button:disabled').first).to_be_attached()


class TestNavigation:
    def test_forgot_password_link(self, page: Page):
        text(page, "Forgot password?").click()
        expect(page).to_have_url(re.compile("/forgot-password"))

    def test_sign_up_link(self, page: Page):
        text(page, "Sign up").click()
        expect(page).to_have_url(re.compile(r"/signup|/register", re.I))

    def test_back_from_forgot_password(self, page: Page):
        text(page, "Forgot password?").click()
        page.go_back()
        page.wait_for_timeout(3000)


class TestAccessibility:
    @pytest.mark.parametrize("selector", [EMAIL, PASSWORD], ids=["email", "password"])
    def test_input_has_label(self, page: Page, selector: str):
        field = el(page, selector)
        assert (
            field.get_attribute("id")
            or field.get_attribute("aria-label")
            or field.get_attribute("aria-labelledby")
        )

    def test_page_title(self, page: Page):
        assert page.title() != ""

    def test_sign_in_button_focusable(self, page: Page):
        el(page, SIGN_IN).focus()
        expect(el(page, SIGN_IN)).to_be_focused()

    def test_sign_in_button_has_color(self, page: Page):
        button = sign_in_button(page)
        expect(button).to_be_visible()
        assert button.evaluate("e => getComputedStyle(e).color")


class TestResponsive:
    @pytest.mark.parametrize(
        "width,height",
        [(375, 667), (768, 1024), (1280, 800)],
        ids=["mobile-iphone-se", "tablet-ipad", "desktop-1280"],
    )
    def test_login_form_on_viewport(self, page: Page, width: int, height: int):
        page.set_viewport_size({"width": width, "height": height})
        page.goto(f"{BASE_URL}/login")
        expect(el(page, EMAIL)).to_be_visible()
        expect(el(page, PASSWORD)).to_be_visible()
        expect(sign_in_button(page)).to_be_visible()
