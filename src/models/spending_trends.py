"""Spending trends: compare two months and the last six months (FR-19). Owner: Haneen Abd El-Karim Mohamed."""
from datetime import date
from decimal import Decimal

from sqlalchemy import func

from extensions import db
from models.category import ExpenseCategory
from models.personal_expense import PersonalExpense

ZERO = Decimal("0.00")


def month_bounds(period):
    """'2026-11' -> (date(2026, 11, 1), date(2026, 11, 30))."""
    year, month = (int(x) for x in period.split("-"))
    first = date(year, month, 1)
    nxt = date(year + (month == 12), month % 12 + 1, 1)
    return first, date.fromordinal(nxt.toordinal() - 1)


def shift_month(period, months):
    year, month = (int(x) for x in period.split("-"))
    index = year * 12 + (month - 1) + months
    return f"{index // 12:04d}-{index % 12 + 1:02d}"


def totals_by_category(user_id, period):
    first, last = month_bounds(period)
    rows = db.session.execute(
        db.select(ExpenseCategory.name, func.sum(PersonalExpense.amount))
        .join(ExpenseCategory, ExpenseCategory.categoryId == PersonalExpense.categoryId)
        .where(PersonalExpense.userId == user_id, PersonalExpense.date >= first, PersonalExpense.date <= last)
        .group_by(ExpenseCategory.name)
    ).all()
    return {name: Decimal(str(total)).quantize(Decimal("0.01")) for name, total in rows}


def change_percent(a, b):
    """(B - A) / A * 100 rounded to 1 decimal; 'New' when A is 0 and B > 0."""
    if a == 0:
        return "New" if b > 0 else None
    return ((b - a) / a * 100).quantize(Decimal("0.1"))


def compare_months(user_id, period_a, period_b):
    """One row per category with spending in A or B, plus a total row."""
    if period_a == period_b:
        raise ValueError("Choose two different months.")
    a, b = totals_by_category(user_id, period_a), totals_by_category(user_id, period_b)
    rows = []
    for name in sorted(set(a) | set(b)):
        va, vb = a.get(name, ZERO), b.get(name, ZERO)
        rows.append({"category": name, "a": va, "b": vb, "difference": vb - va, "change": change_percent(va, vb)})
    ta, tb = sum(a.values(), ZERO), sum(b.values(), ZERO)
    total = {"category": "Total", "a": ta, "b": tb, "difference": tb - ta, "change": change_percent(ta, tb)}
    return rows, total


def last_six_months(user_id, end_period):
    """[(period, total)] for the six months ending at end_period, oldest first; empty months are 0."""
    result = []
    for k in range(5, -1, -1):
        period = shift_month(end_period, -k)
        result.append((period, sum(totals_by_category(user_id, period).values(), ZERO)))
    return result
