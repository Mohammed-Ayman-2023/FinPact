"""History and search queries over personal expenses (FR-06, FR-08). Owner: Mohammed Ayman."""
from sqlalchemy import func

from extensions import db
from models.personal_expense import PersonalExpense


def history_for(user_id):
    """FR-06: only this user's expenses, newest first."""
    return (
        db.select(PersonalExpense)
        .where(PersonalExpense.userId == user_id)
        .order_by(PersonalExpense.date.desc(), PersonalExpense.expenseId.desc())
    )


def _conditions(user_id, keyword=None, category_ids=None, date_from=None, date_to=None,
                min_amount=None, max_amount=None):
    """Build one AND-ed list of conditions. Values are bound parameters, never pasted into SQL."""
    conds = [PersonalExpense.userId == user_id]
    if keyword:
        conds.append(func.lower(PersonalExpense.description).contains(keyword.strip().lower(), autoescape=True))
    if category_ids:
        conds.append(PersonalExpense.categoryId.in_(category_ids))
    if date_from:
        conds.append(PersonalExpense.date >= date_from)
    if date_to:
        conds.append(PersonalExpense.date <= date_to)
    if min_amount is not None:
        conds.append(PersonalExpense.amount >= min_amount)
    if max_amount is not None:
        conds.append(PersonalExpense.amount <= max_amount)
    return conds


def search(user_id, **filters):
    """FR-08: filtered history (same order as FR-06)."""
    return (
        db.select(PersonalExpense)
        .where(*_conditions(user_id, **filters))
        .order_by(PersonalExpense.date.desc(), PersonalExpense.expenseId.desc())
    )


def count_and_total(user_id, **filters):
    """Number of matching expenses and their total amount."""
    count, total = db.session.execute(
        db.select(func.count(PersonalExpense.expenseId), func.coalesce(func.sum(PersonalExpense.amount), 0))
        .where(*_conditions(user_id, **filters))
    ).one()
    return count, total


def month_total(user_id, first_day, last_day):
    """Total spent in a date range (used on the Dashboard)."""
    return count_and_total(user_id, date_from=first_day, date_to=last_day)[1]
