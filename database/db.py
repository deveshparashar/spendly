"""SQLite data layer for Spendly."""

import os
import sqlite3
from datetime import date

from werkzeug.security import generate_password_hash

DB_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "spendly.db",
)

# (amount, category, day of month, description)
SAMPLE_EXPENSES = [
    (250.0, "Food", 2, "Lunch at cafe"),
    (120.0, "Transport", 4, "Auto fare"),
    (1850.0, "Bills", 7, "Electricity bill"),
    (600.0, "Health", 11, "Pharmacy"),
    (450.0, "Entertainment", 15, "Movie tickets"),
    (2200.0, "Shopping", 19, "New shoes"),
    (300.0, "Other", 23, "Gift wrapping"),
    (780.0, "Food", 27, "Groceries"),
]


def get_db():
    """Return a connection with row access by name and foreign keys on."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    """Create the tables if they do not exist."""
    conn = get_db()
    try:
        with conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS users (
                    id            INTEGER PRIMARY KEY AUTOINCREMENT,
                    name          TEXT NOT NULL,
                    email         TEXT NOT NULL UNIQUE,
                    password_hash TEXT NOT NULL,
                    created_at    TEXT DEFAULT (datetime('now'))
                )
                """
            )
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS expenses (
                    id          INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id     INTEGER NOT NULL REFERENCES users (id),
                    amount      REAL NOT NULL,
                    category    TEXT NOT NULL,
                    date        TEXT NOT NULL,
                    description TEXT,
                    created_at  TEXT DEFAULT (datetime('now'))
                )
                """
            )
    finally:
        conn.close()


def create_user(name, email, password):
    """Insert a user and return the new id.

    Raises sqlite3.IntegrityError if the email is already registered.
    """
    password_hash = generate_password_hash(password)
    conn = get_db()
    try:
        with conn:
            return conn.execute(
                "INSERT INTO users (name, email, password_hash) "
                "VALUES (?, ?, ?)",
                (name, email, password_hash),
            ).lastrowid
    finally:
        conn.close()


def get_user_by_email(email):
    """Return the user row for an email, or None if there is none."""
    conn = get_db()
    try:
        return conn.execute(
            "SELECT id, name, password_hash FROM users WHERE email = ?",
            (email,),
        ).fetchone()
    finally:
        conn.close()


def get_user_by_id(user_id):
    """Return the user row for an id, or None if there is none."""
    conn = get_db()
    try:
        return conn.execute(
            "SELECT name, email, created_at FROM users WHERE id = ?",
            (user_id,),
        ).fetchone()
    finally:
        conn.close()


def seed_db():
    """Insert a demo user and sample expenses into an empty database."""
    conn = get_db()
    try:
        if conn.execute("SELECT 1 FROM users LIMIT 1").fetchone():
            return

        today = date.today()
        with conn:
            user_id = conn.execute(
                "INSERT INTO users (name, email, password_hash) "
                "VALUES (?, ?, ?)",
                (
                    "Demo User",
                    "demo@spendly.com",
                    generate_password_hash("demo123"),
                ),
            ).lastrowid
            conn.executemany(
                "INSERT INTO expenses "
                "(user_id, amount, category, date, description) "
                "VALUES (?, ?, ?, ?, ?)",
                [
                    (
                        user_id,
                        amount,
                        category,
                        today.replace(day=day).isoformat(),
                        description,
                    )
                    for amount, category, day, description in SAMPLE_EXPENSES
                ],
            )
    finally:
        conn.close()
