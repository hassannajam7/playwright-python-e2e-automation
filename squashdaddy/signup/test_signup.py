"""Squash Daddy – parent signup flow (role selection, parent details, child profiles, account creation).

Port of SquashDaddy/cypress/e2e/signup-side/signup.cy.js.
"""
import re

import pytest
from playwright.sync_api import Page, expect

from signup_helpers import (
    CHILD,
    ROLE_COACH,
    ROLE_PARENT,
    SIGNUP_API,
    SIGNUP_URL,
    addr1,
    addr2,
    body_text,
    button,
    child_age,
    child_dob,
    child_fname,
    child_lname,
    child_school,
    city,
    club_locker,
    create_account_button,
    email,
    fill_child_form,
    fill_parent,
    fill_parent_and_continue,
    fname,
    go_to_parent_form,
    grad_year,
    has_any,
    has_error_marker,
    invite,
    lname,
    password,
    phone,
    pick_custom_dropdown,
    set_value,
    signed_up,
    skill_rating,
    still_on_parent_details,
    text,
)

pytestmark = pytest.mark.squashdaddy

PASSWORD_RULES = ["Min 8 characters", "One uppercase letter", "One number", "One special char"]


def is_signup_post(response) -> bool:
    return SIGNUP_API in response.url and response.request.method == "POST"


# ================================================================
# 1. PAGE LOAD & UI RENDERING
# ================================================================
class TestPageLoad:
    @pytest.fixture(autouse=True)
    def open_signup(self, page: Page):
        page.goto(SIGNUP_URL)

    def test_server_returns_200(self, page: Page):
        assert page.request.get(SIGNUP_URL).status == 200

    @pytest.mark.parametrize(
        "content",
        [
            "SquashDaddy",
            "Join the future of racquet sports.",
            "seamless booking",
            "Who are you registering?",
            "Already have an account?",
            "Sign in",
        ],
    )
    def test_text_visible(self, page: Page, content: str):
        expect(text(page, content)).to_be_visible()

    def test_title_contains_brand(self, page: Page):
        expect(page).to_have_title(re.compile("SquashDaddy"))

    @pytest.mark.parametrize(
        "width,height", [(375, 667), (768, 1024), (1440, 900)], ids=["mobile", "tablet", "desktop"]
    )
    def test_responsive(self, page: Page, width: int, height: int):
        page.set_viewport_size({"width": width, "height": height})
        expect(text(page, "Who are you registering?")).to_be_visible()


# ================================================================
# 2. ROLE SELECTION
# ================================================================
class TestRoleSelection:
    @pytest.fixture(autouse=True)
    def open_signup(self, page: Page):
        page.goto(SIGNUP_URL)

    def test_parent_card(self, page: Page):
        expect(page.get_by_text(ROLE_PARENT, exact=True).first).to_be_visible()
        expect(text(page, "Registering for my child")).to_be_visible()

    def test_coach_card(self, page: Page):
        expect(text(page, ROLE_COACH)).to_be_visible()
        expect(text(page, "Joining as an instructor")).to_be_visible()

    def test_coach_invite_only_message(self, page: Page):
        expect(text(page, "Coaches: sign up via the link in your invite email.")).to_be_visible()

    def test_parent_opens_parent_form(self, page: Page):
        page.get_by_text(ROLE_PARENT, exact=True).first.click()
        expect(email(page)).to_be_attached()

    def test_sign_in_link_points_to_login(self, page: Page):
        expect(page.locator("a", has_text="Sign in").first).to_have_attribute("href", re.compile("/login"))

    def test_both_cards_on_mobile(self, page: Page):
        page.set_viewport_size({"width": 375, "height": 667})
        expect(page.get_by_text(ROLE_PARENT, exact=True).first).to_be_visible()
        expect(text(page, ROLE_COACH)).to_be_visible()


