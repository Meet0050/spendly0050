from datetime import date, timedelta

from app import app
from database.queries import get_category_breakdown, get_recent_transactions, get_summary_stats


def authenticated_client():
    app.config.update(TESTING=True, SECRET_KEY="test-secret")
    client = app.test_client()
    with client.session_transaction() as session:
        session["user_id"] = 1
        session["user_name"] = "Demo User"
    return client


def test_profile_without_dates_is_unfiltered():
    client = authenticated_client()
    response = client.get("/profile")
    assert response.status_code == 200
    assert "8 recent" in response.text


def test_custom_date_range_filters_all_sections():
    today = date.today()
    client = authenticated_client()
    response = client.get(
        "/profile",
        query_string={
            "date_from": (today - timedelta(days=2)).isoformat(),
            "date_to": today.isoformat(),
        },
    )
    assert response.status_code == 200
    assert "This Month" in response.text


def test_reversed_dates_flash_error_and_fall_back():
    client = authenticated_client()
    response = client.get("/profile?date_from=2026-12-31&date_to=2026-01-01")
    assert response.status_code == 200
    assert "Start date must be before end date." in response.text
    assert "8 recent" in response.text


def test_malformed_dates_fall_back_without_error():
    client = authenticated_client()
    response = client.get("/profile?date_from=not-a-date&date_to=also-invalid")
    assert response.status_code == 200
    assert "8 recent" in response.text


def test_empty_date_range_returns_empty_sections():
    client = authenticated_client()
    response = client.get("/profile?date_from=2020-01-01&date_to=2020-01-31")
    assert response.status_code == 200
    assert "₹0.00" in response.text
    assert "0 recent" in response.text


def test_query_helpers_filter_and_empty_state():
    today = date.today()
    start = (today - timedelta(days=2)).isoformat()
    end = today.isoformat()
    summary = get_summary_stats(1, start, end)
    transactions = get_recent_transactions(1, date_from=start, date_to=end)
    categories = get_category_breakdown(1, start, end)
    assert summary["transaction_count"] == len(transactions)
    assert sum(category["pct"] for category in categories) in (0, 100)
    assert get_summary_stats(1, "2020-01-01", "2020-01-31")["transaction_count"] == 0
