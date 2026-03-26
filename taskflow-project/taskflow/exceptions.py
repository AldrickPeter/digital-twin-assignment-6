"""Custom exceptions for the TaskFlow application."""


class TaskFlowError(Exception):
    """Base class for all TaskFlow-specific errors."""


class TaskNotFoundError(TaskFlowError):
    """Raised when a task with the given ID does not exist in the repository.

    Args:
        task_id: The ID that was looked up but not found.
    """

    def __init__(self, task_id: str) -> None:
        self.task_id = task_id
        super().__init__(f"Task not found: {task_id}")


class DuplicateTaskError(TaskFlowError):
    """Raised when attempting to save a task whose title already exists.

    Args:
        title: The duplicate title that triggered the error.
    """

    def __init__(self, title: str) -> None:
        self.title = title
        super().__init__(f"A task with this title already exists: {title}")


class StorageError(TaskFlowError):
    """Raised when a storage I/O operation fails (read, write, parse).

    Args:
        message: Human-readable description of the I/O failure.
    """

    def __init__(self, message: str) -> None:
        super().__init__(f"Storage error: {message}")
