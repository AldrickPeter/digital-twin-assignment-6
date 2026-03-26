"""JSON-file-backed repository for Task persistence."""

from __future__ import annotations

import json
import os
from typing import List, Optional

from taskflow.exceptions import StorageError, TaskNotFoundError
from taskflow.models import Status, Task


class JsonTaskRepository:
    """Persists tasks as a JSON array in a local file.

    Each call that mutates state reads the current file, applies the change,
    and writes the entire file back — keeping the storage format simple and
    human-readable at the cost of O(n) writes (acceptable for a CLI tool).

    Args:
        filepath: Path to the JSON file used for storage.
    """

    def __init__(self, filepath: str) -> None:
        self.filepath = filepath
        self._ensure_file_exists()

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _ensure_file_exists(self) -> None:
        """Create an empty JSON task file if it does not already exist."""
        if not os.path.exists(self.filepath):
            self._write_tasks([])

    def _read_tasks(self) -> List[Task]:
        """Load all tasks from the JSON file.

        Returns:
            List of Task objects in the order stored on disk.

        Raises:
            StorageError: If the file cannot be read or parsed.
        """
        try:
            with open(self.filepath, "r", encoding="utf-8") as file_handle:
                raw = json.load(file_handle)
            return [Task.from_dict(record) for record in raw]
        except (OSError, json.JSONDecodeError, KeyError, ValueError) as exc:
            raise StorageError(str(exc)) from exc

    def _write_tasks(self, tasks: List[Task]) -> None:
        """Persist the given list of tasks to the JSON file.

        Args:
            tasks: The complete list of tasks to write.

        Raises:
            StorageError: If the file cannot be written.
        """
        try:
            with open(self.filepath, "w", encoding="utf-8") as file_handle:
                json.dump([task.to_dict() for task in tasks], file_handle, indent=2)
        except OSError as exc:
            raise StorageError(str(exc)) from exc

    # ------------------------------------------------------------------
    # Public interface
    # ------------------------------------------------------------------

    def save(self, task: Task) -> Task:
        """Persist a new task.

        Args:
            task: The Task instance to store.

        Returns:
            The same Task instance (unchanged).

        Raises:
            StorageError: If the underlying file cannot be read or written.
        """
        tasks = self._read_tasks()
        tasks.append(task)
        self._write_tasks(tasks)
        return task

    def get(self, task_id: str) -> Task:
        """Retrieve a single task by its ID.

        Args:
            task_id: The UUID string of the task to find.

        Returns:
            The matching Task.

        Raises:
            TaskNotFoundError: If no task with that ID exists.
            StorageError: If the file cannot be read.
        """
        for task in self._read_tasks():
            if task.id == task_id:
                return task
        raise TaskNotFoundError(task_id)

    def list_all(self, status_filter: Optional[Status] = None) -> List[Task]:
        """Return all tasks, optionally filtered by status, newest first.

        Args:
            status_filter: When provided, only return tasks with this status.

        Returns:
            List of Task objects sorted by created_at descending.

        Raises:
            StorageError: If the file cannot be read.
        """
        tasks = self._read_tasks()
        if status_filter is not None:
            tasks = [task for task in tasks if task.status == status_filter]
        return sorted(tasks, key=lambda task: task.created_at, reverse=True)

    def delete(self, task_id: str) -> None:
        """Remove a task from storage.

        Args:
            task_id: The UUID string of the task to remove.

        Raises:
            TaskNotFoundError: If no task with that ID exists.
            StorageError: If the file cannot be read or written.
        """
        tasks = self._read_tasks()
        remaining = [task for task in tasks if task.id != task_id]
        if len(remaining) == len(tasks):
            raise TaskNotFoundError(task_id)
        self._write_tasks(remaining)

    def update(self, task: Task) -> Task:
        """Overwrite the stored record for an existing task.

        Args:
            task: The updated Task instance (matched by task.id).

        Returns:
            The updated Task instance.

        Raises:
            TaskNotFoundError: If no task with that ID exists.
            StorageError: If the file cannot be read or written.
        """
        tasks = self._read_tasks()
        for index, stored_task in enumerate(tasks):
            if stored_task.id == task.id:
                tasks[index] = task
                self._write_tasks(tasks)
                return task
        raise TaskNotFoundError(task.id)
