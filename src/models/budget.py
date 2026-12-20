
"""Monthly budgets (FR-14)."""

from decimal import Decimal

from sqlalchemy.dialects import mysql

from extensions import db


class Budget(db.Model):
    __tablename__ = "budgets"

    __table_args__ = (
        db.UniqueConstraint(
            "userId",
            "period",
            name="uq_budgets_user_period"
        ),
        db.CheckConstraint(
            "totalAmount BETWEEN 0.01 AND 1000000.00",
            name="chk_budgets_total_amount"
        ),
    )

    budgetId = db.Column(
        db.Integer().with_variant(
            mysql.INTEGER(unsigned=True),
            "mysql"
        ),
        primary_key=True,
        autoincrement=True
    )

    totalAmount = db.Column(
        db.Numeric(12, 2),
        nullable=False
    )

    period = db.Column(
        db.CHAR(7),
        nullable=False
    )

    userId = db.Column(
        db.Integer().with_variant(
            mysql.INTEGER(unsigned=True),
            "mysql"
        ),
        db.ForeignKey("users.userId"),
        nullable=False,
        index=True
    )

    category_limits = db.relationship(
        "CategoryBudgetLimit",
        back_populates="budget",
        cascade="all, delete-orphan",
        passive_deletes=True
    )

    @classmethod
    def for_user_period(cls, user_id, period):
        """Return the budget for a specific user and month."""
        return db.session.scalar(
            db.select(cls).where(
                cls.userId == user_id,
                cls.period == period
            )
        )

    def limits_total(self):
        """Return the sum of all category limits."""
        return sum(
            (
                Decimal(str(limit.limitAmount))
                for limit in self.category_limits
            ),
            Decimal("0.00")
        )

    def __repr__(self):
        return (
            f"<Budget userId={self.userId} "
            f"period={self.period} "
            f"totalAmount={self.totalAmount}>"
        )
