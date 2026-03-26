# TaskFlow — Development Plan

## Phase 1 — Models (`taskflow/models.py`)

| ID   | Task |
|------|------|
| M-01 | `Priority` enum: LOW, MEDIUM, HIGH, CRITICAL |
| M-02 | `Status` enum: TODO, IN_PROGRESS, DONE |
| M-03 | `Task` dataclass with fields: id (uuid), title, description, priority, status, created_at, completed_at |
| M-04 | `Task.to_dict()` → JSON-serializable dict |
| M-05 | `Task.from_dict(data)` → reconstruct Task from dict |

### Tests
| ID    | Test |
|-------|------|
| TM-01 | Create Task with all fields → all attributes match |
| TM-02 | to_dict → from_dict round-trip → reconstructed equals original |
| TM-03 | Invalid priority raises ValueError |
| TM-04 | Default status is TODO |

---

## Phase 2 — Exceptions (`taskflow/exceptions.py`)

| ID   | Task |
|------|------|
| E-01 | `TaskFlowError(Exception)` base class |
| E-02 | `TaskNotFoundError(TaskFlowError)` — includes task_id in message |
| E-03 | `DuplicateTaskError(TaskFlowError)` — includes title |
| E-04 | `StorageError(TaskFlowError)` — for I/O failures |

### Tests
| ID    | Test |
|-------|------|
| TE-01 | TaskNotFoundError str contains the task_id |
| TE-02 | All custom exceptions are subclasses of TaskFlowError |

---

## Phase 3 — Repository (`taskflow/repository.py`)

| ID   | Task |
|------|------|
| R-01 | `JsonTaskRepository.__init__(filepath)` — creates file if missing |
| R-02 | `save(task)` → persist and return task |
| R-03 | `get(task_id)` → return task or raise TaskNotFoundError |
| R-04 | `list_all(status_filter=None)` → all tasks, newest first |
| R-05 | `delete(task_id)` → remove or raise TaskNotFoundError |
| R-06 | `update(task)` → overwrite or raise TaskNotFoundError |

### Tests
| ID    | Test |
|-------|------|
| TR-01 | Save then get → matches |
| TR-02 | Get missing → TaskNotFoundError |
| TR-03 | Delete removes from list_all |
| TR-04 | Delete missing → TaskNotFoundError |
| TR-05 | list_all returns reverse chronological |
| TR-06 | Init creates file if missing |
| TR-07 | Update modifies stored task |

---

## Phase 4 — Service (`taskflow/service.py`)

| ID   | Task |
|------|------|
| S-01 | `add_task(title, desc, priority)` → create + persist |
| S-02 | `complete_task(task_id)` → set DONE + completed_at (idempotent) |
| S-03 | `delete_task(task_id)` → delegate to repo |
| S-04 | `list_tasks(status_filter=None)` → optionally filtered |
| S-05 | `search_tasks(keyword)` → case-insensitive in title+description |
| S-06 | `get_task(task_id)` → single task by ID |

### Tests
| ID    | Test |
|-------|------|
| TS-01 | add_task returns valid UUID |
| TS-02 | complete sets DONE + completed_at |
| TS-03 | complete already-done is idempotent |
| TS-04 | delete then get → TaskNotFoundError |
| TS-05 | list with filter returns correct subset |
| TS-06 | search matches title |
| TS-07 | search matches description |
| TS-08 | search no match → empty list |

---

## Phase 5 — CLI (`taskflow/cli.py`)

| ID   | Task |
|------|------|
| C-01 | `add` subcommand with --desc and --priority flags |
| C-02 | `list` subcommand with optional --status filter |
| C-03 | `complete <task_id>` subcommand |
| C-04 | `delete <task_id>` subcommand |
| C-05 | `search <keyword>` subcommand |
| C-06 | Aligned table output |
| C-07 | Exit code 0 on success, 1 on error |

### Tests
| ID    | Test |
|-------|------|
| TC-01 | add prints task ID and title |
| TC-02 | list with no tasks → "No tasks found" |
| TC-03 | complete bad ID → exit code 1 + error |
| TC-04 | delete valid → confirmation message |
| TC-05 | search returns matching results |

---

## Quality Gates

| Gate       | Tool                                                        | Pass Criteria        |
|------------|-------------------------------------------------------------|----------------------|
| Tests      | `pytest tests/ -v`                                          | 26/26 pass           |
| Coverage   | `pytest --cov=taskflow`                                     | ≥ 90% lines          |
| Linting    | `ruff check taskflow/ tests/`                               | 0 errors             |
| Formatting | `black --check --line-length 100 taskflow/ tests/`          | 0 changes needed     |

---

## Revision History

- v1.0 — Initial plan created.
- v1.1 — Updated after execution. Three issues fixed post-first-run:
  1. **C-01 / TC-03 acceptance criteria clarified:** `--priority` must NOT use argparse `choices=` because argparse calls `sys.exit(2)` before the handler, breaking the "exit code 1 on error" contract. Validation must live in `cmd_add` using `Priority(value)` → `ValueError`.
  2. **Unused imports removed:** `TaskNotFoundError` from `service.py`, `Priority` and `TaskService` from `test_cli.py` (ruff F401).
  3. **Black line-length:** Error message in `cmd_add` exceeded 100 chars; must be wrapped across lines.
  All 52 tests and all 4 quality gates pass after fixes.
