import sqlite3
import os
from calendar import monthrange
from datetime import date, datetime

from flask import Flask, flash, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash

from database.db import get_db, get_user_by_email, init_db, seed_db
from database.queries import (
    get_category_breakdown,
    get_recent_transactions,
    get_summary_stats,
    get_user_by_id,
)

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SPENDLY_SECRET_KEY", "dev-secret-change-me")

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

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")

        if password != confirm_password:
            return render_template("register.html", error="Password is not same.")
        if len(password) < 8:
            return render_template("register.html", error="Password must be at least 8 characters.")

        connection = get_db()
        try:
            connection.execute(
                "INSERT INTO users (name, email, password_hash) VALUES (?, ?, ?)",
                (name, email, generate_password_hash(password)),
            )
            connection.commit()
        except sqlite3.IntegrityError:
            connection.rollback()
            return render_template("register.html", error="An account with this email already exists.")
        finally:
            connection.close()

        return redirect(url_for("login"))

    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if session.get("user_id"):
        return redirect(url_for("landing"))

    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        user = get_user_by_email(email)

        if user is None or not check_password_hash(user["password_hash"], password):
            flash("Invalid email or password.", "error")
            return render_template("login.html")

        session["user_id"] = int(user["id"])
        session["user_name"] = user["name"]
        flash(f"Welcome back, {user['name']}!", "success")
        return redirect(url_for("profile"))

    return render_template("login.html")


@app.route("/terms")
def terms():
    return render_template("terms.html")


@app.route("/privacy")
def privacy():
    return render_template("privacy.html")


# ------------------------------------------------------------------ #
# Placeholder routes — students will implement these                  #
# ------------------------------------------------------------------ #

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


@app.route("/profile")
def profile():
    if not session.get("user_id"):
        return redirect(url_for("login"))

    user_id = session["user_id"]
    date_from = request.args.get("date_from")
    date_to = request.args.get("date_to")
    try:
        if date_from:
            datetime.strptime(date_from, "%Y-%m-%d")
        if date_to:
            datetime.strptime(date_to, "%Y-%m-%d")
    except ValueError:
        date_from = date_to = None
    if date_from and date_to and date_from > date_to:
        date_from = date_to = None
        flash("Start date must be before end date.", "error")

    today = date.today()

    def subtract_months(value, months):
        month_index = value.month - 1 - months
        year = value.year + month_index // 12
        month = month_index % 12 + 1
        return value.replace(year=year, month=month, day=min(value.day, monthrange(year, month)[1]))

    presets = {
        "this-month": (today.replace(day=1), today),
        "last-3-months": (subtract_months(today, 3), today),
        "last-6-months": (subtract_months(today, 6), today),
        "all-time": (None, None),
    }
    active_preset = "all-time"
    for preset_name, (preset_from, preset_to) in presets.items():
        if date_from == (preset_from.isoformat() if preset_from else None) and date_to == (preset_to.isoformat() if preset_to else None):
            active_preset = preset_name
            break
    profile_user = get_user_by_id(user_id)
    if profile_user is None:
        session.clear()
        return redirect(url_for("login"))
    profile_user["initials"] = "".join(part[0] for part in profile_user["name"].split()[:2]).upper()
    summary = get_summary_stats(user_id, date_from, date_to)
    summary_stats = [
        {"label": "Total spent", "value": f"₹{summary['total_spent']:.2f}"},
        {"label": "Transactions", "value": summary["transaction_count"]},
        {"label": "Top category", "value": summary["top_category"]},
    ]
    transactions = get_recent_transactions(user_id, date_from=date_from, date_to=date_to)
    categories = [
        {
            "name": category["name"],
            "total": f"₹{category['amount']:.2f}",
            "percentage": category["pct"],
            "class": f"category-{category['name'].lower()}",
        }
        for category in get_category_breakdown(user_id, date_from, date_to)
    ]
    return render_template(
        "profile.html",
        profile_user=profile_user,
        summary_stats=summary_stats,
        transactions=transactions,
        categories=categories,
        date_from=date_from or "",
        date_to=date_to or "",
        active_preset=active_preset,
        presets=presets,
    )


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
