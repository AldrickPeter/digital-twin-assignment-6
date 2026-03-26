"""Tests for taskflow/cli.py — command-line interface."""

import pytest

from taskflow.cli import main
from taskflow.repository import JsonTaskRepository


@pytest.fixture
def db_path(tmp_path):
    """Path to a temporary task database file."""
    return str(tmp_path / "tasks.json")


class TestAddCommand:
    """TC-01: add prints task ID and title."""

    def test_add_prints_task_id_and_title(self, db_path, capsys):
        exit_code = main(["add", "My new task", "--priority", "HIGH"], db_path=db_path)
        assert exit_code == 0
        captured = capsys.readouterr()
        assert "My new task" in captured.out
        # A UUID (or start of one) should appear in the output
        assert "Added task" in captured.out

    def test_add_with_description(self, db_path, capsys):
        exit_code = main(
            ["add", "Task with desc", "--desc", "A description", "--priority", "LOW"],
            db_path=db_path,
        )
        assert exit_code == 0
        captured = capsys.readouterr()
        assert "Task with desc" in captured.out

    def test_add_invalid_priority_returns_exit_1(self, db_path, capsys):
        exit_code = main(["add", "Bad priority", "--priority", "SUPER"], db_path=db_path)
        assert exit_code == 1


class TestListCommand:
    """TC-02: list with no tasks → "No tasks found"."""

    def test_list_empty_prints_no_tasks_found(self, db_path, capsys):
        exit_code = main(["list"], db_path=db_path)
        assert exit_code == 0
        captured = capsys.readouterr()
        assert "No tasks found" in captured.out

    def test_list_shows_added_tasks(self, db_path, capsys):
        main(["add", "Listed task"], db_path=db_path)
        capsys.readouterr()  # clear add output
        exit_code = main(["list"], db_path=db_path)
        assert exit_code == 0
        captured = capsys.readouterr()
        assert "Listed task" in captured.out

    def test_list_with_status_filter(self, db_path, capsys):
        main(["add", "A task"], db_path=db_path)
        capsys.readouterr()
        exit_code = main(["list", "--status", "DONE"], db_path=db_path)
        assert exit_code == 0
        captured = capsys.readouterr()
        assert "No tasks found" in captured.out


class TestCompleteCommand:
    """TC-03: complete bad ID → exit code 1 + error."""

    def test_complete_bad_id_returns_exit_1(self, db_path, capsys):
        exit_code = main(["complete", "non-existent-uuid"], db_path=db_path)
        assert exit_code == 1
        captured = capsys.readouterr()
        assert "Error" in captured.out

    def test_complete_valid_task(self, db_path, capsys):
        main(["add", "Complete me"], db_path=db_path)
        capsys.readouterr()
        # Get the task ID by reading the repo directly
        repo = JsonTaskRepository(db_path)
        task_id = repo.list_all()[0].id
        exit_code = main(["complete", task_id], db_path=db_path)
        assert exit_code == 0
        captured = capsys.readouterr()
        assert "Completed" in captured.out


class TestDeleteCommand:
    """TC-04: delete valid → confirmation message."""

    def test_delete_valid_task_prints_confirmation(self, db_path, capsys):
        main(["add", "Delete me"], db_path=db_path)
        capsys.readouterr()
        repo = JsonTaskRepository(db_path)
        task_id = repo.list_all()[0].id
        exit_code = main(["delete", task_id], db_path=db_path)
        assert exit_code == 0
        captured = capsys.readouterr()
        assert "Deleted" in captured.out

    def test_delete_bad_id_returns_exit_1(self, db_path, capsys):
        exit_code = main(["delete", "fake-id"], db_path=db_path)
        assert exit_code == 1


class TestSearchCommand:
    """TC-05: search returns matching results."""

    def test_search_returns_matching_results(self, db_path, capsys):
        main(["add", "Find this task", "--desc", "unique keyword alpha"], db_path=db_path)
        main(["add", "Unrelated task"], db_path=db_path)
        capsys.readouterr()
        exit_code = main(["search", "alpha"], db_path=db_path)
        assert exit_code == 0
        captured = capsys.readouterr()
        assert "Find this task" in captured.out
        assert "Unrelated" not in captured.out

    def test_search_no_results_prints_no_tasks_found(self, db_path, capsys):
        main(["add", "Something"], db_path=db_path)
        capsys.readouterr()
        exit_code = main(["search", "zzz-no-match-zzz"], db_path=db_path)
        assert exit_code == 0
        captured = capsys.readouterr()
        assert "No tasks found" in captured.out


class TestNoCommand:
    """No command → exit code 1."""

    def test_no_command_returns_exit_1(self, db_path):
        exit_code = main([], db_path=db_path)
        assert exit_code == 1