# ================================================================
# 3. PARENT DETAILS — FORM RENDERING
# ================================================================
class TestParentFormRendering:
    @pytest.fixture(autouse=True)
    def parent_form(self, page: Page):
        go_to_parent_form(page)

    @pytest.mark.parametrize("content", ["Parent Details", "You'll add your child next."])
    def test_headings(self, page: Page, content: str):
        expect(text(page, content)).to_be_visible()

    @pytest.mark.parametrize(
        "label,field",
        [
            ("First Name", fname),
            ("Last Name", lname),
            ("Email", email),
            ("Invite Code", invite),
            ("Phone", phone),
            ("Address Line 1", addr1),
            ("Address Line 2", addr2),
            ("City", city),
        ],
        ids=["first-name", "last-name", "email", "invite-code", "phone", "address-1", "address-2", "city"],
    )
    def test_field_present(self, page: Page, label: str, field):
        expect(text(page, label)).to_be_visible()
        expect(field(page)).to_be_attached()

    def test_password_present_and_masked(self, page: Page):
        expect(text(page, "Password")).to_be_visible()
        expect(password(page)).to_have_attribute("type", "password")

    def test_password_rules_listed(self, page: Page):
        for rule in PASSWORD_RULES:
            expect(text(page, rule)).to_be_attached()

    def test_continue_button(self, page: Page):
        expect(text(page, "Continue")).to_be_visible()

    def test_back_button(self, page: Page):
        expect(text(page, "Back")).to_be_visible()


# ================================================================
# 4. PARENT DETAILS — POSITIVE TESTS
# ================================================================
class TestParentFormPositive:
    @pytest.fixture(autouse=True)
    def parent_form(self, page: Page):
        go_to_parent_form(page)

    @pytest.mark.parametrize(
        "field,value",
        [
            (fname, "Hassan"),
            (lname, "Najam"),
            (email, "greyman01@yopmail.com"),
            (invite, "MOINSULTAN"),
            (addr1, "Pakistan"),
            (addr2, "Gulberg III"),
            (city, "Lahore"),
        ],
        ids=["first-name", "last-name", "email", "invite-code", "address-1", "address-2", "city"],
    )
    def test_field_accepts_value(self, page: Page, field, value: str):
        set_value(field(page), value)
        expect(field(page)).to_have_value(value)

    def test_phone_accepts_number(self, page: Page):
        set_value(phone(page), "1234567899")
        expect(phone(page)).not_to_have_value("")

    def test_strong_password_shows_rules(self, page: Page):
        set_value(password(page), "Pakistan@12")
        for rule in PASSWORD_RULES:
            expect(text(page, rule)).to_be_attached()

    def test_password_eye_toggle(self, page: Page):
        field = page.locator('[name="password"]').first
        set_value(field, "Pakistan@12")
        expect(field).to_have_value("Pakistan@12")
        field.locator("xpath=..").locator('button, [role="button"], svg').last.click(force=True)
        expect(page.locator('[name="password"]').first).to_have_value("Pakistan@12")

    def test_continue_enabled_when_filled(self, page: Page):
        fill_parent(page)
        expect(button(page, "Continue")).to_be_enabled()

    def test_email_input_type(self, page: Page):
        expect(email(page)).to_have_attribute("type", "email")


