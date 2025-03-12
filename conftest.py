import pytest


@pytest.fixture(scope="session")
def browser_context_args(browser_context_args):
    # Same default viewport as the Cypress suites
    return {**browser_context_args, "viewport": {"width": 1920, "height": 1080}}
