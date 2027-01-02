"""Tests for the database-backed profile page (Step 5)."""

import os
import tempfile
from datetime import date

import pytest

import database.db

# Importing app creates and seeds the database, so redirect it first.
_TMP_DIR = tempfile.TemporaryDirectory()
database.db.DB_PATH = os.path.join(_TMP_DIR.name, "test.db")

from app import app as flask_app  # noqa: E402
from database.queries import (  # noqa: E402
    get_category_breakdown,
    get_recent_transactions,
    get_summary_stats,
    get_user_by_id,
)


@pytest.fixture
def app(tmp_path, monkeypatch):
    """The module-level app on a freshly seeded database for each test."""
    monkeypatch.setattr(database.db, "DB_PATH", str(tmp_path / "test.db"))
    database.db.init_db()
    database.db.seed_db()
    flask_app.config.update(TESTING=True)
    return flask_app


@pytest.fixture
def seed_id(app):
    return database.db.get_user_by_email("demo@spendly.com")["id"]


@pytest.fixture
def empty_id(app):
    return database.db.create_user("New Person", "new@example.com", "password1")


def add_expense(user_id, amount, category, description=None):
    conn = database.db.get_db()
    try:
        with conn:
            conn.execute(
                "INSERT INTO expenses "
                "(user_id, amount, category, date, description) "
                "VALUES (?, ?, ?, ?, ?)",
                (user_id, amount, category, "2026-03-07", description),
            )
    finally:
        conn.close()


def sign_in(client, user_id):
    with client.session_transaction() as session:
        session["user_id"] = user_id


def test_get_user_by_id(seed_id):
    user = get_user_by_id(seed_id)
    assert user["name"] == "Demo User"
    assert user["email"] == "demo@spendly.com"
    # created_at is stored in UTC.
    conn = database.db.get_db()
    created = conn.execute(
        "SELECT created_at FROM users WHERE id = ?", (seed_id,)
    ).fetchone()[0]
    conn.close()
    expected = date.fromisoformat(created[:10]).strftime("%B %Y")
    assert user["member_since"] == expected


def test_get_user_by_id_missing(app):
    assert get_user_by_id(9999) is None


def test_summary_stats(seed_id):
    stats = get_summary_stats(seed_id)
    assert stats["total_spent"] == pytest.approx(346.24)
    assert stats["transaction_count"] == 8
    assert stats["top_category"] == "Bills"


def test_summary_stats_empty(empty_id):
    assert get_summary_stats(empty_id) == {
        "total_spent": 0,
        "transaction_count": 0,
        "top_category": "—",
    }


def test_recent_transactions_newest_first(seed_id):
    rows = get_recent_transactions(seed_id)
    assert len(rows) == 8
    assert set(rows[0]) == {"date", "description", "category", "amount"}
    assert [r["description"] for r in rows] == [
        "Groceries", "Gift wrapping", "New shoes", "Movie tickets",
        "Pharmacy", "Electricity bill", "Auto fare", "Lunch at cafe",
    ]
    assert len(get_recent_transactions(seed_id, limit=3)) == 3


def test_recent_transactions_formatting(empty_id):
    add_expense(empty_id, 10, "Food")
    row = get_recent_transactions(empty_id)[0]
    assert row["date"] == "7 Mar 2026"
    assert row["description"] == ""


def test_recent_transactions_empty(empty_id):
    assert get_recent_transactions(empty_id) == []


def test_category_breakdown(seed_id):
    rows = get_category_breakdown(seed_id)
    assert [(r["name"], r["pct"]) for r in rows] == [
        ("Bills", 35), ("Food", 19), ("Shopping", 16), ("Health", 10),
        ("Transport", 9), ("Entertainment", 7), ("Other", 4),
    ]
    assert rows[1]["amount"] == pytest.approx(66.24)


def test_category_breakdown_rounding_sums_to_100(empty_id):
    for category in ("Food", "Bills", "Other"):
        add_expense(empty_id, 10, category)
    assert [r["pct"] for r in get_category_breakdown(empty_id)] == [34, 33, 33]


def test_category_breakdown_empty(empty_id):
    assert get_category_breakdown(empty_id) == []


def test_profile_signed_out(client):
    response = client.get("/profile")
    assert response.status_code == 302
    assert response.headers["Location"].endswith("/login")


def test_profile_seed_user(client, seed_id):
    sign_in(client, seed_id)
    response = client.get("/profile")
    html = response.get_data(as_text=True)
    assert response.status_code == 200
    for text in ("Demo User", "demo@spendly.com", "₹346.24", "Bills"):
        assert text in html
    assert html.index("Groceries") < html.index("Lunch at cafe")


def test_profile_new_user_sees_no_one_elses_data(client, empty_id):
    sign_in(client, empty_id)
    response = client.get("/profile")
    html = response.get_data(as_text=True)
    assert response.status_code == 200
    assert "₹0.00" in html
    assert "Groceries" not in html
    assert "<progress" not in html
