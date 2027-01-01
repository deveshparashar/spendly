import sqlite3
from datetime import datetime

from flask import (
    Flask,
    flash,
    redirect,
    render_template,
    request,
    session,
    url_for,
)
from werkzeug.security import check_password_hash

from database.db import (
    create_user,
    get_db,
    get_user_by_email,
    get_user_by_id,
    init_db,
    seed_db,
)

app = Flask(__name__)
# Development key only; replace with a secret value before deploying.
app.secret_key = "spendly-dev-secret-key"

with app.app_context():
    init_db()
    seed_db()


# ------------------------------------------------------------------ #
# Routes                                                              #
# ------------------------------------------------------------------ #

@app.route("/")
def landing():
    return render_template("landing.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    if session.get("user_id"):
        return redirect(url_for("landing"))

    if request.method == "GET":
        return render_template("register.html")

    name = request.form.get("name", "").strip()
    email = request.form.get("email", "").strip().lower()
    password = request.form.get("password", "")
    confirm_password = request.form.get("confirm_password", "")

    if not all((name, email, password, confirm_password)):
        error = "All fields are required"
    elif len(password) < 8:
        error = "Password must be at least 8 characters"
    elif password != confirm_password:
        error = "Passwords do not match"
    else:
        try:
            create_user(name, email, password)
        except sqlite3.IntegrityError:
            error = "Email already registered"
        else:
            flash("Account created. Please sign in.", "success")
            return redirect(url_for("login"))

    flash(error, "error")
    return render_template("register.html", name=name, email=email), 400


@app.route("/login", methods=["GET", "POST"])
def login():
    if session.get("user_id"):
        return redirect(url_for("landing"))

    if request.method == "GET":
        return render_template("login.html")

    email = request.form.get("email", "").strip().lower()
    password = request.form.get("password", "")

    if not email or not password:
        error, status = "All fields are required", 400
    else:
        user = get_user_by_email(email)
        if user and check_password_hash(user["password_hash"], password):
            session.clear()
            session["user_id"] = user["id"]
            session["user_name"] = user["name"]
            return redirect(url_for("profile"))
        error, status = "Invalid email or password", 401

    flash(error, "error")
    return render_template("login.html", email=email), status


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


@app.route("/profile")
def profile():
    if not session.get("user_id"):
        return redirect(url_for("login"))

    account = get_user_by_id(session["user_id"])
    if account is None:
        # The session outlived its account, e.g. the database was recreated.
        session.clear()
        return redirect(url_for("login"))

    joined = datetime.fromisoformat(account["created_at"])
    user = {
        "name": account["name"],
        "email": account["email"],
        "initials": "".join(w[0] for w in account["name"].split()[:2]).upper(),
        "member_since": joined.strftime("%B %Y"),
    }

    # Spending figures are still static sample data until Step 5.
    stats = {
        "total_spent": 6550.0,
        "transaction_count": 8,
        "top_category": "Shopping",
    }
    transactions = [
        {"date": "27 Dec 2026", "description": "Groceries",
         "category": "Food", "amount": 780.0},
        {"date": "23 Dec 2026", "description": "Gift wrapping",
         "category": "Other", "amount": 300.0},
        {"date": "19 Dec 2026", "description": "New shoes",
         "category": "Shopping", "amount": 2200.0},
        {"date": "15 Dec 2026", "description": "Movie tickets",
         "category": "Entertainment", "amount": 450.0},
        {"date": "11 Dec 2026", "description": "Pharmacy",
         "category": "Health", "amount": 600.0},
        {"date": "7 Dec 2026", "description": "Electricity bill",
         "category": "Bills", "amount": 1850.0},
        {"date": "4 Dec 2026", "description": "Auto fare",
         "category": "Transport", "amount": 120.0},
        {"date": "2 Dec 2026", "description": "Lunch at cafe",
         "category": "Food", "amount": 250.0},
    ]
    categories = [
        {"name": "Shopping", "total": 2200.0, "percent": 34},
        {"name": "Bills", "total": 1850.0, "percent": 28},
        {"name": "Food", "total": 1030.0, "percent": 16},
        {"name": "Health", "total": 600.0, "percent": 9},
        {"name": "Entertainment", "total": 450.0, "percent": 7},
        {"name": "Other", "total": 300.0, "percent": 5},
        {"name": "Transport", "total": 120.0, "percent": 2},
    ]

    return render_template(
        "profile.html",
        user=user,
        stats=stats,
        transactions=transactions,
        categories=categories,
    )


@app.route("/terms")
def terms():
    return render_template("terms.html")


@app.route("/privacy")
def privacy():
    return render_template("privacy.html")


# ------------------------------------------------------------------ #
# Placeholder routes — students will implement these                  #
# ------------------------------------------------------------------ #

@app.route("/expenses/add")
def add_expense():
    return "Add expense — coming in Step 7"


@app.route("/expenses/<int:id>/edit")
def edit_expense(id):
    return "Edit expense — coming in Step 8"


@app.route("/expenses/<int:id>/delete")
def delete_expense(id):
    return "Delete expense — coming in Step 9"


if __name__ == "__main__":
    app.run(debug=True, port=5001)
