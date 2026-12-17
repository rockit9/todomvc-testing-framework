"""Run settings in one place; each can be overridden with an environment variable.

Values are resolved in this order (first wins): real environment variables, then
the ``.env`` file, then the defaults below. The ``.env`` file is read from the
project root, or from the path in ``TODOMVC_ENV_FILE`` if that is set.

* ``BASE_URL`` is the application under test; ``--base-url`` on the command
  line takes precedence over it.
* Timeouts (ms) are kept well below Playwright's 30 s default so a broken
  locator fails fast instead of stalling the run.
* Viewport, locale and timezone are fixed so runs behave the same on any machine.
* ``REACHABILITY_TIMEOUT_S`` limits the pre-flight check of the application URL.
* ``KEEP_RUNS`` is how many run folders to keep under ``reports/``.
"""

from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parents[2]


def _load_env_file() -> Path | None:
    """Load the ``.env`` file into the environment and return its path, if one was loaded.

    Variables already set in the environment are never overridden. A missing
    default ``.env`` is fine; a missing file named in ``TODOMVC_ENV_FILE`` is an error.
    """
    custom = os.getenv("TODOMVC_ENV_FILE")
    path = Path(custom).expanduser().resolve() if custom else PROJECT_ROOT / ".env"
    if not path.is_file():
        if custom:
            raise FileNotFoundError(f"TODOMVC_ENV_FILE points to a missing file: {path}")
        return None
    load_dotenv(path, override=False)
    return path


def _int_env(name: str, default: int) -> int:
    """Read an integer from environment variable ``name``, or return ``default``."""
    value = os.getenv(name)
    if not value:
        return default
    try:
        return int(value)
    except ValueError:
        raise ValueError(f"{name} must be a whole number, got {value!r}") from None


ENV_FILE = _load_env_file()

BASE_URL = os.getenv("TODOMVC_BASE_URL") or "https://demo.playwright.dev/todomvc/"

ACTION_TIMEOUT_MS = _int_env("TODOMVC_ACTION_TIMEOUT_MS", 10_000)
NAVIGATION_TIMEOUT_MS = _int_env("TODOMVC_NAVIGATION_TIMEOUT_MS", 30_000)
EXPECT_TIMEOUT_MS = _int_env("TODOMVC_EXPECT_TIMEOUT_MS", 5_000)

VIEWPORT = {"width": 1280, "height": 800}
LOCALE = "en-US"
TIMEZONE_ID = "UTC"

REACHABILITY_TIMEOUT_S = _int_env("TODOMVC_REACHABILITY_TIMEOUT_S", 15)

KEEP_RUNS = _int_env("TODOMVC_KEEP_RUNS", 10)
