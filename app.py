import sqlite3
import os

from flask import Flask, flash, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash

from database.db import get_db, get_user_by_email, init_db, seed_db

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

    profile_user = {
        "name": "Demo User",
        "email": "demo@spendly.com",
        "initials": "DU",
        "member_since": "March 2026",
    }
    summary_stats = [
        {"label": "Total spent", "value": "₹18,240"},
        {"label": "Transactions", "value": "34"},
        {"label": "Top category", "value": "Food"},
    ]
    transactions = [
        {"date": "Mar 21, 2026", "description": "Monthly groceries", "category": "Food", "amount": "₹1,800"},
        {"date": "Mar 20, 2026", "description": "Metro and bus", "category": "Transport", "amount": "₹650"},
        {"date": "Mar 19, 2026", "description": "Utilities", "category": "Bills", "amount": "₹4,200"},
    ]
    categories = [
        {"name": "Food", "total": "₹6,450", "percentage": 72, "class": "category-food"},
        {"name": "Bills", "total": "₹4,200", "percentage": 48, "class": "category-bills"},
        {"name": "Transport", "total": "₹2,850", "percentage": 32, "class": "category-transport"},
        {"name": "Shopping", "total": "₹2,400", "percentage": 27, "class": "category-shopping"},
    ]
    return render_template(
        "profile.html",
        profile_user=profile_user,
        summary_stats=summary_stats,
        transactions=transactions,
        categories=categories,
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
