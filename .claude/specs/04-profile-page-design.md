# Spec: Profile Page Design

## Overview
Replace the `/profile` stub with a designed page that a signed-in user lands on. It shows who they are, a spending summary, their transaction history and a breakdown by category. This step (Step 4 of the roadmap) settles the layout: the user card shows the signed-in account, the spending data is hardcoded in the route, and Step 5 replaces it with database queries without changing the template's variables.

## Depends on
- Step 1: database setup
- Step 2: registration
- Step 3: login and logout (`session["user_id"]`)

## Routes
- `GET /profile` — render the profile page (replaces the stub) — logged-in; signed-out visitors are redirected to `/login`

Change to an existing route: a successful `POST /login` now redirects to `/profile` instead of `/`. This supersedes that line in `03-login-and-logout.md`. A signed-in user who opens `/login` or `/register` is still redirected to `/`.

## Database changes
No database changes.

## Templates
- **Create:** `templates/profile.html`, with these sections:
  - User card: initials avatar, name, email, "Member since"
  - Three stats: total spent, transaction count, top category
  - Transaction history table: description (with the date under it), category badge, amount
  - Breakdown by category: name, total and a `<progress>` bar
- **Modify:** none

The route passes these variables:

| Variable | Shape |
|---|---|
| `user` | `name`, `email`, `initials`, `member_since` |
| `stats` | `total_spent`, `transaction_count`, `top_category` |
| `transactions` | list of `date`, `description`, `category`, `amount` |
| `categories` | list of `name`, `total`, `percent`, largest first |

## Files to change
- `app.py`
- `database/db.py` — `get_user_by_id()` for the user card
- `static/css/style.css` — one colour token per category (`--cat-*`)

## Files to create
- `templates/profile.html`
- `static/css/profile.css`

## New dependencies
No new dependencies.

## Rules for implementation
- No SQLAlchemy or ORMs
- Parameterised queries only
- Passwords hashed with werkzeug
- Use CSS variables — never hardcode hex values
- All templates extend `base.html`
- Page styles go in `static/css/profile.css`, loaded through the `head` block, with no inline styles
- The user card comes from the database; stats, transactions and categories stay hardcoded (Step 5)
- Use `url_for()` for internal links and redirects
- Show amounts in rupees (₹) with two decimals
- Do not implement the expense add, edit or delete routes

## Definition of done
- [ ] Opening `/profile` while signed out redirects to `/login`
- [ ] Signing in as `demo@spendly.com` / `demo123` lands on `/profile`
- [ ] The user card shows the signed-in user's initials, name, email and member-since month
- [ ] The stats show ₹6,550.00, 8 transactions and Shopping
- [ ] The table lists 8 transactions, newest first, each with a category badge
- [ ] The breakdown lists all 7 categories, largest first, with bars
- [ ] At 900px wide and below, the stats and columns stack into one column
- [ ] On a narrow screen the table scrolls inside its card
- [ ] "Sign out" works from the profile page
