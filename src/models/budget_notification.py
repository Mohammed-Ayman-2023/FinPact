
"""Budget notifications (FR-17)."""

from sqlalchemy.dialects import mysql

from extensions import db
from models.budget import Budget


class BudgetNotification(db.Model):
    """Represents a budget or category spending warning."""

    __tablename__ = "budget_notifications"

    __table_args__ = (
        db.CheckConstraint(
            "thresholdReached IN (80, 100)",
            name="chk_notification_threshold"
        ),
    )

    notificationId = db.Column(
        db.Integer().with_variant(
            mysql.INTEGER(unsigned=True),
            "mysql"
        ),
        primary_key=True,
        autoincrement=True
    )

    message = db.Column(
        db.String(255),
        nullable=False
    )

    createdAt = db.Column(
        db.DateTime,
        nullable=False,
        server_default=db.func.current_timestamp()
    )

    thresholdReached = db.Column(
        db.SmallInteger().with_variant(
            mysql.TINYINT,
            "mysql"
        ),
        nullable=False
    )

    isRead = db.Column(
        db.Boolean,
        nullable=False,
        default=False,
        server_default=db.false()
    )

    budgetId = db.Column(
        db.Integer().with_variant(
            mysql.INTEGER(unsigned=True),
            "mysql"
        ),
        db.ForeignKey("budgets.budgetId"),
        nullable=False,
        index=True
    )

    limitId = db.Column(
        db.Integer().with_variant(
            mysql.INTEGER(unsigned=True),
            "mysql"
        ),
        db.ForeignKey(
            "category_budget_limits.limitId",
            ondelete="SET NULL"
        ),
        nullable=True,
        index=True
    )

    budget = db.relationship("Budget")

    category_limit = db.relationship("CategoryBudgetLimit")

    @classmethod
    def unread_count(cls, user_id):
        """Return the number of unread notifications for a user."""

        return db.session.scalar(
            db.select(db.func.count(cls.notificationId))
            .join(
                Budget,
                cls.budgetId == Budget.budgetId
            )
            .where(
                Budget.userId == user_id,
                cls.isRead.is_(False)
            )
        ) or 0

    def __repr__(self):
        return (
            f"<BudgetNotification "
            f"id={self.notificationId} "
            f"threshold={self.thresholdReached} "
            f"isRead={self.isRead}>"
        )
