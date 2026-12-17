"""Edge cases beyond the brief: input validation, rendering safety, counter wording, editing."""

import allure
import pytest

from test_data.todos import BLANK_INPUTS, MARKUP_LIKE_TODOS
from todomvc.pages import TodoPage


@allure.title("Empty or whitespace-only input doesn't create a todo: {text!r}")
@pytest.mark.parametrize("text", BLANK_INPUTS.values(), ids=BLANK_INPUTS.keys())
def test_blank_input_does_not_create_todo(todo_page: TodoPage, text: str) -> None:
    """Submitting empty or whitespace-only text creates nothing."""
    todo_page.add_todo(text)

    todo_page.todo_list.expect_empty()
    todo_page.footer.expect_hidden()


@allure.title("Spaces before and after the text are trimmed")
def test_surrounding_whitespace_is_trimmed(todo_page: TodoPage) -> None:
    """Leading and trailing spaces are removed from the todo."""
    todo_page.add_todo("   Trim me   ")

    todo_page.todo_list.expect_titles(["Trim me"])


@allure.title("A very long todo (1000 characters) is shown in full")
def test_long_todo_is_shown_in_full(todo_page: TodoPage) -> None:
    """A 1000-character todo is shown without being cut off."""
    long_text = ("Long todo text 1234567890 " * 40)[:1000].strip()

    todo_page.add_todo(long_text)

    todo_page.todo_list.expect_titles([long_text])


@allure.title("Markup-like text is shown as plain text, not run: {text}")
@pytest.mark.parametrize("text", MARKUP_LIKE_TODOS.values(), ids=MARKUP_LIKE_TODOS.keys())
def test_markup_is_rendered_as_text(todo_page: TodoPage, text: str) -> None:
    """HTML or script typed into a todo is shown as text and never executed."""
    todo_page.add_todo(text)

    todo_page.todo_list.expect_titles([text])
    with allure.step("Check the payload's script didn't run and no markup was added to the DOM"):
        assert todo_page.page.evaluate("() => window.__xss") is None, "Injected script ran"
        title = todo_page.todo_list.item(text).title.locator
        assert title.locator("b, i, script, img").count() == 0, "Todo text was rendered as HTML"


@allure.title("The items-left counter uses the right singular/plural wording")
def test_counter_pluralisation(todo_page: TodoPage) -> None:
    """The counter reads "1 item left", "2 items left" and "0 items left"."""
    todo_page.add_todo("First")
    todo_page.counter.expect_items_left(1)

    todo_page.add_todo("Second")
    todo_page.counter.expect_items_left(2)

    todo_page.toggle_all.check()
    todo_page.counter.expect_items_left(0)


@allure.title("Double-click edits a todo; the new text is trimmed")
def test_edit_todo_text(todo_page: TodoPage) -> None:
    """Editing a todo shows the new, trimmed text and leaves other todos alone."""
    todo_page.add_todos("Original", "Untouched")

    todo_page.todo_list.item("Original").edit("  Edited ✏️ 42  ")

    todo_page.todo_list.expect_titles(["Edited ✏️ 42", "Untouched"])


@allure.title("Pressing Escape cancels an edit")
def test_escape_cancels_edit(todo_page: TodoPage) -> None:
    """Pressing Escape while editing discards the change."""
    todo_page.add_todo("Keep me")
    item = todo_page.todo_list.item("Keep me")

    item.start_editing()
    item.edit_input.fill("Discarded change")
    item.edit_input.press("Escape")

    todo_page.todo_list.expect_titles(["Keep me"])
