"""Recurring monthly expenses (FR-23, bonus). Owner: Jumana Mostafa Kamel."""
from extensions import db
from models.recurring_expense_model import RecurringExpense
from repositories.base import SqlAlchemyRepository


class RecurringRepository(SqlAlchemyRepository):
    model = RecurringExpense

    def list_for_user(self, user_id):
        return self.scalars(db.select(RecurringExpense)
                            .where(RecurringExpense.userId == user_id)
                            .order_by(RecurringExpense.isActive.desc(), RecurringExpense.recurringId.desc()))
