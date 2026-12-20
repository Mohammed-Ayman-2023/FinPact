"""Shared-expense activity log (FR-25, bonus). Owner: Haneen

Every change to a shared expense adds one row here, in the SAME transaction as the change itself (NFR-04):
log() only adds the row to the session, and the calling method commits or rolls back both together.
"""
from datetime import datetime

from extensions import db

DETAIL_MAX = 200

ACTION_LABELS = {
    "created": "created the expense",
    "edited": "edited the expense",
    "participant_added": "added a participant",
    "participant_removed": "removed a participant",
    "payment_recorded": "recorded a payment",
    "settlement_recorded": "recorded a settlement",
    "settlement_confirmed": "confirmed a settlement",
    "settlement_rejected": "rejected a settlement",
    "reminder_sent": "sent a reminder",
}

class SharedActivity(db.Model):
    __tablename__ = "shared_activity_log"
    __table_args__ = (db.Index("idx_activity_expense_created", "sharedExpenseId", "createdAt"),)

    activityId = db.Column(db.Integer, primary_key=True)
    sharedExpenseId = db.Column(db.Integer, db.ForeignKey("shared_expenses.sharedExpenseId", ondelete="CASCADE"),
                                nullable=False)
    userId = db.Column(db.Integer, db.ForeignKey("users.userId"), nullable=False, index=True)
    action = db.Column(db.Enum(*ACTION_LABELS, name="shared_activity_action"), nullable=False)
    detail = db.Column(db.String(DETAIL_MAX), nullable=True)
    createdAt = db.Column(db.DateTime, nullable=False, default=datetime.now, server_default=db.func.now())

    user = db.relationship("User")

    @property
    def label(self):
        return ACTION_LABELS.get(self.action, self.action)

    @classmethod
    def for_bill(cls, shared_expense_id, limit=50):
        """The latest entries of one shared expense, newest first."""
        return db.session.scalars(
            db.select(cls)
            .where(cls.sharedExpenseId == shared_expense_id)
            .order_by(cls.createdAt.desc(), cls.activityId.desc())
            .limit(limit)
        ).all()

def log(bill, user, action, detail=None):
    """Add one activity row to the current session. It never commits: the caller's commit saves it,
    and the caller's rollback discards it. `user` is the person who did it (a User or a user id)."""
    if action not in ACTION_LABELS:
        raise ValueError(f"Unknown activity action: {action}")
    text = (detail or "").strip()
    if len(text) > DETAIL_MAX:
        text = text[:DETAIL_MAX - 1].rstrip() + "…"
    entry = SharedActivity(sharedExpenseId=bill.sharedExpenseId, userId=getattr(user, "userId", user),
                           action=action, detail=text or None)
    db.session.add(entry)
    return entry