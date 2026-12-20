"""Shared-expense activity log (FR-25, bonus). Owner: Haneen Abd El-Karim Mohamed."""
from extensions import db
from models.shared_activity_model import SharedActivity
from repositories.base import SqlAlchemyRepository


class ActivityRepository(SqlAlchemyRepository):
    model = SharedActivity

    def for_bill(self, expense_id, limit=50):
        """Latest entries of one shared expense, newest first."""
        return self.scalars(db.select(SharedActivity)
                            .where(SharedActivity.sharedExpenseId == expense_id)
                            .order_by(SharedActivity.createdAt.desc(), SharedActivity.activityId.desc())
                            .limit(limit))
