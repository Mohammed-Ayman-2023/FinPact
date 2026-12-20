
from datetime import date
from decimal import Decimal

from extensions import db
from models.budget import Budget
from models.budget_notification import BudgetNotification
from models.category_budget_limit import CategoryBudgetLimit
from models.budget_warnings import check_thresholds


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


def get_notifications(budget_id):
    return db.session.query(BudgetNotification).filter_by(
        budgetId=budget_id
    ).all()


def test_no_notification_below_threshold(
    user_factory, expense_factory
):
    user = user_factory()
    budget = make_budget(user)

    expense_factory(
        user, "50.00", date(2026, 11, 10), 1
    )

    notifications = check_thresholds(user.userId, "2026-11")

    assert notifications == []


def test_creates_80_percent_budget_warning(
    user_factory, expense_factory
):
    user = user_factory()
    budget = make_budget(user)

    expense_factory(
        user, "80.00", date(2026, 11, 10), 1
    )

    notifications = check_thresholds(user.userId, "2026-11")

    assert len(notifications) == 1
    assert notifications[0].thresholdReached == 80
    assert notifications[0].budgetId == budget.budgetId
    assert notifications[0].limitId is None


def test_creates_100_percent_budget_warning(
    user_factory, expense_factory
):
    user = user_factory()
    budget = make_budget(user)

    expense_factory(
        user, "100.00", date(2026, 11, 10), 1
    )

    notifications = check_thresholds(user.userId, "2026-11")

    assert len(notifications) == 1
    assert notifications[0].thresholdReached == 100
    assert notifications[0].limitId is None


def test_does_not_create_80_and_100_together(
    user_factory, expense_factory
):
    user = user_factory()
    make_budget(user)

    expense_factory(
        user, "120.00", date(2026, 11, 10), 1
    )

    notifications = check_thresholds(user.userId, "2026-11")

    assert len(notifications) == 1
    assert notifications[0].thresholdReached == 100


def test_does_not_duplicate_budget_notification(
    user_factory, expense_factory
):
    user = user_factory()
    budget = make_budget(user)

    expense_factory(
        user, "80.00", date(2026, 11, 10), 1
    )

    first = check_thresholds(user.userId, "2026-11")
    db.session.commit()

    second = check_thresholds(user.userId, "2026-11")
    db.session.commit()

    assert len(first) == 1
    assert second == []
    assert len(get_notifications(budget.budgetId)) == 1


def test_creates_category_limit_warning(
    user_factory, expense_factory
):
    user = user_factory()
    budget = make_budget(user)
    limit = make_limit(budget, 1, "50.00")

    expense_factory(
        user, "40.00", date(2026, 11, 10), 1
    )

    notifications = check_thresholds(user.userId, "2026-11")

    category_notifications = [
        n for n in notifications
        if n.limitId == limit.limitId
    ]

    assert len(category_notifications) == 1
    assert category_notifications[0].thresholdReached == 80


def test_creates_category_exceeded_warning(
    user_factory, expense_factory
):
    user = user_factory()
    budget = make_budget(user)
    limit = make_limit(budget, 1, "50.00")

    expense_factory(
        user, "60.00", date(2026, 11, 10), 1
    )

    notifications = check_thresholds(user.userId, "2026-11")

    category_notifications = [
        n for n in notifications
        if n.limitId == limit.limitId
    ]

    assert len(category_notifications) == 1
    assert category_notifications[0].thresholdReached == 100


def test_returns_empty_when_budget_does_not_exist(user_factory):
    user = user_factory()

    notifications = check_thresholds(user.userId, "2026-11")

    assert notifications == []
