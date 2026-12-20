"""Blueprint and helpers shared by the personal-expense controllers. Owner: Jumana Mostafa Kamel.

Routes live in one controller file per functional requirement:
    fr03_add_expense_controller.py     FR-03 add an expense
    fr04_edit_expense_controller.py    FR-04 edit an expense
    fr05_delete_expense_controller.py  FR-05 delete an expense
    fr07_categories_controller.py      FR-07 fixed categories
"""
from flask import Blueprint, abort, flash
from flask_login import current_user

from models.budget_warnings_model import check_thresholds
from repositories import ExpenseRepository


expenses_bp = Blueprint(
    "expenses",
    __name__,
    url_prefix="/expenses"
)


expense_repo = ExpenseRepository()


def get_owned_expense(expense_id):
    """Return an expense only if it belongs to the current user."""

    expense = expense_repo.get(expense_id)

    if expense is None:
        abort(404)

    if expense.userId != current_user.userId:
        abort(403)

    return expense


def refresh_budget_warnings(user_id, *periods):
    """Check budget thresholds for the affected months."""

    affected_periods = set(periods)

    new_notifications = []

    for period in affected_periods:
        new_notifications.extend(
            check_thresholds(user_id, period)
        )

    return new_notifications


def flash_budget_notifications(notifications):
    """Inform the user when new budget warnings are generated."""

    for notification in notifications:
        flash(notification.message, "warning")


