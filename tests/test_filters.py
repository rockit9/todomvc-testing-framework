"""The All, Active and Completed filters show only matching todos."""

import allure
import pytest

from test_data.todos import (
    FILTER_ACTIVE_TODOS as ACTIVE,
    FILTER_ALL_TODOS_IN_ORDER as ALL_IN_ORDER,
    FILTER_COMPLETED_TODOS as COMPLETED,
)
from todomvc.pages import Filter, TodoPage


@pytest.fixture
def mixed_todos(todo_page: TodoPage) -> None:
    """Add 2 active and 2 completed todos, interleaved, to the page and check they were added."""
    with allure.step("Set up: 2 active and 2 completed todos, interleaved"):
        todo_page.add_todos(*ALL_IN_ORDER)
        todo_page.todo_list.expect_titles(ALL_IN_ORDER)
        for title in COMPLETED:
            todo_page.complete_todo(title)


@allure.title("The Active filter shows only todos that aren't completed")
@pytest.mark.usefixtures("mixed_todos")
def test_active_filter_shows_only_active_todos(todo_page: TodoPage) -> None:
    """Active shows exactly the active todos, in order and unticked."""
    todo_page.show(Filter.ACTIVE)

    todo_page.todo_list.expect_titles(ACTIVE)
    for title in ACTIVE:
        todo_page.todo_list.item(title).expect_active()


@allure.title("The Completed filter shows only completed todos")
@pytest.mark.usefixtures("mixed_todos")
def test_completed_filter_shows_only_completed_todos(todo_page: TodoPage) -> None:
    """Completed shows exactly the completed todos, in order and ticked."""
    todo_page.show(Filter.COMPLETED)

    todo_page.todo_list.expect_titles(COMPLETED)
    for title in COMPLETED:
        todo_page.todo_list.item(title).expect_completed()


@allure.title("Active filter updates live: completing a todo removes it from the view")
@pytest.mark.usefixtures("mixed_todos")
def test_active_filter_updates_when_todo_completed(todo_page: TodoPage) -> None:
    """Completing a todo while Active is open removes it from the view straight away."""
    todo_page.show(Filter.ACTIVE)

    todo_page.complete_todo(ACTIVE[0])

    todo_page.todo_list.expect_titles([ACTIVE[1]])
    todo_page.counter.expect_items_left(1)


@allure.title("Completed filter updates live: a todo added while in this view doesn't show")
@pytest.mark.usefixtures("mixed_todos")
def test_new_todo_not_shown_in_completed_filter(todo_page: TodoPage) -> None:
    """A todo added while Completed is open is counted but not shown there."""
    todo_page.show(Filter.COMPLETED)

    todo_page.add_todo("Added while in Completed view")

    todo_page.todo_list.expect_titles(COMPLETED)
    todo_page.counter.expect_items_left(len(ACTIVE) + 1)


@allure.title("The Active filter is empty when every todo is completed")
def test_active_filter_empty_when_all_completed(todo_page: TodoPage) -> None:
    """Active is empty once every todo is completed."""
    todo_page.add_todos(*ACTIVE)

    todo_page.toggle_all.check()
    todo_page.show(Filter.ACTIVE)

    todo_page.todo_list.expect_empty()


@allure.title("The Completed filter is empty when no todo is completed")
def test_completed_filter_empty_when_none_completed(todo_page: TodoPage) -> None:
    """Completed is empty while no todo is completed."""
    todo_page.add_todos(*ACTIVE)

    todo_page.show(Filter.COMPLETED)

    todo_page.todo_list.expect_empty()


@allure.title("The All filter shows every todo in its original order")
@pytest.mark.usefixtures("mixed_todos")
def test_all_filter_shows_every_todo(todo_page: TodoPage) -> None:
    """Switching back to All shows every todo in its original order."""
    todo_page.show(Filter.COMPLETED)

    todo_page.show(Filter.ALL)

    todo_page.todo_list.expect_titles(ALL_IN_ORDER)


@allure.title("Clicking a filter highlights only that link and updates the URL to {view.route}")
@pytest.mark.parametrize("view", list(Filter), ids=[f.name.lower() for f in Filter])
@pytest.mark.usefixtures("mixed_todos")
def test_selected_filter_is_highlighted_and_routed(todo_page: TodoPage, view: Filter) -> None:
    """Clicking a filter highlights only that link and sets the matching URL hash."""
    todo_page.show(view)

    assert todo_page.url.endswith(view.route), f"URL {todo_page.url!r} should end with {view.route!r}"
    for other in Filter:
        if other is not view:
            todo_page.filters[other].expect_not_selected()


@allure.title("Opening the {view.name} URL directly applies that filter")
@pytest.mark.parametrize(
    ("view", "expected"),
    [(Filter.ACTIVE, ACTIVE), (Filter.COMPLETED, COMPLETED)],
    ids=["active", "completed"],
)
@pytest.mark.usefixtures("mixed_todos")
def test_deep_link_applies_filter(todo_page: TodoPage, view: Filter, expected: list[str]) -> None:
    """Opening a filter URL directly selects that filter and shows its todos."""
    todo_page.open_route(view)

    todo_page.filters[view].expect_selected()
    todo_page.todo_list.expect_titles(expected)


@allure.title("Browser Back returns to the previous filter")
@pytest.mark.usefixtures("mixed_todos")
def test_browser_back_restores_previous_filter(todo_page: TodoPage) -> None:
    """The browser's Back button returns to the previously selected filter."""
    todo_page.show(Filter.ACTIVE)
    todo_page.show(Filter.COMPLETED)

    todo_page.go_back()

    todo_page.filters[Filter.ACTIVE].expect_selected()
    todo_page.todo_list.expect_titles(ACTIVE)
