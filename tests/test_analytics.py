"""FR-18 spending analytics. Owner: Mohammed Ayman."""
from datetime import date
from decimal import Decimal

from models import spending_analytics_model as spending_analytics


def test_by_category_sorted_with_percent(app, logged_in, expense_factory):
    expense_factory(logged_in, "300.00", date(2026, 11, 3), 1)
    expense_factory(logged_in, "100.00", date(2026, 11, 4), 2)
    expense_factory(logged_in, "100.00", date(2026, 11, 5), 1)
    total, rows = spending_analytics.by_category(logged_in.userId, date(2026, 11, 1), date(2026, 11, 30))
    assert total == Decimal("500.00")
    assert [r["category"] for r in rows] == ["Food", "Transportation"]
    assert rows[0]["percent"] == Decimal("80.0") and rows[0]["count"] == 2
    assert sum(r["percent"] for r in rows) == Decimal("100.0")


def test_zero_categories_and_other_users_excluded(app, logged_in, user_factory, expense_factory):
    other = user_factory(email="x@example.com")
    expense_factory(other, "999.00", date(2026, 11, 3), 3)
    expense_factory(logged_in, "50.00", date(2026, 11, 3), 1)
    total, rows = spending_analytics.by_category(logged_in.userId, date(2026, 11, 1), date(2026, 11, 30))
    assert total == Decimal("50.00") and [r["category"] for r in rows] == ["Food"]


def test_analytics_page_month_and_empty(client, logged_in, expense_factory):
    expense_factory(logged_in, "40.00", date(2026, 11, 3), 1)
    html = client.get("/analytics/?month=2026-11").get_data(as_text=True)
    assert 'id="analytics-table"' in html and "Food" in html
    assert "No expenses in this period" in client.get("/analytics/?month=2020-01").get_data(as_text=True)


def test_range_over_12_months_rejected(client, logged_in):
    html = client.get("/analytics/?from=2025-01-01&to=2026-06-30").get_data(as_text=True)
    assert "at most 12 months" in html


def test_analytics_requires_login(client):
    r = client.get("/analytics/")
    assert r.status_code == 302 and "/auth/login" in r.location
