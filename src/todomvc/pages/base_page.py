"""Base class for page objects."""

from __future__ import annotations

from contextlib import AbstractContextManager

from playwright.sync_api import Page

from todomvc.logger import get_logger
from todomvc.steps import step


class BasePage:
    """Common page actions: open, reload, back and screenshot.

    ``PATH`` is the page's path relative to the base URL (``todomvc.config.BASE_URL``).
    """

    PATH: str = ""

    def __init__(self, page: Page) -> None:
        """Wrap a Playwright ``Page``."""
        self.page = page
        self._log = get_logger(f"page.{type(self).__name__}")

    def _step(self, action: str) -> AbstractContextManager[None]:
        """Log ``action`` and record it as an Allure step, prefixed with the page name."""
        return step(self._log, f"<{type(self).__name__}> {action}")

    @property
    def url(self) -> str:
        """The page's current URL."""
        return self.page.url

    def open(self) -> None:
        """Navigate to ``PATH`` and wait until the page is ready."""
        with self._step(f"open '{self.PATH}'"):
            self.page.goto(self.PATH)
            self.wait_until_loaded()

    def reload(self) -> None:
        """Reload the page and wait until it is ready."""
        with self._step("reload page"):
            self.page.reload()
            self.wait_until_loaded()

    def go_back(self) -> None:
        """Press the browser's Back button."""
        with self._step("browser Back"):
            self.page.go_back()

    def wait_until_loaded(self) -> None:
        """Wait for a key element on the page; subclasses override this."""

    def screenshot(self) -> bytes:
        """Return a full-page PNG screenshot."""
        return self.page.screenshot(full_page=True)
