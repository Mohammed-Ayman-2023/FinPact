"""Blueprint and helpers shared by the budget controllers. Owner: Jumana Mostafa Kamel.

Routes live in one controller file per functional requirement:
    fr14_monthly_budget_controller.py  FR-14 set or update the monthly budget
    fr15_category_limits_controller.py FR-15 category spending limits
    fr16_budget_usage_controller.py    FR-16 budget usage page
"""
from datetime import date

from flask import Blueprint, abort
from flask_login import current_user

from repositories import BudgetRepository, LimitRepository


budget_repo = BudgetRepository()
limit_repo = LimitRepository()

budgets_bp = Blueprint(
    "budgets",
    __name__,
    url_prefix="/budgets"
)


def get_current_period():
    """Return the current month in YYYY-MM format."""
    return date.today().strftime("%Y-%m")


def get_owned_budget(period):
    """Return a budget only if it belongs to the current user."""

    budget = budget_repo.for_user_period(
        current_user.userId,
        period
    )

    if budget is None:
        abort(404)

    return budget


