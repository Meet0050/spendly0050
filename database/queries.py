from datetime import datetime

from database.db import get_db


def get_user_by_id(user_id):
    connection = get_db()
    try:
        row = connection.execute(
            "SELECT name, email, created_at FROM users WHERE id = ?",
            (user_id,),
        ).fetchone()
        if row is None:
            return None
        created_at = datetime.fromisoformat(row["created_at"])
        return {
            "name": row["name"],
            "email": row["email"],
            "member_since": created_at.strftime("%B %Y"),
        }
    finally:
        connection.close()


def get_summary_stats(user_id):
    connection = get_db()
    try:
        row = connection.execute(
            """
            SELECT COALESCE(SUM(amount), 0) AS total_spent,
                   COUNT(*) AS transaction_count
            FROM expenses
            WHERE user_id = ?
            """,
            (user_id,),
        ).fetchone()
        category = connection.execute(
            """
            SELECT category
            FROM expenses
            WHERE user_id = ?
            GROUP BY category
            ORDER BY SUM(amount) DESC, category ASC
            LIMIT 1
            """,
            (user_id,),
        ).fetchone()
        return {
            "total_spent": round(float(row["total_spent"]), 2),
            "transaction_count": int(row["transaction_count"]),
            "top_category": category["category"] if category else "—",
        }
    finally:
        connection.close()


def get_recent_transactions(user_id, limit=10):
    connection = get_db()
    try:
        rows = connection.execute(
            """
            SELECT date, description, category, amount
            FROM expenses
            WHERE user_id = ?
            ORDER BY date DESC, id DESC
            LIMIT ?
            """,
            (user_id, limit),
        ).fetchall()
        return [dict(row) for row in rows]
    finally:
        connection.close()


def get_category_breakdown(user_id):
    connection = get_db()
    try:
        rows = connection.execute(
            """
            SELECT category AS name, SUM(amount) AS amount
            FROM expenses
            WHERE user_id = ?
            GROUP BY category
            ORDER BY amount DESC, name ASC
            """,
            (user_id,),
        ).fetchall()
    finally:
        connection.close()

    if not rows:
        return []

    total = sum(float(row["amount"]) for row in rows)
    percentages = [round(float(row["amount"]) / total * 100) for row in rows]
    percentages[0] += 100 - sum(percentages)
    return [
        {"name": row["name"], "amount": round(float(row["amount"]), 2), "pct": pct}
        for row, pct in zip(rows, percentages)
    ]
