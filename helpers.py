import os

import pytest
from dotenv import load_dotenv

load_dotenv()


def env(name: str) -> str:
    """Read a credential from the environment (.env), skipping the test if it is missing."""
    value = os.getenv(name)
    if not value:
        pytest.skip(f"{name} is not set; copy .env.example to .env and fill it in")
    return value
