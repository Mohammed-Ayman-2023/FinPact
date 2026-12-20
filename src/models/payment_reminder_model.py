"""Settlement reminders (FR-24, bonus). Owner: Haneen Abd El-Karim Mohamed.

A creditor of a shared expense sends an in-app reminder to a debtor of the same expense.
Rules: only someone who is owed money can send; only to someone who owes money; at most one reminder
per debtor per expense per 24 hours. The debtor sees it in the notification list (FR-17) and can mark it read.
The reminder row and its activity-log row (FR-25) are saved in one transaction (NFR-04).
"""
from datetime import datetime, timedelta
from decimal import Decimal

from extensions import db

REMINDER_COOLDOWN = timedelta(hours=24)


class ReminderError(ValueError):
    """The reminder breaks a rule; the message is shown to the user."""


class PaymentReminder(db.Model):
    __tablename__ = "payment_reminders"
    __table_args__ = (db.Index("idx_reminder_pair", "sharedExpenseId", "toUserId", "createdAt"),)

    reminderId = db.Column(db.Integer, primary_key=True)
    sharedExpenseId = db.Column(db.Integer, db.ForeignKey("shared_expenses.sharedExpenseId", ondelete="CASCADE"),
                                nullable=False)
    fromUserId = db.Column(db.Integer, db.ForeignKey("users.userId"), nullable=False)
    toUserId = db.Column(db.Integer, db.ForeignKey("users.userId"), nullable=False, index=True)
    amount = db.Column(db.Numeric(12, 2), nullable=False)
    createdAt = db.Column(db.DateTime, nullable=False, default=datetime.now)
    isRead = db.Column(db.Boolean, nullable=False, default=False)

    sender = db.relationship("User", foreign_keys=[fromUserId])
    receiver = db.relationship("User", foreign_keys=[toUserId])
    sharedExpense = db.relationship("SharedExpense")

    @property
    def message(self):
        return (f"{self.sender.name} reminds you that you owe {self.amount:,.2f} EGP "
                f"for \"{self.sharedExpense.title}\".")


def owed_amount(expense, debtor_id, creditor_id):
    """What the debtor still owes, capped by what the creditor is owed (same rule as FR-20)."""
    from models.balances_model import net_balances

    nets = net_balances(expense)
    debt = -nets.get(debtor_id, Decimal("0"))
    credit = nets.get(creditor_id, Decimal("0"))
    return max(min(debt, credit), Decimal("0.00"))


def last_reminder(expense_id, to_user_id):
    return db.session.scalar(
        db.select(PaymentReminder)
        .where(PaymentReminder.sharedExpenseId == expense_id, PaymentReminder.toUserId == to_user_id)
        .order_by(PaymentReminder.createdAt.desc())
        .limit(1))


def send_reminder(expense, from_user_id, to_user_id, now=None):
    """FR-24: create the reminder (and its FR-25 activity entry) in one transaction."""
    from models.balances_model import net_balances
    from models.shared_activity_model import log as log_activity

    now = now or datetime.now()
    if not expense.is_member(from_user_id) or to_user_id not in expense.participant_ids:
        raise PermissionError("Only participants of this shared expense can send or receive reminders.")
    if from_user_id == to_user_id:
        raise ReminderError("You cannot remind yourself.")
    nets = net_balances(expense)
    if nets.get(from_user_id, Decimal("0")) <= 0:
        raise ReminderError("Only a participant who is owed money can send a reminder.")
    if nets.get(to_user_id, Decimal("0")) >= 0:
        raise ReminderError("This person does not owe money on this expense.")
    previous = last_reminder(expense.sharedExpenseId, to_user_id)
    if previous is not None and now - previous.createdAt < REMINDER_COOLDOWN:
        wait = previous.createdAt + REMINDER_COOLDOWN - now
        hours = max(1, int(wait.total_seconds() // 3600) + (1 if wait.total_seconds() % 3600 else 0))
        raise ReminderError(f"A reminder was already sent to this person in the last 24 hours. "
                            f"Try again in about {hours} hour(s).")
    amount = owed_amount(expense, to_user_id, from_user_id)
    try:
        reminder = PaymentReminder(sharedExpenseId=expense.sharedExpenseId, fromUserId=from_user_id,
                                   toUserId=to_user_id, amount=amount, createdAt=now)
        db.session.add(reminder)
        debtor = next((p.user for p in expense.participants if p.userId == to_user_id), None)
        log_activity(expense, from_user_id, "reminder_sent",
                     f"to {debtor.name if debtor else 'a participant'} for {amount:,.2f} EGP")
        db.session.commit()
        return reminder
    except Exception:
        db.session.rollback()
        raise
