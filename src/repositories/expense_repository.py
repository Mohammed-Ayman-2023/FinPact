"""Personal expenses, history, search, analytics and trends queries (FR-03 to FR-08, FR-18, FR-19, FR-22).

Owners: Jumana Mostafa Kamel (CRUD), Mohammed Ayman (history, search, analytics), Haneen (trends).
"""
import calendar
from datetime import date
from decimal import Decimal

from sqlalchemy import func

from extensions import db
from models.category_model import ExpenseCategory
from models.personal_expense_model import PersonalExpense
from repositories.base import SqlAlchemyRepository


class ExpenseRepository(SqlAlchemyRepository):
    model = PersonalExpense

    # ---------------------------------------------------------------- FR-06 / FR-08
    @staticmethod
    def _conditions(user_id, keyword=None, category_ids=None, date_from=None, date_to=None,
                    min_amount=None, max_amount=None):
        """All filters joined with AND; values are bound parameters (no SQL injection)."""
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

    def history_statement(self, user_id, **filters):
        """Only this user's expenses, newest first, optionally filtered."""
        return (db.select(PersonalExpense)
                .where(*self._conditions(user_id, **filters))
                .order_by(PersonalExpense.date.desc(), PersonalExpense.expenseId.desc()))

    def history_page(self, user_id, page, per_page, **filters):
        return self.paginate(self.history_statement(user_id, **filters), page, per_page)

    def list_for_user(self, user_id, **filters):
        return self.scalars(self.history_statement(user_id, **filters))

    def recent(self, user_id, limit=5):
        return self.scalars(self.history_statement(user_id).limit(limit))

    def count_and_total(self, user_id, **filters):
        count, total = self.session.execute(
            db.select(func.count(PersonalExpense.expenseId), func.coalesce(func.sum(PersonalExpense.amount), 0))
            .where(*self._conditions(user_id, **filters))
        ).one()
        return count, total

    def month_total(self, user_id, today=None):
        today = today or date.today()
        first = today.replace(day=1)
        last = today.replace(day=calendar.monthrange(today.year, today.month)[1])
        return self.count_and_total(user_id, date_from=first, date_to=last)[1]

    # ---------------------------------------------------------------- FR-18 / FR-19
    def totals_by_category(self, user_id, date_from, date_to):
        """[(category name, total, count)] highest total first; empty categories never appear."""
        rows = self.session.execute(
            db.select(ExpenseCategory.name, func.sum(PersonalExpense.amount), func.count(PersonalExpense.expenseId))
            .join(ExpenseCategory, ExpenseCategory.categoryId == PersonalExpense.categoryId)
            .where(PersonalExpense.userId == user_id, PersonalExpense.date >= date_from,
                   PersonalExpense.date <= date_to)
            .group_by(ExpenseCategory.name)
            .order_by(func.sum(PersonalExpense.amount).desc())
        ).all()
        return [(name, Decimal(str(total)).quantize(Decimal("0.01")), count) for name, total, count in rows]
