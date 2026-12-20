"""Settlement reminders (FR-24, bonus). Owner: Haneen Abd El-Karim Mohamed."""
from extensions import db
from models.payment_reminder_model import PaymentReminder
from repositories.base import SqlAlchemyRepository


class ReminderRepository(SqlAlchemyRepository):
    model = PaymentReminder

    def _to_user(self, user_id):
        return db.select(PaymentReminder).where(PaymentReminder.toUserId == user_id)

    def list_for_user(self, user_id):
        return self.scalars(self._to_user(user_id).order_by(PaymentReminder.createdAt.desc(),
                                                             PaymentReminder.reminderId.desc()))

    def unread_for_user(self, user_id):
        return self.scalars(self._to_user(user_id).where(PaymentReminder.isRead.is_(False)))

    def unread_count(self, user_id):
        return self.scalar(db.select(db.func.count(PaymentReminder.reminderId))
                           .where(PaymentReminder.toUserId == user_id, PaymentReminder.isRead.is_(False))) or 0

    def sent_for_bill(self, expense_id):
        return self.scalars(db.select(PaymentReminder)
                            .where(PaymentReminder.sharedExpenseId == expense_id)
                            .order_by(PaymentReminder.createdAt.desc()))
