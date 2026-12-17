"""Marking a todo as completed, and how it shows in the Completed view."""

import allure

from test_data.todos import COMPLETE_FLOW_TODOS as TODOS
from todomvc.pages import Filter, TodoPage


@allure.title("A completed todo shows in the Completed view, marked as completed")
def test_completed_todo_appears_in_completed_view(todo_page: TodoPage) -> None:
    """Only the completed todo appears in Completed, styled as completed."""
    todo_page.add_todos(*TODOS)
    target = TODOS[1]

    todo_page.complete_todo(target)
    todo_page.show(Filter.COMPLETED)

    todo_page.todo_list.expect_titles([target])
    todo_page.todo_list.item(target).expect_completed()
    todo_page.counter.expect_items_left(len(TODOS) - 1)


@allure.title("A completed todo stays in the All view, marked completed; the others stay active")
def test_completed_todo_is_marked_in_all_view(todo_page: TodoPage) -> None:
    """In All, the completed todo is marked completed and the others stay active."""
    todo_page.add_todos(*TODOS)

    todo_page.complete_todo(TODOS[0])

    todo_page.todo_list.expect_titles(TODOS)
    todo_page.todo_list.item(TODOS[0]).expect_completed()
    for title in TODOS[1:]:
        todo_page.todo_list.item(title).expect_active()
    todo_page.clear_completed_button.expect_visible()


@allure.title("Several completed todos all show in the Completed view, in their original order")
def test_multiple_completed_todos_appear_in_completed_view(todo_page: TodoPage) -> None:
    """Several completed todos appear in Completed in their original order."""
    todo_page.add_todos(*TODOS)

    todo_page.complete_todo(TODOS[2])
    todo_page.complete_todo(TODOS[0])
    todo_page.show(Filter.COMPLETED)

    todo_page.todo_list.expect_titles([TODOS[0], TODOS[2]])
    todo_page.counter.expect_items_left(1)


@allure.title("Marking a completed todo active again removes it from the Completed view")
def test_reopened_todo_leaves_completed_view(todo_page: TodoPage) -> None:
    """Un-completing a todo removes it from Completed and returns it to Active."""
    todo_page.add_todos(*TODOS)
    todo_page.complete_todo(TODOS[0])
    todo_page.show(Filter.COMPLETED)

    todo_page.todo_list.item(TODOS[0]).reopen()

    todo_page.todo_list.expect_empty()
    todo_page.counter.expect_items_left(len(TODOS))
    todo_page.show(Filter.ACTIVE)
    todo_page.todo_list.expect_titles(TODOS)


@allure.title("'Mark all as complete' moves every todo to the Completed view")
def test_toggle_all_completes_every_todo(todo_page: TodoPage) -> None:
    """The "Mark all as complete" toggle moves every todo to Completed and empties Active."""
    todo_page.add_todos(*TODOS)

    todo_page.toggle_all.check()

    todo_page.counter.expect_items_left(0)
    todo_page.show(Filter.COMPLETED)
    todo_page.todo_list.expect_titles(TODOS)
    todo_page.show(Filter.ACTIVE)
    todo_page.todo_list.expect_empty()


@allure.title("Completed status is still there after a page reload")
def test_completed_state_persists_after_reload(todo_page: TodoPage) -> None:
    """A todo's completed state survives a page reload."""
    todo_page.add_todos(*TODOS)
    todo_page.complete_todo(TODOS[1])

    todo_page.reload()

    todo_page.todo_list.item(TODOS[1]).expect_completed()
    todo_page.show(Filter.COMPLETED)
    todo_page.todo_list.expect_titles([TODOS[1]])
