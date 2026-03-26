"""Tests for taskflow/repository.py — JsonTaskRepository."""

import os
import time

import pytest

from taskflow.exceptions import StorageError, TaskNotFoundError
from taskflow.models import Priority, Status, Task
from taskflow.repository import JsonTaskRepository


@pytest.fixture
def repo(tmp_path):
    """A JsonTaskRepository backed by a temporary file."""
    return JsonTaskRepository(str(tmp_path / "tasks.json"))


@pytest.fixture
def sample_task():
    """A basic Task for use in repository tests."""
    return Task(title="Test task", description="A sample task", priority=Priority.MEDIUM)


class TestInit:
    """TR-06: Init creates file if missing."""

    def test_creates_file_if_missing(self, tmp_path):
        filepath = str(tmp_path / "new_tasks.json")
        assert not os.path.exists(filepath)
        JsonTaskRepository(filepath)
        assert os.path.exists(filepath)

    def test_existing_file_is_preserved(self, tmp_path):
        filepath = str(tmp_path / "existing.json")
        task = Task(title="Existing", description="", priority=Priority.LOW)
        repo = JsonTaskRepository(filepath)
        repo.save(task)
        # Re-init should not wipe the file
        JsonTaskRepository(filepath)
        repo2 = JsonTaskRepository(filepath)
        assert repo2.get(task.id).title == "Existing"


class TestSaveAndGet:
    """TR-01: Save then get → matches."""

    def test_save_then_get_returns_equal_task(self, repo, sample_task):
        repo.save(sample_task)
        retrieved = repo.get(sample_task.id)
        assert retrieved.id == sample_task.id
        assert retrieved.title == sample_task.title
        assert retrieved.priority == sample_task.priority

    def test_get_missing_raises_task_not_found(self, repo):
        """TR-02: Get missing → TaskNotFoundError."""
        with pytest.raises(TaskNotFoundError):
            repo.get("non-existent-id")


class TestListAll:
    """TR-05: list_all returns reverse chronological order."""

    def test_list_all_returns_newest_first(self, repo):
        task_a = Task(title="First", description="", priority=Priority.LOW)
        time.sleep(0.01)  # ensure distinct created_at timestamps
        task_b = Task(title="Second", description="", priority=Priority.HIGH)
        repo.save(task_a)
        repo.save(task_b)
        tasks = repo.list_all()
        assert tasks[0].title == "Second"
        assert tasks[1].title == "First"

    def test_list_all_status_filter(self, repo):
        done_task = Task(title="Done", description="", priority=Priority.LOW, status=Status.DONE)
        todo_task = Task(title="Todo", description="", priority=Priority.LOW, status=Status.TODO)
        repo.save(done_task)
        repo.save(todo_task)
        done_tasks = repo.list_all(status_filter=Status.DONE)
        assert len(done_tasks) == 1
        assert done_tasks[0].title == "Done"

    def test_list_all_empty(self, repo):
        assert repo.list_all() == []


class TestDelete:
    """TR-03, TR-04: Delete removes task; delete missing raises error."""

    def test_delete_removes_from_list_all(self, repo, sample_task):
        """TR-03"""
        repo.save(sample_task)
        repo.delete(sample_task.id)
        assert repo.list_all() == []

    def test_delete_missing_raises_task_not_found(self, repo):
        """TR-04"""
        with pytest.raises(TaskNotFoundError):
            repo.delete("ghost-id")


class TestUpdate:
    """TR-07: Update modifies stored task."""

    def test_update_modifies_stored_task(self, repo, sample_task):
        repo.save(sample_task)
        sample_task.status = Status.DONE
        sample_task.title = "Updated title"
        repo.update(sample_task)
        retrieved = repo.get(sample_task.id)
        assert retrieved.status == Status.DONE
        assert retrieved.title == "Updated title"

    def test_update_missing_raises_task_not_found(self, repo, sample_task):
        with pytest.raises(TaskNotFoundError):
            repo.update(sample_task)


class TestStorageError:
    """StorageError is raised when the file is unreadable."""

    def test_corrupt_file_raises_storage_error(self, tmp_path):
        filepath = str(tmp_path / "corrupt.json")
        with open(filepath, "w") as f:
            f.write("NOT JSON {{{{")
        repo = JsonTaskRepository.__new__(JsonTaskRepository)
        repo.filepath = filepath
        with pytest.raises(StorageError):
            repo._read_tasks()
