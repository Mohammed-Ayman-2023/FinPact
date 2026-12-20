"""Budget warnings (FR-17). Owner: Jumana Mostafa Kamel."""
from extensions import db
from models.budget_model import Budget
from models.budget_notification_model import BudgetNotification
from repositories.base import SqlAlchemyRepository


class NotificationRepository(SqlAlchemyRepository):
    model = BudgetNotification

    def _for_user(self, user_id):
        return (db.select(BudgetNotification)
                .join(Budget, BudgetNotification.budgetId == Budget.budgetId)
                .where(Budget.userId == user_id))

    def list_for_user(self, user_id):
        """All of the user's notifications, newest first."""
        return self.scalars(self._for_user(user_id).order_by(BudgetNotification.createdAt.desc(),
                                                              BudgetNotification.notificationId.desc()))

    def unread_for_user(self, user_id):
        return self.scalars(self._for_user(user_id).where(BudgetNotification.isRead.is_(False)))

    def owner_id(self, notification):
        budget = self.session.get(Budget, notification.budgetId)
        return budget.userId if budget else None

    def unread_count(self, user_id):
        """Navbar badge (FR-17): COUNT(*) of the user's unread notifications."""
        return self.scalar(db.select(db.func.count(BudgetNotification.notificationId))
                           .join(Budget, BudgetNotification.budgetId == Budget.budgetId)
                           .where(Budget.userId == user_id, BudgetNotification.isRead.is_(False))) or 0
