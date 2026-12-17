# Test Coverage

This document describes what the TodoMVC suite tests and how each requirement from
the brief maps to tests. For setup and
running instructions, see the [README](../README.md).

---

## Summary

| Metric | Value |
|---|---|
| Test functions | 35 |
| Test cases (after parametrization) | **69** |
| Cases for the required scenarios (R1–R7) | **46** |
| Extra cases | 23 |
| Requirements covered | **7 / 7** |
| Browser in the verified run | Chromium |

---

## Requirement-to-test mapping

| # | Requirement (from the brief) | Test functions | Cases |
|---|---|---|---|
| R1 | A new todo item can be added using English text | `test_add_todo_with_english_text` | 4 |
| R2 | A new todo item can be added using non-English characters | `test_add_todo_with_non_english_characters` | 15 |
| R3 | A new todo item can be added that includes numbers | `test_add_todo_with_numbers` | 10 |
| R4 | A todo item can be marked as completed and appears correctly in the "Completed" view | `test_completed_todo_appears_in_completed_view`, `test_completed_todo_is_marked_in_all_view`, `test_multiple_completed_todos_appear_in_completed_view`, `test_reopened_todo_leaves_completed_view` | 4 |
| R5 | A todo item can be deleted and no longer appears in any view | `test_deleted_todo_is_absent_from_all_views` (×2), `test_delete_from_filtered_view`, `test_deleting_last_todo_hides_footer`, `test_deleting_one_duplicate_keeps_the_other`, `test_clear_completed_deletes_only_completed`, `test_editing_todo_to_empty_text_deletes_it` | 7 |
| R6 | The "Active" filter correctly shows only items that are not completed | `test_active_filter_shows_only_active_todos`, `test_active_filter_updates_when_todo_completed`, `test_active_filter_empty_when_all_completed` | 3 |
| R7 | The "Completed" filter correctly shows only items that have been marked as completed | `test_completed_filter_shows_only_completed_todos`, `test_new_todo_not_shown_in_completed_filter`, `test_completed_filter_empty_when_none_completed` | 3 |

---

## Extra coverage (beyond the brief)

| Area | Tests | What is checked |
|---|---|---|
| Mixed input | `test_multiple_todos_are_appended_in_order` | Todos of different kinds are appended in order and appear in All and Active, not Completed |
| Toggle all | `test_toggle_all_completes_every_todo` | "Mark all as complete" moves every todo to Completed and empties Active |
| All filter | `test_all_filter_shows_every_todo` | Switching back to All shows every item in its original order |
| Filter navigation | `test_selected_filter_is_highlighted_and_routed` (×3), `test_deep_link_applies_filter` (×2), `test_browser_back_restores_previous_filter` | The selected link is highlighted and the URL hash updates; opening a filter URL directly applies it; browser Back restores the previous filter |
| Input validation | `test_blank_input_does_not_create_todo` (×3), `test_surrounding_whitespace_is_trimmed`, `test_long_todo_is_shown_in_full` | Blank input is ignored; surrounding whitespace is trimmed; a 1000-character todo is shown in full |
| Rendering safety (XSS) | `test_markup_is_rendered_as_text` (×3) | Markup is shown as plain text, no elements are added to the page, and the injected script never runs |
| Counter | `test_counter_pluralisation` | "1 item left", "2 items left", "0 items left" |
| Editing | `test_edit_todo_text`, `test_escape_cancels_edit` | Double-click edit shows trimmed Unicode text; Escape discards the change |
| Persistence | `test_added_todos_persist_after_reload`, `test_completed_state_persists_after_reload`, `test_deleted_todo_stays_deleted_after_reload` | Added, completed and deleted states all survive a page reload (checked on screen) |

---

## Full test inventory

The **Req.** column links each test to the requirement it covers.

### `tests/test_add_todo.py`

| Test | Req. | Cases | Checks |
|---|---|---|---|
| `test_add_todo_with_english_text` | R1 | 4 | A todo with English text is added exactly as typed |
| `test_add_todo_with_non_english_characters` | R2 | 15 | A todo in another script or with emoji is shown without corruption |
| `test_add_todo_with_numbers` | R3 | 10 | A todo containing numbers is added exactly as typed |
| `test_multiple_todos_are_appended_in_order` | – | 1 | New todos are appended in order and appear in All and Active, not Completed |
| `test_added_todos_persist_after_reload` | – | 1 | Added todos, including Unicode ones, survive a page reload |

