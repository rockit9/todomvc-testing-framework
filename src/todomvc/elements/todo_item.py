"""Composite elements: a single todo row, and the list that holds the rows."""

from __future__ import annotations

import re
from collections.abc import Sequence

from playwright.sync_api import Locator, expect

from todomvc.elements.base_element import BaseElement
from todomvc.elements.simple_elements import Button, Checkbox, Label, TextInput

TITLE_TEST_ID = "todo-title"
ITEM_TEST_ID = "todo-item"


class TodoItem(BaseElement):
    """One ``<li>`` in the todo list, with its child elements."""

    COMPLETED_CLASS = "completed"

    def __init__(self, locator: Locator, name: str) -> None:
        """Build the row's child elements: toggle, title, delete button and edit input."""
        super().__init__(locator, name)
        self.toggle = Checkbox(locator.get_by_role("checkbox", name="Toggle Todo"), f"{name} > toggle")
        self.title = Label(locator.get_by_test_id(TITLE_TEST_ID), f"{name} > title")
        self.delete_button = Button(locator.get_by_role("button", name="Delete"), f"{name} > delete button")
        self.edit_input = TextInput(locator.get_by_role("textbox", name="Edit"), f"{name} > edit input")

    def complete(self) -> None:
        """Mark the todo as completed; fails if it is already completed.

        Uses a plain click rather than ``check()``: in the Active view the row
        disappears straight after the click, so ``check()`` couldn't confirm it.
        """
        with self._step("mark as completed"):
            self.toggle.expect_unchecked()
            self.toggle.click()

    def reopen(self) -> None:
        """Mark the todo as active again; fails if it isn't completed.

        Uses a plain click for the same reason as ``complete()``.
        """
        with self._step("mark as active"):
            self.toggle.expect_checked()
            self.toggle.click()

    def delete(self) -> None:
        """Hover the row to reveal its delete (x) button, then click it."""
        with self._step("delete"):
            self.hover()
            self.delete_button.click()

    def start_editing(self) -> None:
        """Double-click the title to open the edit field."""
        with self._step("start editing"):
            self.title.double_click()

    def edit(self, new_text: str) -> None:
        """Replace the todo's text with ``new_text`` and save it with Enter."""
        with self._step(f"edit to {new_text!r}"):
            self.start_editing()
            self.edit_input.fill(new_text)
            self.edit_input.press("Enter")

    def expect_completed(self) -> None:
        """Check the row is styled as completed and its checkbox is ticked."""
        with self._step("expect completed"):
            self.expect_css_class(self.COMPLETED_CLASS)
            self.toggle.expect_checked()

    def expect_active(self) -> None:
        """Check the row is not styled as completed and its checkbox is not ticked."""
        with self._step("expect active (not completed)"):
            self.expect_no_css_class(self.COMPLETED_CLASS)
            self.toggle.expect_unchecked()


class TodoList(BaseElement):
    """The ``<ul class="todo-list">``: lets you find rows and check their titles."""

    def __init__(self, locator: Locator, name: str) -> None:
        """Wrap the list and prepare locators for its rows and their titles."""
        super().__init__(locator, name)
        self._items = locator.get_by_test_id(ITEM_TEST_ID)
        self._titles = locator.get_by_test_id(TITLE_TEST_ID)

    def item(self, title: str) -> TodoItem:
        """Return the row whose title is exactly ``title`` (the first one if repeated)."""
        exact_title = self._locator.page.get_by_test_id(TITLE_TEST_ID).filter(
            has_text=re.compile(rf"^{re.escape(title)}$")
        )
        return TodoItem(self._items.filter(has=exact_title).first, f"Todo {title!r}")

    def item_at(self, index: int) -> TodoItem:
        """Return the row at position ``index`` (0-based)."""
        return TodoItem(self._items.nth(index), f"Todo #{index}")

    def expect_titles(self, titles: Sequence[str]) -> None:
        """Check the list shows exactly ``titles``, in this order."""
        if not titles:
            self.expect_empty()
            return
        with self._step(f"expect exactly {list(titles)!r}"):
            expect(self._titles).to_have_text(list(titles))

    def expect_size(self, count: int) -> None:
        """Check the list has exactly ``count`` rows."""
        with self._step(f"expect {count} item(s)"):
            expect(self._items).to_have_count(count)

    def expect_empty(self) -> None:
        """Check the list has no rows."""
        self.expect_size(0)

    def expect_not_contains(self, title: str) -> None:
        """Check no row has the title ``title``."""
        with self._step(f"expect no item {title!r}"):
            expect(self.item(title).locator).to_have_count(0)
