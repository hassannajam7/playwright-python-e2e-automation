"""ToMarket – authentication, distributor and dashboard flows.

Port of Tomarket/cypress/e2e/tomarket-testcases.cy.js.
"""
import re

import pytest
from playwright.sync_api import Page, expect

from helpers import env

pytestmark = pytest.mark.tomarket

SIGN_IN_URL = "https://staging.tomarket.com/authentication/sign-in"
SIGN_UP_URL = "https://staging.tomarket.com/authentication/sign-up"
DISTRIBUTORS_NAV = '[href="/distributors"] > li.MuiListItem-root > .MuiListItem-root > .MuiBox-root'
DASHBOARD_NAV = '[href="/dashboard"] > li.MuiListItem-root > .MuiListItem-root > .MuiBox-root'
TFDD_SELECT = (
    "#root > div.MuiBox-root.css-aim41u > div.MuiBox-root.css-27p57u > div > div > "
    "div.MuiInputBase-root.MuiFilledInput-root.MuiInputBase-colorPrimary.MuiInputBase-fullWidth.css-ibzv4l > div > p"
)


def login_as_admin(page: Page) -> None:
    page.goto(SIGN_IN_URL)
    page.fill("input[name='userEmail']", env("ADMIN_EMAIL"))
    page.fill("input[name='password']", env("ADMIN_PASSWORD"))
    page.click("button[type='submit']")


def open_distributor(page: Page, name: str) -> None:
    page.click(DISTRIBUTORS_NAV)
    page.wait_for_timeout(4000)
    page.fill('input[placeholder="Search..."]', name)
    page.wait_for_timeout(3000)
    page.locator(".MuiTableBody-root > .MuiTableRow-root > :nth-child(1)").first.click()
    page.wait_for_timeout(3500)


def open_dashboard_card(page: Page, card_selector: str) -> None:
    page.click(DASHBOARD_NAV)
    page.wait_for_timeout(2500)
    page.locator(card_selector).first.click()
    page.wait_for_timeout(2500)


def test_login_with_valid_credentials(page: Page):
    login_as_admin(page)
    expect(page).not_to_have_url(re.compile(r"/authentication/sign-in"))
    page.wait_for_timeout(3000)

    # Search customers on Super Admin dashboard
    page.fill("input[placeholder='Search Customers']", "dev")
    page.locator(".MuiStack-root.css-17d36t2").first.click()
    page.wait_for_timeout(3000)


def test_login_with_invalid_credentials(page: Page):
    page.goto(SIGN_IN_URL)
    page.fill("input[name='userEmail']", "wronguser@yopmail.com")
    page.fill("input[name='password']", "WrongPassword123")
    page.click("button[type='submit']")
    expect(page).to_have_url(re.compile(r"/authentication/sign-in"))


def test_forgot_password_request(page: Page):
    page.goto(SIGN_IN_URL)
    page.click('a[href="/forgot-password"]')
    page.fill('input[name="userEmail"]', "testing123@yopmail.com")
    page.click('button[type="submit"]')
    expect(page).to_have_url(re.compile(r"/verify-otp"))


def test_navigate_to_sign_up_page(page: Page):
    page.goto(SIGN_UP_URL)
    expect(page).to_have_url(re.compile(r"/authentication/sign-up"))
    expect(page.locator("form").first).to_be_visible()
    expect(page.get_by_text("Sign Up").first).to_be_visible()

    page.fill("input[name='accountName']", "tester")
    page.fill("input[name='shopifyAppUrl']", "https://tomarket.com/")
    page.fill("input[name='userName']", "Tester")
    address = page.locator(r"#\:r6\:")
    address.fill("Alaska Hwy, Beaver Creek, YT, Canada")
    address.click()
    page.fill("input[name='email']", "Tester404@yopmail.com")
    page.fill("input[name='password']", "Pakistan@123")
    page.fill("input[name='confirmPassword']", "Pakistan@123")
    page.locator("input[type='checkbox']").first.check()
    page.click("button[type='submit']")


