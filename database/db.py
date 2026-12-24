import sqlite3
from datetime import date, timedelta
from pathlib import Path

from werkzeug.security import generate_password_hash


DATABASE_PATH = Path(__file__).resolve().parent.parent / "spendly.db"


def get_db():
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def get_user_by_email(email):
    connection = get_db()
    try:
        return connection.execute(
            "SELECT * FROM users WHERE email = ?",
            (email,),
        ).fetchone()
    finally:
        connection.close()


def init_db():
    connection = get_db()
    try:
        connection.executescript(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                created_at TEXT NOT NULL DEFAULT (datetime('now'))
            );

            CREATE TABLE IF NOT EXISTS expenses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                amount REAL NOT NULL,
                category TEXT NOT NULL,
                date TEXT NOT NULL,
                description TEXT,
                created_at TEXT NOT NULL DEFAULT (datetime('now')),
                FOREIGN KEY (user_id) REFERENCES users (id)
            );
            """
        )
        connection.commit()
    finally:
        connection.close()


def seed_db():
    connection = get_db()
    try:
        if connection.execute("SELECT 1 FROM users LIMIT 1").fetchone():
            return

        cursor = connection.execute(
            "INSERT INTO users (name, email, password_hash) VALUES (?, ?, ?)",
            ("Demo User", "demo@spendly.com", generate_password_hash("demo123")),
        )
        user_id = cursor.lastrowid
        expenses = [
            (1800.0, "Food", 0, "Monthly groceries"),
            (650.0, "Transport", 1, "Metro and bus"),
            (4200.0, "Bills", 2, "Utilities"),
            (950.0, "Health", 4, "Pharmacy"),
            (1200.0, "Entertainment", 6, "Movie night"),
            (2400.0, "Shopping", 8, "Household items"),
            (500.0, "Other", 10, "Miscellaneous"),
            (1650.0, "Food", 13, "Dinner"),
        ]
        today = date.today()
        connection.executemany(
            """
            INSERT INTO expenses (user_id, amount, category, date, description)
            VALUES (?, ?, ?, ?, ?)
            """,
            [
                (user_id, amount, category, (today - timedelta(days=days_ago)).isoformat(), description)
                for amount, category, days_ago, description in expenses
            ],
        )
        connection.commit()
    finally:
        connection.close()
