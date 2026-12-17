"""Page object for the TodoMVC app (https://demo.playwright.dev/todomvc/)."""

from __future__ import annotations

from enum import Enum

from playwright.sync_api import Page

from todomvc.elements import BaseElement, Button, Checkbox, Link, TextInput, TodoCounter, TodoList
from todomvc.pages.base_page import BasePage


class Filter(Enum):
    """The footer filters: link text and the URL hash each one sets."""

    ALL = ("All", "#/")
    ACTIVE = ("Active", "#/active")
    COMPLETED = ("Completed", "#/completed")

    def __init__(self, label: str, route: str) -> None:
        """Store the filter's link text and URL hash."""
        self.label = label
        self.route = route


class TodoPage(BasePage):
    """The TodoMVC page: its elements and the user-level actions on them."""

    PATH = "#/"

    def __init__(self, page: Page) -> None:
        """Create the page's elements: input, list, counter, filters and buttons."""
        super().__init__(page)
        self.new_todo_input = TextInput(page.get_by_placeholder("What needs to be done?"), "New todo input")
        self.toggle_all = Checkbox(page.get_by_label("Mark all as complete"), "Toggle-all checkbox")
        self.todo_list = TodoList(page.locator("ul.todo-list"), "Todo list")
        self.footer = BaseElement(page.locator("footer.footer"), "Footer")
        self.counter = TodoCounter(page.get_by_test_id("todo-count"), "Items-left counter")
        self.clear_completed_button = Button(
            page.get_by_role("button", name="Clear completed"), "Clear completed button"
        )
        self.filters: dict[Filter, Link] = {
            f: Link(page.get_by_role("link", name=f.label, exact=True), f"Filter '{f.label}'") for f in Filter
        }

    def wait_until_loaded(self) -> None:
        """Wait until the new-todo input is visible."""
        self.new_todo_input.expect_visible()

    def open_route(self, route: Filter) -> None:
        """Open the page straight at a filter URL (for example ``#/active``)."""
        with self._step(f"open route '{route.route}'"):
            self.page.goto(route.route)
            self.wait_until_loaded()

    def add_todo(self, text: str) -> None:
        """Type ``text`` into the new-todo input and press Enter."""
        with self._step(f"add todo {text!r}"):
            self.new_todo_input.submit(text)

    def add_todos(self, *texts: str) -> None:
        """Add several todos, in the given order."""
        for text in texts:
            self.add_todo(text)

    def complete_todo(self, title: str) -> None:
        """Mark the todo titled ``title`` as completed."""
        self.todo_list.item(title).complete()

    def delete_todo(self, title: str) -> None:
        """Delete the todo titled ``title`` with its delete button."""
        self.todo_list.item(title).delete()

    def show(self, view: Filter) -> None:
        """Click a filter link and wait until it is highlighted."""
        with self._step(f"switch to '{view.label}' view"):
            self.filters[view].click()
            self.filters[view].expect_selected()

    def clear_completed(self) -> None:
        """Click "Clear completed"."""
        self.clear_completed_button.click()
