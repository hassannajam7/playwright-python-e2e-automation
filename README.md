# Playwright + Python – E2E Test Suites

The same ToMarket and Squash Daddy test cases as the Cypress suites in this repo, rewritten in **Python** with **[Playwright](https://playwright.dev/python/)** and **pytest**. **611 tests** in total.

## Structure

```
Playwright-Python/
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
cd Playwright-Python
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
