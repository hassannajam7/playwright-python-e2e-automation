"""Shared locators and flows for the Squash Daddy signup suite.

The signup form inputs have no name or placeholder attributes, so fields are
found by their visible label (label text -> nearest wrapper div -> input), the
same strategy the Cypress suite uses.
"""
import os
import re
import time
from itertools import count

from playwright.sync_api import Locator, Page, expect

BASE_URL = os.getenv("BASE_URL", "https://squashdaddy-v2-staging.onrender.com")
SIGNUP_URL = f"{BASE_URL}/signup"
LOGIN_URL = f"{BASE_URL}/login"

ROLE_PARENT = "Parent"
ROLE_COACH = "Independent Coach"

PARENT = {
    "first_name": "Hassan",
    "last_name": "Najam",
    "invite_code": "MOINSULTAN",
    "phone": "1234567899",
    "address_line1": "Pakistan",
    "city": "Lahore",
    "password": "Pakistan@12",
}

CHILD = {
    "first_name": "Ali",
    "last_name": "Hassan",
    "dob": "2010-06-15",
    "age": "14",
    "school": "Lahore Grammar School",
    "grad_year": "2027",
    "skill_rating": "Intermediate",
    "club_locker_rating": "4.5",
}

SIGNUP_API = "/api/signup/invite/parent"

_run_id = int(time.time())
_counter = count(1)


def next_email() -> str:
    """Unique email per call and per run, so repeated runs don't hit 'already registered'."""
    return f"greyman{_run_id}{next(_counter):02d}@yopmail.com"


# ── generic helpers ───────────────────────────────────────────────
def by_label(page: Page, label, tag: str = "input") -> Locator:
    return page.get_by_text(label).first.locator("xpath=ancestor::div[1]").locator(tag).first


def button(page: Page, label) -> Locator:
    return page.locator("button", has_text=label).first


def text(page: Page, value) -> Locator:
    return page.get_by_text(value).first


def body_text(page: Page) -> str:
    return page.locator("body").inner_text()


def has_any(page: Page, selector: str) -> bool:
    return page.locator(selector).count() > 0


def has_error_marker(page: Page, selector: str = '[class*="error"],[aria-invalid="true"],[role="alert"]') -> bool:
    return has_any(page, selector)


def set_value(locator: Locator, value: str) -> None:
    locator.clear()
    locator.fill(value)


# ── parent details fields ─────────────────────────────────────────
def fname(page: Page) -> Locator:
    return page.locator("input:visible").nth(0)


def lname(page: Page) -> Locator:
    return page.locator("input:visible").nth(1)


def email(page: Page) -> Locator:
    return page.locator('input[type="email"]').first


def invite(page: Page) -> Locator:
    return by_label(page, "Invite Code")


def phone(page: Page) -> Locator:
    return page.locator('input[type="tel"]').first


def addr1(page: Page) -> Locator:
    return by_label(page, "Address Line 1")


def addr2(page: Page) -> Locator:
    return by_label(page, "Address Line 2")


def city(page: Page) -> Locator:
    return by_label(page, re.compile("^City"))


def password(page: Page) -> Locator:
    return page.locator('input[type="password"]').first


# ── child profile fields ──────────────────────────────────────────
def child_fname(page: Page) -> Locator:
    return page.locator("input:visible").nth(0)


def child_lname(page: Page) -> Locator:
    return page.locator("input:visible").nth(1)


def child_dob(page: Page) -> Locator:
    return page.locator('input[type="date"]').first


def child_age(page: Page) -> Locator:
    return page.locator('input[type="number"]').first


def child_school(page: Page) -> Locator:
    return by_label(page, re.compile("^School"))


def grad_year(page: Page) -> Locator:
    return by_label(page, "Grad Year", "select")


def skill_rating(page: Page) -> Locator:
    return by_label(page, "Skill Rating", "select")


def club_locker(page: Page) -> Locator:
    return by_label(page, "Club Locker")


def pick_custom_dropdown(page: Page, label: str, option: str) -> None:
    """The native <select> is hidden behind a custom button: open it, then click the option."""
    by_label(page, label, "button").click(force=True)
    page.wait_for_timeout(300)
    text(page, option).click(force=True)


# ── flows ─────────────────────────────────────────────────────────
def go_to_parent_form(page: Page) -> None:
    page.goto(SIGNUP_URL)
    role = page.get_by_text(ROLE_PARENT, exact=True).first
    expect(role).to_be_visible(timeout=10000)
    role.click()
    page.wait_for_timeout(1500)
    expect(email(page)).to_be_attached(timeout=10000)


def fill_parent(page: Page, overrides: dict | None = None, skip: tuple[str, ...] = ()) -> None:
    data = {**PARENT, "email": next_email(), **(overrides or {})}
    fields = [
        ("first_name", fname),
        ("last_name", lname),
        ("email", email),
        ("invite_code", invite),
        ("phone", phone),
        ("address_line1", addr1),
        ("city", city),
        ("password", password),
    ]
    for key, field in fields:
        if key not in skip:
            set_value(field(page), data[key])


def fill_parent_and_continue(page: Page, address: str | None = None) -> None:
    go_to_parent_form(page)
    fill_parent(page, {"email": address or next_email()})
    button(page, "Continue").click()
    expect(text(page, "Child Profile")).to_be_visible(timeout=10000)


def fill_child_form(page: Page) -> None:
    set_value(child_fname(page), CHILD["first_name"])
    set_value(child_lname(page), CHILD["last_name"])
    if has_any(page, 'input[type="date"]'):
        child_dob(page).fill(CHILD["dob"])
    set_value(child_age(page), CHILD["age"])
    if page.get_by_text("Grad Year").count():
        pick_custom_dropdown(page, "Grad Year", CHILD["grad_year"])
    if page.get_by_text("Skill Rating").count():
        pick_custom_dropdown(page, "Skill Rating", CHILD["skill_rating"])


def create_account_button(page: Page) -> Locator:
    return page.locator(".bg-gradient-to-r").last


def still_on_parent_details(page: Page) -> bool:
    content = body_text(page)
    return bool(re.search("parent details", content, re.I)) or not re.search("child profile", content, re.I)


def signed_up(page: Page) -> bool:
    return bool(re.search("account created|sign in to continue", body_text(page), re.I)) or "/signup" not in page.url
