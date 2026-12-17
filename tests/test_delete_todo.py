"""Deleting a todo: it must no longer appear in any view."""

import allure
import pytest

from test_data.todos import DELETE_FLOW_TODOS as TODOS
from todomvc.pages import Filter, TodoPage


def _expect_absent_from_every_view(todo_page: TodoPage, deleted: str) -> None:
    """Switch through All, Active and Completed and check ``deleted`` is in none of them."""
    for view in Filter:
        with allure.step(f"'{deleted}' is not in the '{view.label}' view"):
            todo_page.show(view)
            todo_page.todo_list.expect_not_contains(deleted)


@allure.title("A deleted {state} todo is gone from All, Active and Completed")
@pytest.mark.parametrize("state", ["active", "completed"])
def test_deleted_todo_is_absent_from_all_views(todo_page: TodoPage, state: str) -> None:
    """A deleted todo, active or completed, is gone from every view."""
    todo_page.add_todos(*TODOS)
    target = TODOS[1]
    if state == "completed":
        todo_page.complete_todo(target)

    todo_page.delete_todo(target)

    _expect_absent_from_every_view(todo_page, target)
    todo_page.show(Filter.ALL)
    todo_page.todo_list.expect_titles([TODOS[0], TODOS[2]])
    todo_page.counter.expect_items_left(2)


@allure.title("Deleting a todo from the Active view removes it everywhere")
def test_delete_from_filtered_view(todo_page: TodoPage) -> None:
    """Deleting a todo while the Active view is open removes it from every view."""
    todo_page.add_todos(*TODOS)
    todo_page.show(Filter.ACTIVE)

    todo_page.delete_todo(TODOS[0])

    _expect_absent_from_every_view(todo_page, TODOS[0])


@allure.title("Deleting the last todo leaves an empty list and hides the footer")
def test_deleting_last_todo_hides_footer(todo_page: TodoPage) -> None:
    """Deleting the only todo empties the list and hides the footer."""
    todo_page.add_todo(TODOS[0])

    todo_page.delete_todo(TODOS[0])

    todo_page.todo_list.expect_empty()
    todo_page.footer.expect_hidden()


@allure.title("Deleting one of two todos with the same title keeps the other")
def test_deleting_one_duplicate_keeps_the_other(todo_page: TodoPage) -> None:
    """Deleting one of two same-titled todos leaves the other in place."""
    todo_page.add_todos("Duplicate", "Duplicate")

    todo_page.todo_list.item_at(0).delete()

    todo_page.todo_list.expect_titles(["Duplicate"])
    todo_page.counter.expect_items_left(1)


@allure.title("'Clear completed' deletes only completed todos, from every view")
def test_clear_completed_deletes_only_completed(todo_page: TodoPage) -> None:
    """The "Clear completed" button removes completed todos everywhere and keeps active ones."""
    todo_page.add_todos(*TODOS)
    todo_page.complete_todo(TODOS[0])
    todo_page.complete_todo(TODOS[2])

    todo_page.clear_completed()

    _expect_absent_from_every_view(todo_page, TODOS[0])
    _expect_absent_from_every_view(todo_page, TODOS[2])
    todo_page.show(Filter.ALL)
    todo_page.todo_list.expect_titles([TODOS[1]])
    todo_page.clear_completed_button.expect_hidden()


@allure.title("Editing a todo to empty text deletes it (TodoMVC spec)")
def test_editing_todo_to_empty_text_deletes_it(todo_page: TodoPage) -> None:
    """Saving an edit with empty text deletes the todo, as the TodoMVC spec requires."""
    todo_page.add_todos(*TODOS)

    todo_page.todo_list.item(TODOS[1]).edit("")

    _expect_absent_from_every_view(todo_page, TODOS[1])
    todo_page.show(Filter.ALL)
    todo_page.todo_list.expect_titles([TODOS[0], TODOS[2]])


@allure.title("A deleted todo doesn't come back after a page reload")
def test_deleted_todo_stays_deleted_after_reload(todo_page: TodoPage) -> None:
    """A deleted todo doesn't reappear after a page reload; the others remain."""
    todo_page.add_todos(*TODOS)
    todo_page.delete_todo(TODOS[0])

    todo_page.reload()

    _expect_absent_from_every_view(todo_page, TODOS[0])
    todo_page.show(Filter.ALL)
    todo_page.todo_list.expect_titles(TODOS[1:])
