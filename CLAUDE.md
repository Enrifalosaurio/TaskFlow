# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project

TaskFlow is a server-rendered task manager for students: FastAPI, SQLAlchemy 2.x on SQLite, Pydantic, Jinja2, with Bootstrap 5 and Chart.js from CDN (no frontend build). Requirements are numbered RF-01..RF-12 and RNF-01..RNF-04 in `docs/requisitos.md`; the required stack is in `docs/arquitectura.md`.

This is coursework. `README.md` states that all code was generated with GitHub Copilot Chat in Ask mode, and `docs/prompts/` logs each iteration.

## Rules

- Do not touch the application code unless the user explicitly asks for a fix. If a test reveals a bug, report it instead of fixing it.
- Tests go in `tests/`, each marked `unit`, `integration` or `e2e`.
- Every test has a docstring naming the requirement it covers (RF-xx / RNF-xx).
- Give commands for Windows / PowerShell.
- Test commits use the format `test: ... (prompt-NN)`.

## Commands

Run from the repository root (PowerShell; Python 3.11+ required, this machine uses 3.13):

    py -3.13 -m venv .venv
    .\.venv\Scripts\Activate.ps1
    pip install -r requirements-dev.txt     # requirements.txt alone to only run the app
    playwright install chromium             # once, for the e2e tests
    uvicorn main:app --reload

App at http://127.0.0.1:8000/. There is no linter or CI.

Tests (pytest):

    python -m pytest                                   # all
    python -m pytest -m unit                           # one marker: unit, integration, e2e
    python -m pytest tests/test_file.py::test_name     # a single test

Tests live in `tests/unit`, `tests/integration` and `tests/e2e`. Test dependencies are pinned in `requirements-dev.txt`, `pytest.ini` registers the three markers (with `--strict-markers`), and `.coveragerc` configures branch coverage (`python -m pytest --cov`). The test strategy is in `docs/pruebas/plan-pruebas.md`.

Tests must not touch `taskflow.db`: override `get_db` with a temporary database. The lifespan calls `create_all` on the real engine, so `with TestClient(app)` also needs `main.engine` patched. The fixtures in `tests/conftest.py` do this (`test_engine`, `db_session`, `client`); it also provides `make_task` and `fixed_today`.

## Architecture

Flat layout: `database.py` (engine, `get_db`), `models.py` (`Task` and the `Priority`/`Category` enums), `schemas.py` (form validation), `main.py` (all routes and query logic), `templates/`, `static/`.

- The database URL, `templates/` and `static/` are relative paths, so starting elsewhere breaks the app or creates a second `taskflow.db`.
- There are no migrations. `create_all` in the lifespan only creates missing tables. A change to `Task` or to the enum values (stored with CHECK constraints) does not reach an existing `taskflow.db`; deleting it loses the user's data, so ask first.
- POST routes declare every form field as `str | None = Form()` on purpose: validation happens in `TaskCreate`/`TaskUpdate`, which raise Spanish messages. On failure `form.html` is re-rendered with status 422, the submitted values and one error per field.
- Successful POSTs redirect with 303 to `/?msg=...`, which `base.html` shows as an alert.
- A missing task or an invalid URL filter renders `error.html` (404 / 422).
- `get_filtered_tasks` is shared by the list and `/export.csv`, so filter changes affect both. The CSV uses `;` and UTF-8 with BOM (for Excel).
- The "overdue" rule is written twice: in `list_tasks` and in `task_stats`.

Priority and category options are not fully driven by the enums. Changing them also means updating: the validation messages in `schemas.py` and `filter_validation_message`, the hardcoded `<option>`s in `form.html`, the priority badges in `index.html`, and the positional chart colors in `stats.html`.

## Conventions

- UI text, comments and docstrings are in Spanish; identifiers are in English.
- Each source file starts with a comment holding its relative path.
- Commit history follows `type: RF-xx descripción (prompt-NN)`.
