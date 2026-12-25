from datetime import datetime

from database.queries import (
    get_category_breakdown,
    get_recent_transactions,
    get_summary_stats,
    get_user_by_id,
)


def test_seed_user_queries():
    user = get_user_by_id(1)
    assert user["name"] == "Demo User"
    assert user["email"] == "demo@spendly.com"
    datetime.strptime(user["member_since"], "%B %Y")

    summary = get_summary_stats(1)
    assert summary["transaction_count"] == 8
    assert summary["top_category"] == "Bills"
    assert summary["total_spent"] > 0

    transactions = get_recent_transactions(1)
    assert len(transactions) == 8
    assert transactions[0]["date"] >= transactions[-1]["date"]

    categories = get_category_breakdown(1)
    assert len(categories) == 7
    assert sum(category["pct"] for category in categories) == 100


def test_missing_user_returns_none():
    assert get_user_by_id(-1) is None


def test_user_without_expenses_returns_empty_values():
    assert get_summary_stats(-1) == {
        "total_spent": 0,
        "transaction_count": 0,
        "top_category": "—",
    }
    assert get_recent_transactions(-1) == []
    assert get_category_breakdown(-1) == []
