"""Business logic layer for TaskFlow — sits between the CLI and the repository."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import List, Optional

from taskflow.models import Priority, Status, Task
from taskflow.repository import JsonTaskRepository


class TaskService:
    """Coordinates task operations using the repository for persistence.

    Args:
        repository: The storage backend to delegate persistence to.
    """

    def __init__(self, repository: JsonTaskRepository) -> None:
        self._repository = repository

    def add_task(self, title: str, description: str, priority: Priority) -> Task:
        """Create a new task and persist it.

        Args:
            title: Short summary of the task.
            description: Detailed description of the task.
            priority: Urgency level.

        Returns:
            The newly created and persisted Task.
        """
        task = Task(title=title, description=description, priority=priority)
        return self._repository.save(task)

    def complete_task(self, task_id: str) -> Task:
        """Mark a task as DONE and record the completion timestamp.

        This operation is idempotent: calling it on an already-completed task
        leaves completed_at unchanged.

        Args:
            task_id: UUID of the task to complete.

        Returns:
            The updated Task with status DONE.

        Raises:
            TaskNotFoundError: If no task with that ID exists.
        """
        task = self._repository.get(task_id)
        if task.status == Status.DONE:
            return task
        task.status = Status.DONE
        task.completed_at = datetime.now(timezone.utc).isoformat()
        return self._repository.update(task)

    def delete_task(self, task_id: str) -> None:
        """Remove a task from the repository.

        Args:
            task_id: UUID of the task to delete.

        Raises:
            TaskNotFoundError: If no task with that ID exists.
        """
        self._repository.delete(task_id)

    def list_tasks(self, status_filter: Optional[Status] = None) -> List[Task]:
        """Retrieve all tasks, optionally filtered by status.

        Args:
            status_filter: When provided, only return tasks with this status.

        Returns:
            List of Task objects sorted newest first.
        """
        return self._repository.list_all(status_filter=status_filter)

    def search_tasks(self, keyword: str) -> List[Task]:
        """Find tasks whose title or description contains the keyword.

        The search is case-insensitive.

        Args:
            keyword: The string to look for in title and description.

        Returns:
            List of matching Task objects sorted newest first.
        """
        lower_keyword = keyword.lower()
        all_tasks = self._repository.list_all()
        return [
            task
            for task in all_tasks
            if lower_keyword in task.title.lower() or lower_keyword in task.description.lower()
        ]

    def get_task(self, task_id: str) -> Task:
        """Retrieve a single task by its UUID.

        Args:
            task_id: UUID of the task to retrieve.

        Returns:
            The matching Task.

        Raises:
            TaskNotFoundError: If no task with that ID exists.
        """
        return self._repository.get(task_id)
