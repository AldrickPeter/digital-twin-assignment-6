"""Tests for taskflow/models.py — Priority, Status, Task."""

import pytest

from taskflow.models import Priority, Status, Task


class TestPriority:
    """TM-03: Invalid priority raises ValueError."""

    def test_invalid_priority_raises_value_error(self):
        with pytest.raises(ValueError):
            Priority("URGENT")

    def test_all_valid_priorities_accessible(self):
        assert Priority.LOW == "LOW"
        assert Priority.MEDIUM == "MEDIUM"
        assert Priority.HIGH == "HIGH"
        assert Priority.CRITICAL == "CRITICAL"


class TestStatus:
    """TM-04: Default status is TODO."""

    def test_default_status_is_todo(self):
        task = Task(title="Test", description="Desc", priority=Priority.LOW)
        assert task.status == Status.TODO

    def test_all_valid_statuses_accessible(self):
        assert Status.TODO == "TODO"
        assert Status.IN_PROGRESS == "IN_PROGRESS"
        assert Status.DONE == "DONE"


class TestTask:
    """TM-01, TM-02: Task creation and serialization round-trip."""

    def test_create_task_all_fields_match(self):
        """TM-01: Task created with explicit fields has matching attributes."""
        task = Task(
            id="abc-123",
            title="Write tests",
            description="Cover the models module",
            priority=Priority.HIGH,
            status=Status.IN_PROGRESS,
            created_at="2024-01-01T00:00:00+00:00",
            completed_at=None,
        )
        assert task.id == "abc-123"
        assert task.title == "Write tests"
        assert task.description == "Cover the models module"
        assert task.priority == Priority.HIGH
        assert task.status == Status.IN_PROGRESS
        assert task.created_at == "2024-01-01T00:00:00+00:00"
        assert task.completed_at is None

    def test_to_dict_from_dict_round_trip(self):
        """TM-02: Serializing then deserializing a Task produces an equal object."""
        original = Task(
            title="Round trip",
            description="Check serialization",
            priority=Priority.CRITICAL,
            status=Status.DONE,
            completed_at="2024-06-01T12:00:00+00:00",
        )
        reconstructed = Task.from_dict(original.to_dict())
        assert reconstructed.id == original.id
        assert reconstructed.title == original.title
        assert reconstructed.description == original.description
        assert reconstructed.priority == original.priority
        assert reconstructed.status == original.status
        assert reconstructed.created_at == original.created_at
        assert reconstructed.completed_at == original.completed_at

    def test_to_dict_returns_primitive_types(self):
        """to_dict values are JSON-safe primitives (no enum objects)."""
        task = Task(title="Prim", description="", priority=Priority.LOW)
        data = task.to_dict()
        assert isinstance(data["priority"], str)
        assert isinstance(data["status"], str)

    def test_auto_generated_id_is_uuid_string(self):
        """A Task created without an explicit id gets a UUID4 string."""
        import uuid

        task = Task(title="Auto ID", description="", priority=Priority.MEDIUM)
        # Should not raise:
        uuid.UUID(task.id, version=4)
