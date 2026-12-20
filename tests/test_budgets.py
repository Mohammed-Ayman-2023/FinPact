
from datetime import date
from decimal import Decimal

import pytest

from extensions import db
from models.budget import Budget
from models.category_budget_limit import CategoryBudgetLimit


def make_budget(user, total="1000.00", period=None):
    budget = Budget(
        userId=user.userId,
        totalAmount=Decimal(total),
        period=period or date.today().strftime("%Y-%m")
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


def test_create_monthly_budget(user_factory):
    user = user_factory()

    budget = make_budget(user, "1500.00")

    saved = db.session.get(Budget, budget.budgetId)

    assert saved is not None
    assert saved.userId == user.userId
    assert saved.totalAmount == Decimal("1500.00")
    assert saved.period == date.today().strftime("%Y-%m")


def test_budget_for_user_and_period(user_factory):
    user = user_factory()
    period = "2026-11"

    budget = make_budget(user, "1000.00", period)

    result = Budget.for_user_period(user.userId, period)

    assert result is not None
    assert result.budgetId == budget.budgetId


def test_budget_not_returned_for_another_user(user_factory):
    first_user = user_factory()
    second_user = user_factory()

    make_budget(first_user, "1000.00", "2026-11")

    result = Budget.for_user_period(
        second_user.userId,
        "2026-11"
    )

    assert result is None


def test_create_category_budget_limit(user_factory):
    user = user_factory()
    budget = make_budget(user)

    limit = make_limit(budget, 1, "300.00")

    saved = db.session.get(
        CategoryBudgetLimit,
        limit.limitId
    )

    assert saved is not None
    assert saved.budgetId == budget.budgetId
    assert saved.categoryId == 1
    assert saved.limitAmount == Decimal("300.00")


def test_budget_limits_total(user_factory):
    user = user_factory()
    budget = make_budget(user, "1000.00")

    make_limit(budget, 1, "200.00")
    make_limit(budget, 2, "300.00")

    db.session.refresh(budget)

    assert budget.limits_total() == Decimal("500.00")


def test_update_category_limit(user_factory):
    user = user_factory()
    budget = make_budget(user)

    limit = make_limit(budget, 1, "200.00")

    limit.limitAmount = Decimal("350.00")
    db.session.commit()

    saved = db.session.get(
        CategoryBudgetLimit,
        limit.limitId
    )

    assert saved.limitAmount == Decimal("350.00")


def test_delete_category_limit(user_factory):
    user = user_factory()
    budget = make_budget(user)

    limit = make_limit(budget, 1, "200.00")
    limit_id = limit.limitId

    db.session.delete(limit)
    db.session.commit()

    assert db.session.get(CategoryBudgetLimit, limit_id) is None


def test_budget_dashboard_requires_login(client):
    response = client.get("/budgets/")

    assert response.status_code in (302, 401)


def test_set_budget_page_requires_login(client):
    response = client.get("/budgets/set")

    assert response.status_code in (302, 401)


def test_budget_index_for_logged_in_user(client, logged_in):
    response = client.get("/budgets/")

    assert response.status_code == 200


def test_set_budget_page_for_logged_in_user(client, logged_in):
    response = client.get("/budgets/set")

    assert response.status_code == 200


def test_budget_index_rejects_invalid_period(client, logged_in):
    response = client.get("/budgets/?period=2026-13")

    assert response.status_code == 400


def test_user_cannot_access_another_users_budget_limits(
    client, user_factory, logged_in
):
    other_user = user_factory(
        "Another User",
        "another@example.com"
    )

    period = date.today().strftime("%Y-%m")
    other_budget = make_budget(other_user, "1000.00", period)

    response = client.get(
        f"/budgets/{period}/limits"
    )

    assert response.status_code == 404
