# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project

Spendly is a Flask + SQLite expense tracker, built up in numbered steps as a learning project. Amounts are in rupees (₹).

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

- All routes live in `app.py`. The landing, register, login, terms and privacy routes render templates. Logout, profile and add/edit/delete expense return "coming in Step N" strings.
- `database/db.py` is only a comment stating its contract (Step 1): `get_db()` returns a SQLite connection with `row_factory` set and foreign keys enabled, `init_db()` creates tables with `CREATE TABLE IF NOT EXISTS`, and `seed_db()` inserts development data. The database file is `expense_tracker.db` (gitignored).
- `login.html` and `register.html` already POST to `/login` and `/register` and display an `error` variable, but both routes accept only GET, so submitting returns 405.

## Frontend conventions

- Pages extend `templates/base.html`, which provides the navbar and footer and the `title`, `head`, `content` and `scripts` blocks.
- `static/css/style.css` is global and defines the design tokens (CSS variables for colors, fonts and radii); use them in new styles. Page-specific CSS goes in its own file loaded through the `head` block, as `landing.css` does with `lp-` prefixed classes.
- The legal pages reuse `.hero-badge` from `style.css`, so the `hero-*` rules are not all dead even though the landing page now uses `lp-hero`.
- JavaScript is plain, with no framework or bundler. `static/js/main.js` is the shared file; the landing page's video modal is inline in its `scripts` block.
