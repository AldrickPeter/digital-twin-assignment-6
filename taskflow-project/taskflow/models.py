"""Data models for TaskFlow: Priority enum, Status enum, and Task dataclass."""

from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Optional


class Priority(str, Enum):
    """Task priority levels, from lowest to highest urgency."""

    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"


class Status(str, Enum):
    """Lifecycle states for a task."""

    TODO = "TODO"
    IN_PROGRESS = "IN_PROGRESS"
    DONE = "DONE"


@dataclass
class Task:
    """A single unit of work tracked by TaskFlow.

    Args:
        title: Short human-readable summary of the task.
        description: Detailed description of what needs to be done.
        priority: Urgency level of the task.
        id: Unique identifier (UUID4 string). Auto-generated when omitted.
        status: Current lifecycle state. Defaults to TODO.
        created_at: ISO-8601 UTC timestamp of creation. Auto-set when omitted.
        completed_at: ISO-8601 UTC timestamp when the task was marked DONE.
    """

    title: str
    description: str
    priority: Priority
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    status: Status = Status.TODO
    created_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    completed_at: Optional[str] = None

    def to_dict(self) -> dict:
        """Serialize the task to a JSON-serializable dictionary.

        Returns:
            A plain dict with all fields converted to primitive types.
        """
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "priority": self.priority.value,
            "status": self.status.value,
            "created_at": self.created_at,
            "completed_at": self.completed_at,
        }

    @classmethod
    def from_dict(cls, data: dict) -> Task:
        """Reconstruct a Task from a dictionary (e.g. loaded from JSON).

        Args:
            data: Dictionary with task field values.

        Returns:
            A fully-populated Task instance.

        Raises:
            ValueError: If priority or status values are not valid enum members.
        """
        return cls(
            id=data["id"],
            title=data["title"],
            description=data["description"],
            priority=Priority(data["priority"]),
            status=Status(data["status"]),
            created_at=data["created_at"],
            completed_at=data.get("completed_at"),
        )
