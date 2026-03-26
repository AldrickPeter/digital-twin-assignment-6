"""Tests for taskflow/exceptions.py."""

from taskflow.exceptions import (
    DuplicateTaskError,
    StorageError,
    TaskFlowError,
    TaskNotFoundError,
)


class TestTaskNotFoundError:
    """TE-01: TaskNotFoundError str contains the task_id."""

    def test_error_message_contains_task_id(self):
        task_id = "deadbeef-0000-0000-0000-000000000000"
        error = TaskNotFoundError(task_id)
        assert task_id in str(error)

    def test_stores_task_id_attribute(self):
        task_id = "test-id-123"
        error = TaskNotFoundError(task_id)
        assert error.task_id == task_id


class TestExceptionHierarchy:
    """TE-02: All custom exceptions are subclasses of TaskFlowError."""

    def test_task_not_found_is_task_flow_error(self):
        assert issubclass(TaskNotFoundError, TaskFlowError)

    def test_duplicate_task_is_task_flow_error(self):
        assert issubclass(DuplicateTaskError, TaskFlowError)

    def test_storage_error_is_task_flow_error(self):
        assert issubclass(StorageError, TaskFlowError)

    def test_task_flow_error_is_exception(self):
        assert issubclass(TaskFlowError, Exception)

    def test_duplicate_task_error_message_contains_title(self):
        title = "My duplicate task"
        error = DuplicateTaskError(title)
        assert title in str(error)

    def test_storage_error_message_contains_detail(self):
        detail = "permission denied"
        error = StorageError(detail)
        assert detail in str(error)
