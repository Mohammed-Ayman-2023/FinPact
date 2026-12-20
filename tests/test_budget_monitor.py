
from datetime import date
from decimal import Decimal

import pytest

from extensions import db
from models.budget import Budget
from models.category_budget_limit import CategoryBudgetLimit
from models.budget_monitor import BudgetMonitor


def make_budget(user, total="100.00", period="2026-11"):
    budget = Budget(
        userId=user.userId,
        totalAmount=Decimal(total),
        period=period
    )
    db.session.add(budget)
    db.session.commit()
    return budget


def make_limit(budget, category_id, amount):
    limit = CategoryBudgetLimit(
        budgetId=budget.budgetId,
        categoryId=category_id,
        limitAmount=Decimal(amount)
    )
    db.session.add(limit)
    db.session.commit()
    return limit


def test_usage_without_budget(user_factory):
    user = user_factory()

    result = BudgetMonitor.usage(user.userId, "2026-11")

    assert result["budget"] is None
    assert result["spent"] == Decimal("0.00")
    assert result["remaining"] is None
    assert result["percent"] == Decimal("0.0")
    assert result["state"] == "Normal"
    assert result["limits"] == []


def test_usage_calculates_monthly_spending(
    user_factory, expense_factory
):
    user = user_factory()
    budget = make_budget(user, "100.00")

    expense_factory(
        user, "40.00", date(2026, 11, 5), 1
    )
    expense_factory(
        user, "20.00", date(2026, 11, 10), 2
    )

    # Expense from another month must not be counted.
    expense_factory(
        user, "100.00", date(2026, 10, 20), 1
    )

    result = BudgetMonitor.usage(user.userId, "2026-11")

    assert result["budget"].budgetId == budget.budgetId
    assert result["spent"] == Decimal("60.00")
    assert result["remaining"] == Decimal("40.00")
    assert result["percent"] == Decimal("60.0")
    assert result["state"] == "Normal"


def test_usage_calculates_category_limits(
    user_factory, expense_factory
):
    user = user_factory()
    budget = make_budget(user)

    make_limit(budget, 1, "50.00")
    make_limit(budget, 2, "25.00")

    expense_factory(
        user, "40.00", date(2026, 11, 5), 1
    )
    expense_factory(
        user, "20.00", date(2026, 11, 10), 2
    )

    result = BudgetMonitor.usage(user.userId, "2026-11")

    limits = {
        item["limit"].categoryId: item
        for item in result["limits"]
    }

    assert limits[1]["spent"] == Decimal("40.00")
    assert limits[1]["remaining"] == Decimal("10.00")
    assert limits[1]["percent"] == Decimal("80.0")
    assert limits[1]["state"] == "Warning"

    assert limits[2]["spent"] == Decimal("20.00")
    assert limits[2]["remaining"] == Decimal("5.00")
    assert limits[2]["percent"] == Decimal("80.0")
    assert limits[2]["state"] == "Warning"


def test_usage_marks_budget_as_warning(
    user_factory, expense_factory
):
    user = user_factory()
    make_budget(user, "100.00")

    expense_factory(
        user, "80.00", date(2026, 11, 15), 1
    )

    result = BudgetMonitor.usage(user.userId, "2026-11")

    assert result["percent"] == Decimal("80.0")
    assert result["state"] == "Warning"


def test_usage_marks_budget_as_exceeded(
    user_factory, expense_factory
):
    user = user_factory()
    make_budget(user, "100.00")

    expense_factory(
        user, "120.00", date(2026, 11, 15), 1
    )

    result = BudgetMonitor.usage(user.userId, "2026-11")

    assert result["spent"] == Decimal("120.00")
    assert result["remaining"] == Decimal("-20.00")
    assert result["percent"] == Decimal("120.0")
    assert result["state"] == "Exceeded"


@pytest.mark.parametrize(
    "period",
    [
        "2026-13",
        "2026-00",
        "2026/11",
        "2026-1",
        "invalid",
        "",
        None
    ]
)
def test_usage_rejects_invalid_period(user_factory, period):
    user = user_factory()

    with pytest.raises(ValueError, match="YYYY-MM"):
        BudgetMonitor.usage(user.userId, period)