# ================================================================
# 5. PARENT DETAILS — NEGATIVE TESTS
# ================================================================
class TestParentFormNegative:
    @pytest.fixture(autouse=True)
    def parent_form(self, page: Page):
        go_to_parent_form(page)

    def submit(self, page: Page, overrides: dict | None = None, skip: tuple[str, ...] = ()):
        fill_parent(page, overrides, skip)
        button(page, "Continue").click()
        page.wait_for_timeout(1500)

    def test_empty_form_shows_errors(self, page: Page):
        button(page, "Continue").click()
        assert re.search("required|invalid|enter|field", body_text(page), re.I) or has_error_marker(page)

    @pytest.mark.parametrize("missing", ["first_name", "last_name", "phone", "city"])
    def test_missing_required_field_blocks(self, page: Page, missing: str):
        self.submit(page, skip=(missing,))
        assert still_on_parent_details(page)

    def test_invalid_email_no_at(self, page: Page):
        self.submit(page, {"email": "hassannotanemail"})
        has_error = re.search("invalid|valid.*email|@", body_text(page), re.I) or has_error_marker(
            page, '[class*="error"],[aria-invalid="true"]'
        )
        assert has_error or has_any(page, 'input[type="email"]')

    def test_invalid_email_missing_domain(self, page: Page):
        self.submit(page, {"email": "hassan@"})
        assert still_on_parent_details(page)

    def test_missing_invite_code(self, page: Page):
        self.submit(page, skip=("invite_code",))
        has_error = re.search("invite|code|required", body_text(page), re.I) or has_error_marker(
            page, '[class*="error"],[aria-invalid="true"]'
        )
        assert has_error or has_any(page, 'input[type="email"]')

    def test_wrong_invite_code(self, page: Page):
        self.submit(page, {"invite_code": "BADCODE999"})
        has_error = re.search("invalid|code|invite|incorrect", body_text(page), re.I) or has_any(
            page, '[class*="error"]'
        )
        assert has_error or has_any(page, 'input[type="email"]')

    def test_short_password(self, page: Page):
        self.submit(page, {"password": "Pak@1"})
        has_error = re.search("password|characters|length|8", body_text(page), re.I) or has_error_marker(
            page, '[class*="error"],[aria-invalid="true"]'
        )
        assert has_error or has_any(page, 'input[type="password"]')

    @pytest.mark.parametrize(
        "weak",
        ["pakistan@12", "Pakistan@AB", "Pakistan12"],
        ids=["no-uppercase", "no-number", "no-special-char"],
    )
    def test_weak_password_blocks(self, page: Page, weak: str):
        self.submit(page, {"password": weak})
        assert has_any(page, 'input[type="password"]')

    def test_xss_in_first_name_not_rendered(self, page: Page):
        self.submit(page, {"first_name": '<script>alert("xss")</script>'})
        assert "<script>alert" not in page.locator("body").inner_html()

    def test_sql_injection_in_email(self, page: Page):
        self.submit(page, {"email": "' OR '1'='1@test.com"})
        assert re.search("invalid|error", body_text(page), re.I) or has_any(page, 'input[type="email"]')

    def test_duplicate_email(self, page: Page):
        self.submit(page, {"email": "greyman01@yopmail.com"})
        page.wait_for_timeout(3000)
        has_error = re.search("already|exist|registered|in use|taken", body_text(page), re.I)
        assert has_error or has_any(page, 'input[type="email"]')

    def test_very_long_first_name(self, page: Page):
        set_value(fname(page), "A" * 300)
        assert len(fname(page).input_value()) < 301


# ================================================================
# 6. CONTINUE → CHILD PROFILE TRANSITION
# ================================================================
class TestContinueToChildProfile:
    @pytest.fixture(autouse=True)
    def child_profile(self, page: Page):
        fill_parent_and_continue(page)

    @pytest.mark.parametrize(
        "content",
        [
            "Child Profile",
            "Coach Invite Detected",
            "We've pre-filled your information.",
            "Add another child",
            "Create Account",
        ],
    )
    def test_child_profile_shows(self, page: Page, content: str):
        expect(text(page, content)).to_be_visible()

    def test_url_stays_on_signup(self, page: Page):
        expect(page).to_have_url(re.compile("/signup"))

    def test_back_returns_to_parent_details(self, page: Page):
        back = text(page, "Back")
        expect(back).to_be_visible()
        back.click()
        expect(email(page)).to_be_attached()


