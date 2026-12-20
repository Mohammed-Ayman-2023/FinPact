"""FR-19 spending trends. Owner: Haneen Abd El-Karim Mohamed."""
from datetime import date
from decimal import Decimal

import pytest

from models import spending_trends_model as spending_trends


def test_change_percent_rules():
    assert spending_trends.change_percent(Decimal("200"), Decimal("250")) == Decimal("25.0")
    assert spending_trends.change_percent(Decimal("0"), Decimal("80")) == "New"
    assert spending_trends.change_percent(Decimal("0"), Decimal("0")) is None


def test_compare_months(app, logged_in, expense_factory):
    expense_factory(logged_in, "200.00", date(2026, 10, 5), 1)
    expense_factory(logged_in, "250.00", date(2026, 11, 5), 1)
    expense_factory(logged_in, "80.00", date(2026, 11, 6), 2)
    rows, total = spending_trends.compare_months(logged_in.userId, "2026-10", "2026-11")
    by = {r["category"]: r for r in rows}
    assert by["Food"]["change"] == Decimal("25.0") and by["Transportation"]["change"] == "New"
    assert total["a"] == Decimal("200.00") and total["b"] == Decimal("330.00")


def test_same_month_rejected(app, logged_in):
    with pytest.raises(ValueError):
        spending_trends.compare_months(logged_in.userId, "2026-11", "2026-11")


def test_last_six_months_in_order_with_zeros(app, logged_in, expense_factory):
    expense_factory(logged_in, "10.00", date(2026, 9, 2), 1)
    six = spending_trends.last_six_months(logged_in.userId, "2026-12")
    assert [p for p, _ in six] == ["2026-07", "2026-08", "2026-09", "2026-10", "2026-11", "2026-12"]
    assert six[2][1] == Decimal("10.00") and six[0][1] == 0


def test_trends_page(client, logged_in):
    assert 'id="sixMonths"' in client.get("/trends/").get_data(as_text=True)
    assert "two different months" in client.get("/trends/?a=2026-11&b=2026-11").get_data(as_text=True)
    client.post("/auth/logout")
    assert client.get("/trends/").status_code == 302
