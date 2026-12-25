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


def _date_filter(date_from, date_to):
    if date_from is None or date_to is None:
        return "", []
    return " AND date BETWEEN ? AND ?", [date_from, date_to]


def get_summary_stats(user_id, date_from=None, date_to=None):
    connection = get_db()
    try:
        date_clause, date_params = _date_filter(date_from, date_to)
        row = connection.execute(
            f"""
            SELECT COALESCE(SUM(amount), 0) AS total_spent,
                   COUNT(*) AS transaction_count
            FROM expenses
            WHERE user_id = ?
            {date_clause}
            """,
            (user_id, *date_params),
        ).fetchone()
        category = connection.execute(
            f"""
            SELECT category
            FROM expenses
            WHERE user_id = ?
            {date_clause}
            GROUP BY category
            ORDER BY SUM(amount) DESC, category ASC
            LIMIT 1
            """,
            (user_id, *date_params),
        ).fetchone()
        return {
            "total_spent": round(float(row["total_spent"]), 2),
            "transaction_count": int(row["transaction_count"]),
            "top_category": category["category"] if category else "—",
        }
    finally:
        connection.close()


def get_recent_transactions(user_id, limit=10, date_from=None, date_to=None):
    connection = get_db()
    try:
        date_clause, date_params = _date_filter(date_from, date_to)
        rows = connection.execute(
            f"""
            SELECT date, description, category, amount
            FROM expenses
            WHERE user_id = ?
            {date_clause}
            ORDER BY date DESC, id DESC
            LIMIT ?
            """,
            (user_id, *date_params, limit),
        ).fetchall()
        return [dict(row) for row in rows]
    finally:
        connection.close()


def get_category_breakdown(user_id, date_from=None, date_to=None):
    connection = get_db()
    try:
        date_clause, date_params = _date_filter(date_from, date_to)
        rows = connection.execute(
            f"""
            SELECT category AS name, SUM(amount) AS amount
            FROM expenses
            WHERE user_id = ?
            {date_clause}
            GROUP BY category
            ORDER BY amount DESC, name ASC
            """,
            (user_id, *date_params),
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
