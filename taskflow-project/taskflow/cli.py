"""Command-line interface for TaskFlow using argparse."""

from __future__ import annotations

import argparse
import sys
from typing import List, Optional

from taskflow.exceptions import TaskFlowError
from taskflow.models import Priority, Status, Task
from taskflow.repository import JsonTaskRepository
from taskflow.service import TaskService

DEFAULT_DB_PATH = "tasks.json"

# Column widths for aligned table output
_ID_WIDTH = 36
_TITLE_WIDTH = 30
_PRIORITY_WIDTH = 8
_STATUS_WIDTH = 11


def _build_service(db_path: str = DEFAULT_DB_PATH) -> TaskService:
    """Instantiate the service with a JSON repository at the given path."""
    return TaskService(JsonTaskRepository(db_path))


def _print_task_row(task: Task) -> None:
    """Print a single task as an aligned table row."""
    short_id = task.id[:8]
    title = task.title[:_TITLE_WIDTH]
    print(
        f"  {short_id:<8}  {title:<{_TITLE_WIDTH}}  {task.priority.value:<{_PRIORITY_WIDTH}}"
        f"  {task.status.value:<{_STATUS_WIDTH}}"
    )


def _print_task_header() -> None:
    """Print the table header for task listings."""
    print(
        f"  {'ID':<8}  {'TITLE':<{_TITLE_WIDTH}}  {'PRIORITY':<{_PRIORITY_WIDTH}}"
        f"  {'STATUS':<{_STATUS_WIDTH}}"
    )
    print("  " + "-" * (8 + 2 + _TITLE_WIDTH + 2 + _PRIORITY_WIDTH + 2 + _STATUS_WIDTH))


def _print_task_table(tasks: List[Task]) -> None:
    """Print a formatted table of tasks."""
    if not tasks:
        print("No tasks found.")
        return
    _print_task_header()
    for task in tasks:
        _print_task_row(task)


# ------------------------------------------------------------------
# Sub-command handlers
# ------------------------------------------------------------------


def cmd_add(args: argparse.Namespace, service: TaskService) -> int:
    """Handle the `add` sub-command.

    Args:
        args: Parsed CLI arguments.
        service: The TaskService instance to use.

    Returns:
        Exit code (0 = success, 1 = error).
    """
    try:
        priority = Priority(args.priority.upper())
    except ValueError:
        print(
            f"Error: invalid priority '{args.priority}'. Choose from: LOW, MEDIUM, HIGH, CRITICAL"
        )
        return 1

    try:
        task = service.add_task(
            title=args.title,
            description=args.desc or "",
            priority=priority,
        )
        print(f"Added task [{task.id}]: {task.title}")
        return 0
    except TaskFlowError as exc:
        print(f"Error: {exc}")
        return 1


def cmd_list(args: argparse.Namespace, service: TaskService) -> int:
    """Handle the `list` sub-command.

    Args:
        args: Parsed CLI arguments.
        service: The TaskService instance to use.

    Returns:
        Exit code (0 = success, 1 = error).
    """
    status_filter: Optional[Status] = None
    if args.status:
        try:
            status_filter = Status(args.status.upper())
        except ValueError:
            print(f"Error: invalid status '{args.status}'. Choose from: TODO, IN_PROGRESS, DONE")
            return 1

    try:
        tasks = service.list_tasks(status_filter=status_filter)
        _print_task_table(tasks)
        return 0
    except TaskFlowError as exc:
        print(f"Error: {exc}")
        return 1


def cmd_complete(args: argparse.Namespace, service: TaskService) -> int:
    """Handle the `complete` sub-command.

    Args:
        args: Parsed CLI arguments.
        service: The TaskService instance to use.

    Returns:
        Exit code (0 = success, 1 = error).
    """
    try:
        task = service.complete_task(args.task_id)
        print(f"Completed task [{task.id}]: {task.title}")
        return 0
    except TaskFlowError as exc:
        print(f"Error: {exc}")
        return 1


def cmd_delete(args: argparse.Namespace, service: TaskService) -> int:
    """Handle the `delete` sub-command.

    Args:
        args: Parsed CLI arguments.
        service: The TaskService instance to use.

    Returns:
        Exit code (0 = success, 1 = error).
    """
    try:
        task = service.get_task(args.task_id)
        service.delete_task(args.task_id)
        print(f"Deleted task [{task.id}]: {task.title}")
        return 0
    except TaskFlowError as exc:
        print(f"Error: {exc}")
        return 1


def cmd_search(args: argparse.Namespace, service: TaskService) -> int:
    """Handle the `search` sub-command.

    Args:
        args: Parsed CLI arguments.
        service: The TaskService instance to use.

    Returns:
        Exit code (0 = success, 1 = error).
    """
    try:
        tasks = service.search_tasks(args.keyword)
        _print_task_table(tasks)
        return 0
    except TaskFlowError as exc:
        print(f"Error: {exc}")
        return 1


# ------------------------------------------------------------------
# Parser construction
# ------------------------------------------------------------------


def build_parser() -> argparse.ArgumentParser:
    """Build and return the top-level argument parser."""
    parser = argparse.ArgumentParser(
        prog="taskflow",
        description="A simple command-line task manager.",
    )
    subparsers = parser.add_subparsers(dest="command", metavar="COMMAND")

    # add
    add_parser = subparsers.add_parser("add", help="Add a new task")
    add_parser.add_argument("title", help="Short task title")
    add_parser.add_argument("--desc", default="", help="Detailed description")
    add_parser.add_argument(
        "--priority",
        default="MEDIUM",
        help="Task priority: LOW, MEDIUM, HIGH, CRITICAL (default: MEDIUM)",
    )

    # list
    list_parser = subparsers.add_parser("list", help="List tasks")
    list_parser.add_argument(
        "--status",
        choices=["TODO", "IN_PROGRESS", "DONE"],
        help="Filter by status",
    )

    # complete
    complete_parser = subparsers.add_parser("complete", help="Mark a task as done")
    complete_parser.add_argument("task_id", help="UUID of the task to complete")

    # delete
    delete_parser = subparsers.add_parser("delete", help="Delete a task")
    delete_parser.add_argument("task_id", help="UUID of the task to delete")

    # search
    search_parser = subparsers.add_parser("search", help="Search tasks by keyword")
    search_parser.add_argument("keyword", help="Keyword to search for in title and description")

    return parser


# ------------------------------------------------------------------
# Entry point
# ------------------------------------------------------------------

_COMMAND_HANDLERS = {
    "add": cmd_add,
    "list": cmd_list,
    "complete": cmd_complete,
    "delete": cmd_delete,
    "search": cmd_search,
}


def main(argv: Optional[List[str]] = None, db_path: str = DEFAULT_DB_PATH) -> int:
    """Parse arguments and dispatch to the appropriate sub-command handler.

    Args:
        argv: Argument list (defaults to sys.argv[1:] when None).
        db_path: Path to the JSON task storage file.

    Returns:
        Exit code (0 = success, 1 = error).
    """
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command is None:
        parser.print_help()
        return 1

    handler = _COMMAND_HANDLERS.get(args.command)
    if handler is None:
        print(f"Error: unknown command '{args.command}'")
        return 1

    service = _build_service(db_path)
    return handler(args, service)


if __name__ == "__main__":
    sys.exit(main())
