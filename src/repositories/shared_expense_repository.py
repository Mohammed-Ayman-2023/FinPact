"""Shared expenses, participants' users and settlements (FR-09 to FR-13, FR-20). Owner: Haneen Abd El-Karim Mohamed."""
from models.settlement_model import Settlement
from models.shared_expense_model import SharedExpense
from models.user_model import User
from repositories.base import SqlAlchemyRepository


class SharedExpenseRepository(SqlAlchemyRepository):
    model = SharedExpense

    def for_user(self, user_id):
        """All bills the user takes part in, newest first (eager-loaded, NFR-01)."""
        return SharedExpense.for_user(user_id)

    def get_user(self, user_id):
        return self.session.get(User, user_id)


class SettlementRepository(SqlAlchemyRepository):
    model = Settlement
