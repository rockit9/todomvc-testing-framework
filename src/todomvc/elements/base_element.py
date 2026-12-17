"""Base class for every page element.

A page element wraps one Playwright ``Locator`` and gives it a readable name.
Each action and check:

* is written to the run's log file,
* shows up as a named step in the Allure report,
* uses Playwright's auto-waiting (``expect_*`` methods retry until timeout),
  so tests need no manual sleeps.
"""

from __future__ import annotations

import re
from contextlib import AbstractContextManager
from re import Pattern

from playwright.sync_api import Locator, expect

from todomvc.logger import get_logger
from todomvc.steps import step


class BaseElement:
    """A named wrapper around a Playwright locator with logged actions and checks."""

    def __init__(self, locator: Locator, name: str) -> None:
        """Wrap ``locator``; ``name`` is how the element appears in logs and reports."""
        self._locator = locator
        self.name = name
        self._log = get_logger(f"element.{type(self).__name__}")

    def __repr__(self) -> str:
        """Show the element class and its readable name."""
        return f"{type(self).__name__}(name={self.name!r})"

    @property
    def locator(self) -> Locator:
        """The underlying Playwright locator, for cases this class doesn't cover."""
        return self._locator

    def _step(self, action: str) -> AbstractContextManager[None]:
        """Log ``action`` and record it as an Allure step, prefixed with the element name."""
        return step(self._log, f"[{self.name}] {action}")

    def click(self) -> None:
        """Click the element."""
        with self._step("click"):
            self._locator.click()

    def double_click(self) -> None:
        """Double-click the element."""
        with self._step("double-click"):
            self._locator.dblclick()

    def hover(self) -> None:
        """Move the mouse over the element."""
        with self._step("hover"):
            self._locator.hover()

    def expect_visible(self) -> None:
        """Wait until the element is visible."""
        with self._step("expect visible"):
            expect(self._locator).to_be_visible()

    def expect_hidden(self) -> None:
        """Wait until the element is hidden or removed from the page."""
        with self._step("expect hidden / absent"):
            expect(self._locator).to_be_hidden()

    def expect_text(self, text: str | Pattern[str]) -> None:
        """Wait until the element's text matches ``text``."""
        with self._step(f"expect text {text!r}"):
            expect(self._locator).to_have_text(text)

    def expect_css_class(self, css_class: str) -> None:
        """Wait until the element has the CSS class ``css_class``."""
        with self._step(f"expect CSS class {css_class!r}"):
            expect(self._locator).to_have_class(_class_pattern(css_class))

    def expect_no_css_class(self, css_class: str) -> None:
        """Wait until the element no longer has the CSS class ``css_class``."""
        with self._step(f"expect no CSS class {css_class!r}"):
            expect(self._locator).not_to_have_class(_class_pattern(css_class))


def _class_pattern(css_class: str) -> Pattern[str]:
    """Match ``css_class`` as a whole word in the element's class attribute."""
    return re.compile(rf"(^|\s){re.escape(css_class)}(\s|$)")
