# TaskFlow — Coding Principles

## 1. Clarity Over Cleverness
Explicit variable names, one function = one job, code reads like prose.

## 2. Test-Driven Confidence
Write tests alongside implementation. Use `pytest`. Target ≥90% coverage.

## 3. Fail Fast, Fail Loudly
Validate inputs at boundaries. Raise specific exceptions (e.g. `TaskNotFoundError`), never bare `except:`.

## 4. Minimal Dependencies
Standard library first. Pin versions in `requirements.txt`.

## 5. Clean Architecture
Three layers: CLI → Service → Repository. No business logic in CLI. Storage is abstracted behind a repository interface.

## 6. Documentation as Code
Module docstrings, function docstrings (Args/Returns/Raises), type hints everywhere.

## 7. Consistent Style
PEP 8, `ruff` for linting, `black` for formatting (line-length=100).

## 8. Version Control Discipline
Atomic commits, Conventional Commits format.

---

## Project Structure

```
taskflow/
├── __init__.py
├── models.py       # Task dataclass, Priority enum, Status enum
├── exceptions.py   # TaskFlowError, TaskNotFoundError, DuplicateTaskError, StorageError
├── repository.py   # JsonTaskRepository (JSON file persistence)
├── service.py      # TaskService (business logic)
├── cli.py          # argparse CLI (add, list, complete, delete, search)
tests/
├── __init__.py
├── test_models.py
├── test_exceptions.py
├── test_repository.py
├── test_service.py
├── test_cli.py
claude.md
task.md
results.md
requirements.txt
```
