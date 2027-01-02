"""Read queries for the profile page."""

from datetime import datetime

from database.db import get_db


def get_user_by_id(user_id):
    """Return name, email and member_since for a user, or None."""
    conn = get_db()
    try:
        row = conn.execute(
            "SELECT name, email, created_at FROM users WHERE id = ?",
            (user_id,),
        ).fetchone()
    finally:
        conn.close()

    if row is None:
        return None

    joined = datetime.fromisoformat(row["created_at"])
    return {
        "name": row["name"],
        "email": row["email"],
        "member_since": joined.strftime("%B %Y"),
    }


def get_recent_transactions(user_id, limit=10):
    """Return the user's newest expenses."""
    conn = get_db()
    try:
        rows = conn.execute(
            "SELECT date, description, category, amount FROM expenses "
            "WHERE user_id = ? ORDER BY date DESC, id DESC LIMIT ?",
            (user_id, limit),
        ).fetchall()
    finally:
        conn.close()

    transactions = []
    for row in rows:
        d = datetime.fromisoformat(row["date"])
        transactions.append({
            "date": f"{d.day} {d:%b %Y}",
            "description": row["description"] or "",
            "category": row["category"],
            "amount": row["amount"],
        })
    return transactions


def get_summary_stats(user_id):
    """Return the user's total spent, transaction count and top category."""
    conn = get_db()
    try:
        totals = conn.execute(
            "SELECT COALESCE(SUM(amount), 0) AS total_spent, "
            "COUNT(*) AS transaction_count "
            "FROM expenses WHERE user_id = ?",
            (user_id,),
        ).fetchone()
        top = conn.execute(
            "SELECT category FROM expenses WHERE user_id = ? "
            "GROUP BY category ORDER BY SUM(amount) DESC, category ASC LIMIT 1",
            (user_id,),
        ).fetchone()
    finally:
        conn.close()

    return {
        "total_spent": totals["total_spent"],
        "transaction_count": totals["transaction_count"],
        "top_category": top["category"] if top else "—",
    }


def get_category_breakdown(user_id):
    """Return the user's spending per category."""
    conn = get_db()
    try:
        rows = conn.execute(
            "SELECT category AS name, SUM(amount) AS amount FROM expenses "
            "WHERE user_id = ? GROUP BY category "
            "ORDER BY amount DESC, name ASC",
            (user_id,),
        ).fetchall()
    finally:
        conn.close()

    total = sum(row["amount"] for row in rows)
    if not total:
        return []

    categories = [
        {
            "name": row["name"],
            "amount": row["amount"],
            "pct": round(row["amount"] / total * 100),
        }
        for row in rows
    ]
    categories[0]["pct"] += 100 - sum(c["pct"] for c in categories)
    return categories
