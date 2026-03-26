"""Tests for taskflow/service.py — TaskService."""

import uuid

import pytest

from taskflow.exceptions import TaskNotFoundError
from taskflow.models import Priority, Status
from taskflow.repository import JsonTaskRepository
from taskflow.service import TaskService


@pytest.fixture
def service(tmp_path):
    """A TaskService backed by a temporary JSON file."""
    repo = JsonTaskRepository(str(tmp_path / "tasks.json"))
    return TaskService(repo)


class TestAddTask:
    """TS-01: add_task returns a Task with a valid UUID."""

    def test_add_task_returns_valid_uuid(self, service):
        task = service.add_task("My task", "Some description", Priority.HIGH)
        uuid.UUID(task.id, version=4)  # raises if invalid

    def test_add_task_stores_correct_fields(self, service):
        task = service.add_task("Store me", "Details", Priority.CRITICAL)
        retrieved = service.get_task(task.id)
        assert retrieved.title == "Store me"
        assert retrieved.description == "Details"
        assert retrieved.priority == Priority.CRITICAL
        assert retrieved.status == Status.TODO


class TestCompleteTask:
    """TS-02, TS-03: complete sets DONE + completed_at; idempotent."""

    def test_complete_sets_done_and_completed_at(self, service):
        """TS-02"""
        task = service.add_task("Finish me", "", Priority.MEDIUM)
        completed = service.complete_task(task.id)
        assert completed.status == Status.DONE
        assert completed.completed_at is not None

    def test_complete_already_done_is_idempotent(self, service):
        """TS-03"""
        task = service.add_task("Already done", "", Priority.LOW)
        first = service.complete_task(task.id)
        second = service.complete_task(task.id)
        assert second.completed_at == first.completed_at
        assert second.status == Status.DONE


class TestDeleteTask:
    """TS-04: delete then get → TaskNotFoundError."""

    def test_delete_then_get_raises_not_found(self, service):
        task = service.add_task("Delete me", "", Priority.LOW)
        service.delete_task(task.id)
        with pytest.raises(TaskNotFoundError):
            service.get_task(task.id)


class TestListTasks:
    """TS-05: list with filter returns correct subset."""

    def test_list_with_status_filter(self, service):
        service.add_task("Todo task", "", Priority.LOW)
        done_task = service.add_task("Done task", "", Priority.LOW)
        service.complete_task(done_task.id)
        done_list = service.list_tasks(status_filter=Status.DONE)
        assert len(done_list) == 1
        assert done_list[0].id == done_task.id

    def test_list_no_filter_returns_all(self, service):
        service.add_task("Task 1", "", Priority.LOW)
        service.add_task("Task 2", "", Priority.HIGH)
        all_tasks = service.list_tasks()
        assert len(all_tasks) == 2


class TestSearchTasks:
    """TS-06, TS-07, TS-08: search by title, description, no match."""

    def test_search_matches_title(self, service):
        """TS-06"""
        service.add_task("Write documentation", "", Priority.LOW)
        service.add_task("Fix bug", "", Priority.HIGH)
        results = service.search_tasks("documentation")
        assert len(results) == 1
        assert results[0].title == "Write documentation"

    def test_search_matches_description(self, service):
        """TS-07"""
        service.add_task("Task A", "Contains the keyword needle here", Priority.LOW)
        service.add_task("Task B", "Nothing relevant", Priority.LOW)
        results = service.search_tasks("needle")
        assert len(results) == 1
        assert results[0].title == "Task A"

    def test_search_is_case_insensitive(self, service):
        service.add_task("UPPERCASE TASK", "", Priority.LOW)
        results = service.search_tasks("uppercase")
        assert len(results) == 1

    def test_search_no_match_returns_empty_list(self, service):
        """TS-08"""
        service.add_task("Unrelated", "", Priority.LOW)
        results = service.search_tasks("zzz-no-match-zzz")
        assert results == []
