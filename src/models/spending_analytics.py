"""Spending analytics by category (FR-18). Owner: Mohammed Ayman.

Read-only: it never changes data. Only personal expenses are counted.
"""
from decimal import Decimal

from sqlalchemy import func

from extensions import db
from models.category import ExpenseCategory
from models.personal_expense import PersonalExpense


def by_category(user_id, date_from, date_to):
    """Total, share of the period total and number of expenses per category, highest first.

    Categories with no spending are left out (they never appear in the GROUP BY).
    Returns (period_total, rows) where each row is a dict.
    """
    result = db.session.execute(
        db.select(ExpenseCategory.name,
                  func.sum(PersonalExpense.amount).label("total"),
                  func.count(PersonalExpense.expenseId).label("count"))
        .join(ExpenseCategory, ExpenseCategory.categoryId == PersonalExpense.categoryId)
        .where(PersonalExpense.userId == user_id,
               PersonalExpense.date >= date_from,
               PersonalExpense.date <= date_to)
        .group_by(ExpenseCategory.name)
        .order_by(func.sum(PersonalExpense.amount).desc())
    ).all()
    period_total = sum((Decimal(str(r.total)) for r in result), Decimal("0.00"))
    rows = []
    for r in result:
        total = Decimal(str(r.total)).quantize(Decimal("0.01"))
        percent = (total / period_total * 100).quantize(Decimal("0.1")) if period_total else Decimal("0.0")
        rows.append({"category": r.name, "total": total, "percent": percent, "count": r.count})
    return period_total.quantize(Decimal("0.01")), rows
