"""Coach-side fixtures.

`coach_page` is a page that is already signed in as the coach. The login runs
once per test session and its cookies/localStorage are reused by every test,
the Playwright equivalent of the Cypress suite's cy.session().
"""
import pytest
from playwright.sync_api import Browser, expect

from coach_helpers import LOGIN_URL
from helpers import env


@pytest.fixture(scope="session")
def coach_storage_state(browser: Browser, tmp_path_factory):
    email = env("COACH_EMAIL")
    password = env("COACH_PASSWORD")
    context = browser.new_context(viewport={"width": 1920, "height": 1080})
    page = context.new_page()
    page.goto(LOGIN_URL)
    page.locator('input[type="email"]').first.fill(email)
    page.locator('input[type="password"]').first.fill(password)
    page.locator('button[type="submit"]').first.click()
    expect(page.get_by_text("Signed in successfully")).to_be_visible(timeout=20000)
    page.wait_for_url("**/coach**", timeout=20000)
    path = tmp_path_factory.mktemp("auth") / "coach.json"
    context.storage_state(path=str(path))
    context.close()
    return str(path)


@pytest.fixture
def coach_page(browser: Browser, coach_storage_state):
    context = browser.new_context(
        storage_state=coach_storage_state, viewport={"width": 1920, "height": 1080}
    )
    page = context.new_page()
    yield page
    context.close()