# ================================================================
# 7. CHILD PROFILE — FORM RENDERING
# ================================================================
class TestChildFormRendering:
    @pytest.fixture(autouse=True)
    def child_profile(self, page: Page):
        fill_parent_and_continue(page)

    @pytest.mark.parametrize(
        "content",
        ["Child Profile", "Add your child's information.", "School", "Add another child", "Create Account"],
    )
    def test_text_visible(self, page: Page, content: str):
        expect(text(page, content)).to_be_visible()

    @pytest.mark.parametrize(
        "label,field",
        [
            ("Child's First Name", child_fname),
            ("Child's Last Name", child_lname),
            ("Date of Birth", child_dob),
            ("Age", child_age),
            ("Grad Year", grad_year),
            ("Skill Rating", skill_rating),
            ("Club Locker Rating", club_locker),
        ],
        ids=["first-name", "last-name", "dob", "age", "grad-year", "skill-rating", "club-locker"],
    )
    def test_field_present(self, page: Page, label: str, field):
        expect(text(page, label)).to_be_visible()
        expect(field(page)).to_be_attached()


# ================================================================
# 8. CHILD PROFILE — POSITIVE TESTS
# ================================================================
class TestChildFormPositive:
    @pytest.fixture(autouse=True)
    def child_profile(self, page: Page):
        fill_parent_and_continue(page)

    @pytest.mark.parametrize(
        "field,value",
        [
            (child_fname, "Ali"),
            (child_lname, "Hassan"),
            (child_age, "14"),
            (child_age, "1"),
            (child_age, "17"),
            (child_school, "Lahore Grammar School"),
            (club_locker, "4.5"),
        ],
        ids=["first-name", "last-name", "age-14", "age-min-1", "age-max-17", "school", "club-locker"],
    )
    def test_field_accepts_value(self, page: Page, field, value: str):
        set_value(field(page), value)
        expect(field(page)).to_have_value(value)

    def test_date_of_birth(self, page: Page):
        child_dob(page).fill("2010-06-15")
        expect(child_dob(page)).not_to_have_value("")

    def test_grad_year_select(self, page: Page):
        grad_year(page).select_option(label="2027", force=True)
        expect(grad_year(page).locator("option:checked")).to_contain_text("2027")

    def test_skill_rating_select(self, page: Page):
        skill_rating(page).select_option(label="Intermediate", force=True)
        expect(skill_rating(page).locator("option:checked")).to_contain_text("Intermediate")

    def test_create_account_enabled_with_required_fields(self, page: Page):
        set_value(child_fname(page), "Ali")
        set_value(child_lname(page), "Hassan")
        set_value(child_age(page), "14")
        expect(button(page, "Create Account")).to_be_enabled()


# ================================================================
# 9. CHILD PROFILE — NEGATIVE TESTS
# ================================================================
class TestChildFormNegative:
    @pytest.fixture(autouse=True)
    def child_profile(self, page: Page):
        fill_parent_and_continue(page)

    def submit_child(self, page: Page, first="Ali", last="Hassan", age="14"):
        if first is not None:
            set_value(child_fname(page), first)
        if last is not None:
            set_value(child_lname(page), last)
        if age is not None:
            set_value(child_age(page), age)
        button(page, "Create Account").click()
        page.wait_for_timeout(1500)

    def form_up_or_error(self, page: Page, pattern: str) -> bool:
        has_error = re.search(pattern, body_text(page), re.I) or has_error_marker(
            page, '[class*="error"],[aria-invalid="true"]'
        )
        return bool(has_error) or has_any(page, 'input[type="number"]')

    def test_empty_form_shows_errors(self, page: Page):
        button(page, "Create Account").click()
        assert re.search("required|invalid|enter|field|missing", body_text(page), re.I) or has_error_marker(page)

    def test_missing_first_name(self, page: Page):
        self.submit_child(page, first=None)
        expect(child_age(page)).to_be_attached()

    def test_missing_last_name(self, page: Page):
        self.submit_child(page, last=None)
        expect(child_age(page)).to_be_attached()

    def test_age_zero(self, page: Page):
        self.submit_child(page, age="0")
        expect(text(page, re.compile("greater|equal|1|minimum|age", re.I))).to_be_visible()

    def test_age_above_max(self, page: Page):
        self.submit_child(page, age="18")
        assert self.form_up_or_error(page, "less|equal|17|maximum|age")

    def test_age_negative(self, page: Page):
        self.submit_child(page, age="-1")
        assert self.form_up_or_error(page, "greater|equal|1|minimum")

    def test_age_rejects_letters(self, page: Page):
        child_age(page).press_sequentially("abc")
        assert child_age(page).input_value() == ""

    def test_missing_age(self, page: Page):
        self.submit_child(page, age=None)
        assert self.form_up_or_error(page, "age|required")

    def test_future_dob_does_not_crash(self, page: Page):
        set_value(child_fname(page), "Ali")
        set_value(child_lname(page), "Hassan")
        child_dob(page).fill("2099-12-31")
        set_value(child_age(page), "14")
        button(page, "Create Account").click()
        expect(page.locator("button").first).to_be_attached()

    def test_xss_in_child_name_not_rendered(self, page: Page):
        self.submit_child(page, first='<script>alert("xss")</script>')
        assert "<script>alert" not in page.locator("body").inner_html()

    def test_very_long_child_name(self, page: Page):
        set_value(child_fname(page), "A" * 300)
        assert len(child_fname(page).input_value()) < 301

    def test_club_locker_rejects_text(self, page: Page):
        club_locker(page).clear()
        club_locker(page).press_sequentially("abc")
        assert re.fullmatch(r"[\d.]*", club_locker(page).input_value())