### `tests/test_complete_todo.py`

| Test | Req. | Cases | Checks |
|---|---|---|---|
| `test_completed_todo_appears_in_completed_view` | R4 | 1 | Only the completed todo appears in Completed, styled as completed |
| `test_completed_todo_is_marked_in_all_view` | R4 | 1 | In All, the completed todo is marked completed and the others stay active |
| `test_multiple_completed_todos_appear_in_completed_view` | R4 | 1 | Several completed todos appear in Completed in their original order |
| `test_reopened_todo_leaves_completed_view` | R4 | 1 | Un-completing a todo removes it from Completed and returns it to Active |
| `test_toggle_all_completes_every_todo` | – | 1 | "Mark all as complete" moves every todo to Completed and empties Active |
| `test_completed_state_persists_after_reload` | – | 1 | A todo's completed state survives a page reload |

### `tests/test_delete_todo.py`

| Test | Req. | Cases | Checks |
|---|---|---|---|
| `test_deleted_todo_is_absent_from_all_views` | R5 | 2 | A deleted todo, active or completed, is gone from every view |
| `test_delete_from_filtered_view` | R5 | 1 | Deleting a todo while the Active view is open removes it from every view |
| `test_deleting_last_todo_hides_footer` | R5 | 1 | Deleting the only todo empties the list and hides the footer |
| `test_deleting_one_duplicate_keeps_the_other` | R5 | 1 | Deleting one of two same-titled todos leaves the other in place |
| `test_clear_completed_deletes_only_completed` | R5 | 1 | "Clear completed" removes completed todos everywhere and keeps active ones |
| `test_editing_todo_to_empty_text_deletes_it` | R5 | 1 | Saving an edit with empty text deletes the todo, as the TodoMVC spec requires |
| `test_deleted_todo_stays_deleted_after_reload` | – | 1 | A deleted todo doesn't reappear after a page reload; the others remain |

### `tests/test_filters.py`

| Test | Req. | Cases | Checks |
|---|---|---|---|
| `test_active_filter_shows_only_active_todos` | R6 | 1 | Active shows exactly the active todos, in order and unticked |
| `test_completed_filter_shows_only_completed_todos` | R7 | 1 | Completed shows exactly the completed todos, in order and ticked |
| `test_active_filter_updates_when_todo_completed` | R6 | 1 | Completing a todo while Active is open removes it from the view straight away |
| `test_new_todo_not_shown_in_completed_filter` | R7 | 1 | A todo added while Completed is open is counted but not shown there |
| `test_active_filter_empty_when_all_completed` | R6 | 1 | Active is empty once every todo is completed |
| `test_completed_filter_empty_when_none_completed` | R7 | 1 | Completed is empty while no todo is completed |
| `test_all_filter_shows_every_todo` | – | 1 | Switching back to All shows every todo in its original order |
| `test_selected_filter_is_highlighted_and_routed` | – | 3 | Clicking a filter highlights only that link and sets the matching URL hash |
| `test_deep_link_applies_filter` | – | 2 | Opening a filter URL directly selects that filter and shows its todos |
| `test_browser_back_restores_previous_filter` | – | 1 | The browser's Back button returns to the previously selected filter |

### `tests/test_edge_cases.py`

| Test | Req. | Cases | Checks |
|---|---|---|---|
| `test_blank_input_does_not_create_todo` | – | 3 | Submitting empty or whitespace-only text creates nothing |
| `test_surrounding_whitespace_is_trimmed` | – | 1 | Leading and trailing spaces are removed from the todo |
| `test_long_todo_is_shown_in_full` | – | 1 | A 1000-character todo is shown without being cut off |
| `test_markup_is_rendered_as_text` | – | 3 | HTML or script typed into a todo is shown as text and never executed |
| `test_counter_pluralisation` | – | 1 | The counter reads "1 item left", "2 items left" and "0 items left" |
| `test_edit_todo_text` | – | 1 | Editing a todo shows the new, trimmed text and leaves other todos alone |
| `test_escape_cancels_edit` | – | 1 | Pressing Escape while editing discards the change |

---
