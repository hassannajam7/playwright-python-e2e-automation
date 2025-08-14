# Playwright + Python – E2E Test Automation

End-to-end UI test automation for two real-world web apps, written in **Python** with **[Playwright](https://playwright.dev/python/)** and **pytest**. **611 tests** across login, signup, dashboards, payments and multi-step forms, including positive, negative, edge-case, accessibility, network and responsive checks.

These suites are a port of my Cypress (JavaScript) suites: [cypress-e2e-test-automation](https://github.com/hassannajam7/cypress-e2e-test-automation).

## Projects

| Folder | App | What is covered | Tests |
| --- | --- | --- | --- |
| [tomarket](tomarket) | ToMarket web app | Sign-in page (UI, validation, remember me, keyboard, security, responsive), admin login, distributors, add user, impersonation, dashboard cards | 46 |
| [squashdaddy/signup](squashdaddy/signup) | Squash Daddy | Login page and multi-step parent signup with child profiles | 181 |
| [squashdaddy/coach](squashdaddy/coach) | Squash Daddy | Coach login, dashboard, inbox, athletes, programs wizard, schedule, Add Session and Block Time modals | 384 |

## Structure

```
.
├── tomarket/
│   ├── test_signin.py              # Sign-in page: UI, validation, remember me, accessibility, responsive
│   └── test_authentication.py      # Admin login, distributors, add user, impersonation, dashboard cards
└── squashdaddy/
    ├── signup/
    │   ├── test_login.py           # Login page
    │   └── test_signup.py          # Parent signup: role, parent details, child profiles, account creation
    └── coach/
        ├── test_coach_login.py     # Coach login, positive and negative
        ├── test_coach_dashboard.py # Nav, stat cards, charts, Stripe banner, ACH payments
        ├── test_coach_inbox.py     # Inbox tabs and notifications
        ├── test_coach_athletes.py  # Athlete roster, search, invite sections
        ├── test_coach_pages.py     # Schedule/Programs/Invoices/Payouts, routing, network, accessibility, E2E
        ├── test_coach_programs.py  # 4-step Add Program wizard and programs list
        ├── test_coach_schedule.py  # Schedule page, week navigation, Add Session modal
        └── test_coach_schedule_modals.py  # Edit Session, Block Time, remove block
```

## Cypress → Playwright mapping

| Cypress | Playwright (Python) |
| --- | --- |
| `cy.session()` login cache | session-scoped `coach_storage_state` fixture, reused by every coach test |
| `cy.intercept()` + `cy.wait('@alias')` | `page.expect_response()` / `page.expect_request()` |
| stubbed 500 / network error | `page.route()` with `route.fulfill()` / `route.abort()` |
| `cy.contains(text)` | `page.get_by_text(text)` |
| `.should('be.visible')` etc. | `expect(locator).to_be_visible()` (auto-waiting) |
| `cy.viewport()` | `page.set_viewport_size()` |
| repeated `it()` blocks | `@pytest.mark.parametrize` |

Fixed `cy.wait(3000)` pauses after each assertion were dropped, since Playwright's `expect` waits on its own.

## Setup

```bash
cd playwright-python-e2e-automation
python -m venv .venv
.venv\Scripts\activate          # macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
playwright install chromium
copy .env.example .env          # macOS/Linux: cp .env.example .env, then fill in test credentials
```

## Running

```bash
pytest                          # everything
pytest tomarket                 # one project
pytest squashdaddy/coach -k inbox
pytest --headed                 # watch the browser
pytest -m squashdaddy           # by marker
```

Credentials are read from `.env` (gitignored). Tests that need a missing credential are skipped, not failed.