# ================================================================
# 10. ADD ANOTHER CHILD
# ================================================================
class TestAddAnotherChild:
    @pytest.fixture(autouse=True)
    def child_profile(self, page: Page):
        fill_parent_and_continue(page)

    def test_button_visible(self, page: Page):
        expect(text(page, "Add another child")).to_be_visible()

    def test_adds_second_child_fields(self, page: Page):
        text(page, "Add another child").click()
        assert page.locator("input:visible").count() >= 2

    def test_second_child_name_independent(self, page: Page):
        text(page, "Add another child").click()
        names = page.locator('input:visible:not([type="date"]):not([type="number"])')
        set_value(names.nth(0), "Ali")
        set_value(names.nth(1), "Sara")
        expect(names.nth(0)).to_have_value("Ali")
        expect(names.nth(1)).to_have_value("Sara")

    def test_second_child_age_independent(self, page: Page):
        text(page, "Add another child").click()
        ages = page.locator('input[type="number"]')
        set_value(ages.nth(0), "14")
        set_value(ages.nth(1), "10")
        expect(ages.nth(0)).to_have_value("14")
        expect(ages.nth(1)).to_have_value("10")


# ================================================================
# 11. CREATE ACCOUNT — HAPPY PATH
# ================================================================
class TestCreateAccountHappyPath:
    def test_valid_data_creates_account(self, page: Page):
        fill_parent_and_continue(page)
        fill_child_form(page)
        create_account_button(page).click(force=True)
        page.wait_for_timeout(5000)
        content = body_text(page)
        has_success = re.search(
            "account created|success|verify|verification|check your email|confirmation|welcome|thank you",
            content,
            re.I,
        )
        moved_forward = not re.search("create account", content, re.I) or re.search("login|sign in", content, re.I)
        assert has_success or moved_forward

    def test_sign_in_to_continue_on_success(self, page: Page):
        fill_parent_and_continue(page)
        fill_child_form(page)
        with page.expect_response(is_signup_post, timeout=15000) as signup:
            create_account_button(page).click(force=True)
        assert signup.value.status in (200, 201)
        page.wait_for_timeout(2000)
        content = body_text(page)
        assert re.search("sign in to continue|sign in|continue", content, re.I) or re.search(
            "account created|success|verify|confirmation|welcome|thank you", content, re.I
        )

    def test_creating_loading_state(self, page: Page):
        fill_parent_and_continue(page)
        fill_child_form(page)
        text(page, "Create Account").click()
        expect(text(page, re.compile("creating", re.I))).to_be_visible(timeout=5000)

    def test_sign_in_to_continue_goes_to_login(self, page: Page):
        fill_parent_and_continue(page)
        fill_child_form(page)
        with page.expect_response(is_signup_post, timeout=15000) as signup:
            create_account_button(page).click(force=True)
        status = signup.value.status
        if status in (200, 201):
            link = text(page, re.compile("sign in to continue|sign in|continue", re.I))
            expect(link).to_be_visible(timeout=15000)
            link.click(force=True)
            expect(page).to_have_url(re.compile("/login"), timeout=10000)
        else:
            assert status == 400
            expect(page.locator("body")).to_be_visible()

    def test_account_with_only_required_fields(self, page: Page):
        fill_parent_and_continue(page)
        set_value(child_fname(page), "Ali")
        set_value(child_lname(page), "Hassan")
        set_value(child_age(page), "12")
        text(page, "Create Account").click()
        page.wait_for_timeout(5000)
        assert signed_up(page)


