"""Basic UI controls: button, label, text input, checkbox, link, counter."""

from __future__ import annotations

from playwright.sync_api import expect

from todomvc.elements.base_element import BaseElement


class Button(BaseElement):
    """A clickable button; ``click`` comes from ``BaseElement``."""


class Label(BaseElement):
    """A read-only text element."""


class TextInput(BaseElement):
    """A single-line text field."""

    def fill(self, text: str) -> None:
        """Replace the field's content with ``text``."""
        with self._step(f"fill with {text!r}"):
            self._locator.fill(text)

    def press(self, key: str) -> None:
        """Press a keyboard key (for example ``Enter`` or ``Escape``) in the field."""
        with self._step(f"press {key}"):
            self._locator.press(key)

    def submit(self, text: str) -> None:
        """Type ``text`` and press Enter, the way a user submits the field."""
        self.fill(text)
        self.press("Enter")

    def expect_value(self, value: str) -> None:
        """Wait until the field's value equals ``value``."""
        with self._step(f"expect value {value!r}"):
            expect(self._locator).to_have_value(value)


class Checkbox(BaseElement):
    """A checkbox input."""

    def check(self) -> None:
        """Tick the checkbox and confirm it is ticked."""
        with self._step("check"):
            self._locator.check()

    def expect_checked(self) -> None:
        """Wait until the checkbox is ticked."""
        with self._step("expect checked"):
            expect(self._locator).to_be_checked()

    def expect_unchecked(self) -> None:
        """Wait until the checkbox is not ticked."""
        with self._step("expect unchecked"):
            expect(self._locator).not_to_be_checked()


class Link(BaseElement):
    """A navigation link that is highlighted with the ``selected`` class when active."""

    SELECTED_CLASS = "selected"

    def expect_selected(self) -> None:
        """Wait until the link is highlighted as the current one."""
        self.expect_css_class(self.SELECTED_CLASS)

    def expect_not_selected(self) -> None:
        """Wait until the link is not highlighted."""
        self.expect_no_css_class(self.SELECTED_CLASS)


class TodoCounter(Label):
    """The footer's "N item(s) left" text."""

    def expect_items_left(self, count: int) -> None:
        """Check both the number and the singular/plural wording."""
        expected = f"{count} item left" if count == 1 else f"{count} items left"
        self.expect_text(expected)
