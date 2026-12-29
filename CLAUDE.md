# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project

Spendly is a Flask + SQLite expense tracker, built up in numbered steps as a learning project. Amounts are in rupees (₹).

## Architecture

A single-process, server-rendered Flask app. There is no API layer, blueprint structure or client-side routing.

```text
Browser
  │  GET
  ▼
app.py                 module-level `app`; every route is defined here
  │  render_template()
  ▼
templates/*.html       each page extends base.html
  │  url_for('static', ...)
  ▼
static/css, static/js  style.css and main.js on every page; landing.css on "/" only

database/db.py         SQLite layer (expense_tracker.db); app.py initializes it on startup
```

- **Request flow today:** routes take no input and pass no context to templates. Data is written only at startup, when `app.py` calls `init_db()` and `seed_db()`; no route reads it yet.
- **Intended route data flow:** routes in `app.py` get connections from `database/db.py` and pass query results into templates.
- **Authentication:** none yet. There is no `SECRET_KEY` or session handling, both of which login and logout will need.

**Where things belong:**

- New routes → `app.py` only, no blueprints
- DB logic → `database/db.py` only, never inline in routes
- New pages → new `.html` file extending `base.html`
- Page-specific styles → new `.css` file, not inline `<style>` tags

## Code style

- Python: PEP 8, `snake_case` for all variables and functions
- Templates: Jinja2 with `url_for()` for every internal link – never hardcode URLs
- Route functions: one responsibility only – fetch data, render template, done
- DB queries: always use parameterized queries (`?` placeholders) – never f-strings in SQL
- Error handling: use `abort()` for HTTP errors, not bare `return "error string"`

## Tech constraints

- **Flask only** – no FastAPI, no Django, no other web frameworks
- **SQLite only** – no PostgreSQL, no SQLAlchemy ORM, no external DB
- **Vanilla JS only** – no React, no jQuery, no npm packages
- **No new pip packages** – work within `requirements.txt` as-is unless explicitly told otherwise
- Python 3.10+ assumed – f-strings and `match` statements are fine

## Commands

Call the venv's Python directly. Activating the venv does not carry over between separate shell commands, and `pip` then installs outside it.

```bash
python -m venv venv                                        # first time only
venv/Scripts/python.exe -m pip install -r requirements.txt
venv/Scripts/python.exe app.py                             # debug server on http://127.0.0.1:5001
venv/Scripts/python.exe -m pytest
venv/Scripts/python.exe -m pytest path/to/test_file.py::test_name
```

`pytest` and `pytest-flask` are installed, but there are no tests or `conftest.py` yet. `pytest-flask` needs an `app` fixture, to be built from the module-level `app` in `app.py` (there is no app factory). No linter or build step is configured.

## Current state

Much of the app is deliberately unimplemented. Build only the step you are asked for.

- The landing, register, login, terms and privacy routes render templates. Logout, profile and add/edit/delete expense return "coming in Step N" strings.
- Step 1 is done. `database/db.py` provides `get_db()` (rows by column name, foreign keys on; the caller closes the connection), `init_db()` (creates `users` and `expenses`) and `seed_db()` (adds `demo@spendly.com` / `demo123` and 8 sample expenses when `users` is empty). The database file is `expense_tracker.db` (gitignored).
- Importing `app` creates and seeds that file, so tests must set `database.db.DB_PATH` to a temporary path before importing it.
- Expense categories are Food, Transport, Bills, Health, Entertainment, Shopping and Other. The schema does not enforce them.
- `login.html` and `register.html` already POST to `/login` and `/register` and display an `error` variable, but both routes accept only GET, so submitting returns 405.
- `terms.html` and `privacy.html` are placeholder text. The privacy policy describes account features that do not exist yet.

## Implemented vs stub routes

| Route | Status |
|---|---|
| `GET /` | Implemented – renders `landing.html` |
| `GET /register` | Implemented – renders `register.html` |
| `GET /login` | Implemented – renders `login.html` |
| `GET /logout` | Stub – Step 3 |
| `GET /profile` | Stub – Step 4 |
| `GET /expenses/add` | Stub – Step 7 |
| `GET /expenses/<id>/edit` | Stub – Step 8 |
| `GET /expenses/<id>/delete` | Stub – Step 9 |

**Do not implement a stub route unless the active task explicitly targets that step.**

## Frontend conventions

- Pages extend `templates/base.html`, which provides the navbar and footer (including the legal links) and the `title`, `head`, `content` and `scripts` blocks.
- `static/css/style.css` is global and defines the design tokens (CSS variables for colors, fonts and radii); use them in new styles. Page-specific CSS goes in its own file loaded through the `head` block, as `landing.css` does with `lp-` prefixed classes.
- The legal pages reuse `.hero-badge` from `style.css`, so the `hero-*` rules are not all dead even though the landing page now uses `lp-hero`.
- JavaScript is plain, with no framework or bundler. `static/js/main.js` is the shared file; the landing page's video modal is inline in its `scripts` block and uses a placeholder YouTube ID.

## Warnings and things to avoid

- **Never use raw string returns for stub routes** – once a step is implemented, always render a template.
- **Never hardcode URLs** in templates – always use `url_for()`.
- **Never put DB logic in route functions** – it belongs in `database/db.py`.
- **Never install new packages** mid-feature without flagging it – keep `requirements.txt` in sync.
- **Never use JS frameworks** – the frontend is intentionally vanilla.
- **FK enforcement is manual** – SQLite foreign keys are off by default; `get_db()` must run `PRAGMA foreign_keys = ON` on every connection.
- The app runs on **port 5001**, not the Flask default 5000 – don't change this.