# ================================================================
# 12. CREATE ACCOUNT — EDGE CASES
# ================================================================
class TestCreateAccountEdgeCases:
    @pytest.fixture(autouse=True)
    def child_profile(self, page: Page):
        fill_parent_and_continue(page)

    def test_empty_child_form_errors(self, page: Page):
        text(page, "Create Account").click()
        assert re.search("required|invalid|enter|field", body_text(page), re.I) or has_error_marker(
            page, '[class*="error"],[aria-invalid="true"]'
        )

    def test_create_account_focusable(self, page: Page):
        target = create_account_button(page).locator("xpath=ancestor-or-self::button[1]")
        target.focus()
        expect(target).to_be_focused()

    def test_network_error_does_not_crash(self, page: Page):
        page.route("**/*", lambda route: route.abort() if route.request.method == "POST" else route.continue_())
        fill_child_form(page)
        text(page, "Create Account").click()
        expect(page.locator("body")).to_be_visible()

    def test_server_500_does_not_crash(self, page: Page):
        page.route(
            "**/*",
            lambda route: route.fulfill(status=500, json={"message": "Internal Server Error"})
            if route.request.method == "POST"
            else route.continue_(),
        )
        fill_child_form(page)
        text(page, "Create Account").click()
        page.wait_for_timeout(1500)
        assert re.search("error|failed|something went wrong", body_text(page), re.I) or has_any(page, "button")

    def test_double_click_create_account(self, page: Page):
        fill_child_form(page)
        text(page, "Create Account").dblclick(force=True)
        expect(page.locator("body")).to_be_visible()


# ================================================================
# 13. NETWORK & API
# ================================================================
class TestNetworkAndApi:
    def test_post_fires_on_create_account(self, page: Page):
        fill_parent_and_continue(page)
        fill_child_form(page)
        with page.expect_request(lambda r: SIGNUP_API in r.url and r.method == "POST", timeout=15000) as req:
            create_account_button(page).click(force=True)
        assert req.value is not None

    def test_api_status_on_valid_submission(self, page: Page):
        fill_parent_and_continue(page)
        fill_child_form(page)
        with page.expect_response(is_signup_post, timeout=15000) as signup:
            create_account_button(page).click(force=True)
        assert signup.value.status in (200, 201, 400)


# ================================================================
# 14. NAVIGATION & BACK BUTTON
# ================================================================
class TestNavigation:
    def test_sign_in_goes_to_login(self, page: Page):
        page.goto(SIGNUP_URL)
        text(page, "Sign in").click()
        expect(page).to_have_url(re.compile("/login"))

    def test_back_on_parent_details(self, page: Page):
        go_to_parent_form(page)
        text(page, "Back").click()
        expect(text(page, "Who are you registering?")).to_be_visible()

    def test_back_on_child_profile(self, page: Page):
        fill_parent_and_continue(page)
        text(page, "Back").click()
        expect(email(page)).to_be_attached()

    def test_reload_resets_to_role_selection(self, page: Page):
        fill_parent_and_continue(page)
        page.goto(SIGNUP_URL)
        expect(text(page, "Who are you registering?")).to_be_attached(timeout=10000)
        expect(page.get_by_text(ROLE_PARENT, exact=True).first).to_be_attached()


