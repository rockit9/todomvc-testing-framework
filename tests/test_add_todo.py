"""Adding a todo with English text, non-English characters, and numbers."""

import allure
import pytest

from test_data.todos import ENGLISH_TODOS, NON_ENGLISH_TODOS, TODOS_WITH_NUMBERS
from todomvc.pages import Filter, TodoPage


def _assert_single_todo_added(todo_page: TodoPage, text: str) -> None:
    """Check one active todo with ``text`` is shown and counted, and the input is cleared."""
    todo_page.todo_list.expect_titles([text])
    todo_page.todo_list.item(text).expect_active()
    todo_page.counter.expect_items_left(1)
    todo_page.new_todo_input.expect_value("")


@allure.title("Add a todo with English text: {text}")
@pytest.mark.parametrize("text", ENGLISH_TODOS.values(), ids=ENGLISH_TODOS.keys())
def test_add_todo_with_english_text(todo_page: TodoPage, text: str) -> None:
    """A todo with English text is added exactly as typed."""
    todo_page.add_todo(text)
    _assert_single_todo_added(todo_page, text)


@allure.title("Add a todo with non-English characters: {text}")
@pytest.mark.parametrize("text", NON_ENGLISH_TODOS.values(), ids=NON_ENGLISH_TODOS.keys())
def test_add_todo_with_non_english_characters(todo_page: TodoPage, text: str) -> None:
    """A todo in another script or with emoji is shown without corruption."""
    todo_page.add_todo(text)
    _assert_single_todo_added(todo_page, text)


@allure.title("Add a todo that includes numbers: {text}")
@pytest.mark.parametrize("text", TODOS_WITH_NUMBERS.values(), ids=TODOS_WITH_NUMBERS.keys())
def test_add_todo_with_numbers(todo_page: TodoPage, text: str) -> None:
    """A todo containing numbers is added exactly as typed."""
    todo_page.add_todo(text)
    _assert_single_todo_added(todo_page, text)


@allure.title("Todos of mixed kinds are added in order and show in All and Active")
def test_multiple_todos_are_appended_in_order(todo_page: TodoPage) -> None:
    """New todos are appended in order and appear in All and Active, not Completed."""
    todos = [
        ENGLISH_TODOS["sentence"],
        NON_ENGLISH_TODOS["ukrainian"],
        TODOS_WITH_NUMBERS["number_in_middle"],
    ]

    todo_page.add_todos(*todos)

    todo_page.todo_list.expect_titles(todos)
    todo_page.counter.expect_items_left(len(todos))
    todo_page.show(Filter.ACTIVE)
    todo_page.todo_list.expect_titles(todos)
    todo_page.show(Filter.COMPLETED)
    todo_page.todo_list.expect_empty()


@allure.title("Added todos (including Unicode) are still there after a page reload")
def test_added_todos_persist_after_reload(todo_page: TodoPage) -> None:
    """Added todos, including Unicode ones, survive a page reload."""
    todos = [ENGLISH_TODOS["sentence"], NON_ENGLISH_TODOS["emoji"], NON_ENGLISH_TODOS["arabic_rtl"]]
    todo_page.add_todos(*todos)

    todo_page.reload()

    todo_page.todo_list.expect_titles(todos)
    todo_page.counter.expect_items_left(len(todos))
