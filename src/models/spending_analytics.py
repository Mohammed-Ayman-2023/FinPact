"""Spending analytics by category (FR-18). Owner: Mohammed Ayman.

Read-only: it never changes data. Only personal expenses are counted.
"""
from decimal import Decimal

from repositories.expense_repository import ExpenseRepository


def by_category(user_id, date_from, date_to):
    """Total, share of the period total and number of expenses per category, highest first.

    Categories with no spending are left out (they never appear in the GROUP BY).
    Returns (period_total, rows) where each row is a dict.
    """
    result = ExpenseRepository().totals_by_category(user_id, date_from, date_to)
    period_total = sum((total for _name, total, _count in result), Decimal("0.00"))
    rows = []
    for name, total, count in result:
        percent = (total / period_total * 100).quantize(Decimal("0.1")) if period_total else Decimal("0.0")
        rows.append({"category": name, "total": total, "percent": percent, "count": count})
    return period_total.quantize(Decimal("0.01")), rows