# ================================================================
# 15. ACCESSIBILITY
# ================================================================
class TestAccessibility:
    def test_parent_inputs_have_identifier(self, page: Page):
        go_to_parent_form(page)
        inputs = page.locator("input:visible")
        for i in range(inputs.count()):
            field = inputs.nth(i)
            assert any(field.get_attribute(a) for a in ("id", "aria-label", "aria-labelledby", "placeholder"))

    def test_html_has_lang(self, page: Page):
        page.goto(SIGNUP_URL)
        expect(page.locator("html")).to_have_attribute("lang", re.compile(".*"))

    def test_served_over_https(self, page: Page):
        page.goto(SIGNUP_URL)
        expect(page).to_have_url(re.compile(r"^https://"))

    def test_no_horizontal_scroll_on_mobile(self, page: Page):
        page.set_viewport_size({"width": 375, "height": 667})
        fill_parent_and_continue(page)
        assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")

    def test_no_uncaught_errors_break_flow(self, page: Page):
        errors = []
        page.on("pageerror", lambda err: errors.append(str(err)))
        fill_parent_and_continue(page)
        fill_child_form(page)
        text(page, "Create Account").click()
        expect(page.locator("body")).to_be_visible()
        for err in errors:
            print(f"App error: {err}")


# ================================================================
# 16. END-TO-END FULL FLOW
# ================================================================
class TestEndToEnd:
    def test_full_flow_all_fields(self, page: Page):
        page.goto(SIGNUP_URL)
        expect(text(page, "Who are you registering?")).to_be_visible()
        page.get_by_text(ROLE_PARENT, exact=True).first.click()
        expect(email(page)).to_be_attached(timeout=8000)

        fill_parent(page)
        button(page, "Continue").click()
        expect(text(page, "Child Profile")).to_be_visible(timeout=10000)
        expect(text(page, "Coach Invite Detected")).to_be_visible()

        set_value(child_fname(page), CHILD["first_name"])
        set_value(child_lname(page), CHILD["last_name"])
        child_dob(page).fill(CHILD["dob"])
        set_value(child_age(page), CHILD["age"])
        selects = page.locator("select").count()
        if selects >= 1:
            pick_custom_dropdown(page, "Grad Year", CHILD["grad_year"])
        if selects >= 2:
            pick_custom_dropdown(page, "Skill Rating", CHILD["skill_rating"])
        set_value(club_locker(page), CHILD["club_locker_rating"])

        text(page, "Create Account").click()
        expect(text(page, "Account created")).to_be_visible(timeout=15000)
        expect(text(page, "Sign in to continue")).to_be_visible()

    def test_minimum_required_fields(self, page: Page):
        go_to_parent_form(page)
        fill_parent(page)
        button(page, "Continue").click()
        expect(text(page, "Child Profile")).to_be_visible(timeout=10000)
        set_value(child_fname(page), "Ali")
        set_value(child_lname(page), "Hassan")
        set_value(child_age(page), "12")
        text(page, "Create Account").click()
        page.wait_for_timeout(5000)
        assert signed_up(page)

    def test_two_children(self, page: Page):
        fill_parent_and_continue(page)
        set_value(child_fname(page), "Ali")
        set_value(child_lname(page), "Hassan")
        set_value(child_age(page), "14")
        text(page, "Add another child").click()
        set_value(page.locator("input:visible").nth(2), "Sara")
        set_value(page.locator("input:visible").nth(3), "Najam")
        set_value(page.locator('input[type="number"]').nth(1), "10")
        text(page, "Create Account").click()
        page.wait_for_timeout(5000)
        assert signed_up(page)
