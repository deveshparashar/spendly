# Spec: Login and Logout

## Overview
Let registered users sign in and out. `GET /login` already renders the form, but submitting it returns 405, and `/logout` is a stub. This step checks the submitted email and password against the stored hash, remembers the user in Flask's signed session cookie, and clears it on logout. The navbar changes to match. Every later logged-in feature (profile and expenses) depends on this session.

## Depends on
- Step 1: database setup (`users` table, `get_db()`)
- Step 2: registration (`create_user()`, `app.secret_key`, flash messages)

## Routes
- `GET /login` — render the sign-in form (existing) — public
- `POST /login` — verify credentials, start the session, redirect to `/` — public
- `GET /logout` — clear the session, redirect to `/login` (replaces the stub) — public, harmless when signed out

A signed-in user who opens `/login` or `/register` is redirected to `/`.

## Database changes
No database changes. `users` in `database/db.py` already has `email` and `password_hash`.

New function in `database/db.py`:
- `get_user_by_email(email)` — returns the matching row or `None`. Closes its connection.

## Templates
- **Create:** none
- **Modify:**
  - `templates/login.html` — use `url_for('login')` for the form action; show errors as flashed `error` messages, as `register.html` does, replacing the `error` variable; keep the entered email after a failed attempt
  - `templates/base.html` — when signed in, replace "Sign in" and "Get started" with the user's name and a "Sign out" link

## Files to change
- `app.py`
- `database/db.py`
- `templates/login.html`
- `templates/base.html`

## Files to create
None.

## New dependencies
No new dependencies. Uses Flask's `session` and `werkzeug.security.check_password_hash`.

## Rules for implementation
- No SQLAlchemy or ORMs
- Parameterised queries only
- Passwords hashed with werkzeug; verify with `check_password_hash`
- Use CSS variables — never hardcode hex values
- All templates extend `base.html`
- DB logic lives in `database/db.py`, not in the route
- Internal links and redirects use `url_for()`
- Trim and lowercase the email before lookup; do not alter the password
- Empty fields re-render the form with status 400
- Unknown email and wrong password show the same message, "Invalid email or password", with status 401
- Never put the password back into the form
- Call `session.clear()` before storing `user_id` and `user_name` in the session
- Do not restrict or implement the profile or expense routes; those are later steps

## Definition of done
- [ ] Signing in as `demo@spendly.com` / `demo123` redirects to `/`
- [ ] A newly registered account can sign in
- [ ] The email works in any letter case
- [ ] A wrong password and an unknown email show the same error
- [ ] Empty fields show an error
- [ ] After a failed attempt, the email stays filled in and the password is empty
- [ ] While signed in, the navbar shows the user's name and "Sign out"
- [ ] While signed in, `/login` and `/register` redirect to `/`
- [ ] "Sign out" returns to `/login` and the navbar shows "Sign in" again
- [ ] Opening `/logout` while signed out redirects to `/login` without an error
- [ ] Submitting the sign-in form no longer returns 405