def test_admin_can_use_distributor_tab(page: Page):
    login_as_admin(page)
    open_distributor(page, "")

    # External orders
    page.locator(".css-crdyb > :nth-child(1) > .MuiButtonBase-root").first.click()
    page.wait_for_timeout(4500)

    # Add state -> Texas -> save
    page.get_by_role("button", name="Add State").click()
    page.wait_for_timeout(3500)
    page.locator(".MuiTypography-root.MuiTypography-body2.css-1cjouwi").first.click()
    page.locator(".MuiTypography-root", has_text="Texas").first.click()
    page.wait_for_timeout(3000)
    page.click('button[type="submit"]')
    page.wait_for_timeout(3000)

    # Export data
    page.get_by_role("button", name="Export Data").click()
    page.wait_for_timeout(2500)

    # Add new user (shows "duplicate email" if the user already exists)
    page.get_by_role("button", name="Add New User").click()
    page.wait_for_timeout(2000)
    page.fill("input[name='userEmail']", "Testing102@yopmail.com")
    page.fill("input[name='userName']", "Tester102")
    page.click("button[type='submit']")
    page.wait_for_timeout(2500)


def test_admin_can_add_new_user_as_sales_rep(page: Page):
    login_as_admin(page)
    open_distributor(page, "Altamira")

    page.get_by_role("button", name="Add New User").click()
    page.wait_for_timeout(2000)
    page.fill("input[name='userEmail']", "Testing103@yopmail.com")
    page.fill("input[name='userName']", "TesterHsn2")

    page.locator(".MuiSelect-select").first.click()
    page.wait_for_timeout(1000)
    page.locator('[data-value="sales-rep"] > .MuiTypography-root').click()
    page.wait_for_timeout(1000)
    page.click("button[type='submit']")
    page.wait_for_timeout(1000)

    # Toggle sort order twice
    sort_toggle = page.locator(
        ".css-1j7glpb > .css-1ccks4o > .css-1f8neik > .MuiButtonBase-root > .material-icons-round"
    ).first
    sort_toggle.click()
    sort_toggle.click()
    page.wait_for_timeout(3000)


def test_admin_can_impersonate_distributor_and_browse_dashboard(page: Page):
    login_as_admin(page)
    open_distributor(page, "Colorado Food Demo")

    # Impersonate as Distributor Admin
    page.locator(
        ":nth-child(1) > :nth-child(6) > .css-98w4we > .css-12dubtd > .css-1vozqay > .MuiButtonBase-root"
    ).first.click()
    page.wait_for_timeout(2000)

    # Sales card
    page.locator(":nth-child(1) > .MuiPaper-root > .MuiCardContent-root > .MuiTypography-h7").first.click()
    page.wait_for_timeout(2000)

    # Backorders, Aging accounts, Fall-off, Active customers, Top sales rep cards
    open_dashboard_card(
        page,
        "body > div:nth-child(2) > div:nth-child(3) > div:nth-child(3) > div:nth-child(1) > "
        "div:nth-child(2) > div:nth-child(1) > div:nth-child(1)",
    )
    open_dashboard_card(
        page,
        "body > div:nth-child(2) > div:nth-child(3) > div:nth-child(3) > div:nth-child(1) > "
        "div:nth-child(3) > div:nth-child(1) > div:nth-child(1) > h5:nth-child(2)",
    )
    open_dashboard_card(page, "div:nth-child(4) div:nth-child(1) div:nth-child(1) h5:nth-child(3)")
    open_dashboard_card(page, "div:nth-child(5) div:nth-child(1) div:nth-child(1) h5:nth-child(2)")
    open_dashboard_card(page, ".MuiTypography-root.MuiTypography-h7.css-1bqleuc")

    # Top 5 aging accounts
    page.locator(".MuiTypography-root.MuiTypography-h7.MuiTypography-gutterBottom.css-hupayu").first.click()
    page.wait_for_timeout(2500)

    # Top 5 spikes
    open_dashboard_card(page, ":nth-child(4) > .MuiGrid-container > :nth-child(2) > .MuiPaper-root > .MuiCardContent-root")

    # TFDD filter: year to date, then all time
    page.click(DASHBOARD_NAV)
    page.wait_for_timeout(2500)
    for value in ("ytd", "all"):
        page.locator(TFDD_SELECT).click()
        page.wait_for_timeout(1000)
        page.locator(f'[data-value="{value}"] > .MuiTypography-root').click()
        page.wait_for_timeout(2500)
