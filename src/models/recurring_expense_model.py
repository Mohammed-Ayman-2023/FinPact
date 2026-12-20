
"""Recurring monthly expenses (FR-23)."""

from datetime import date
from decimal import Decimal

from sqlalchemy.dialects import mysql

from extensions import db
from models.personal_expense_model import PersonalExpense


class RecurringExpense(db.Model):
    __tablename__ = "recurring_expenses"

    recurringId = db.Column(
        db.Integer().with_variant(mysql.INTEGER(unsigned=True), "mysql"),
        primary_key=True,
        autoincrement=True
    )

    amount = db.Column(db.Numeric(12, 2), nullable=False)
    categoryId = db.Column(
        db.Integer().with_variant(mysql.INTEGER(unsigned=True), "mysql"),
        db.ForeignKey("expense_categories.categoryId"),
        nullable=False
    )
    description = db.Column(db.String(255), nullable=True)
    dayOfMonth = db.Column(db.Integer, nullable=False)
    startPeriod = db.Column(db.String(7), nullable=False)
    lastGeneratedPeriod = db.Column(db.String(7), nullable=True)
    isActive = db.Column(db.Boolean, nullable=False, default=True)
    userId = db.Column(
        db.Integer().with_variant(mysql.INTEGER(unsigned=True), "mysql"),
        db.ForeignKey("users.userId"),
        nullable=False
    )

    category = db.relationship("ExpenseCategory")

    __table_args__ = (
        db.CheckConstraint(
            "dayOfMonth BETWEEN 1 AND 28",
            name="check_recurring_day"
        ),
        db.CheckConstraint(
            "amount >= 0.01 AND amount <= 1000000.00",
            name="check_recurring_amount"
        ),
    )

    @staticmethod
    def _next_period(period):
        year, month = map(int, period.split("-"))
        return f"{year + 1:04d}-01" if month == 12 else f"{year:04d}-{month + 1:02d}"

    @classmethod
    def generate_due(cls, today=None):
        """Generate every due monthly occurrence that has not been generated."""
        today = today or date.today()
        current_period = today.strftime("%Y-%m")
        generated_count = 0

        recurring_items = db.session.scalars(
            db.select(cls)
            .where(cls.isActive.is_(True))
            .order_by(cls.recurringId)
            .with_for_update()
        ).all()

        for item in recurring_items:
            # Start after the last generated month (never generate the same month twice).
            period = (cls._next_period(item.lastGeneratedPeriod) if item.lastGeneratedPeriod
                      else item.startPeriod)

            while period <= current_period:
                year, month = map(int, period.split("-"))
                due_date = date(year, month, item.dayOfMonth)

                # The current month's occurrence is not due yet.
                if due_date > today:
                    break

                expense = PersonalExpense(
                    amount=item.amount,
                    date=due_date,
                    description=item.description,
                    userId=item.userId,
                    categoryId=item.categoryId
                )

                db.session.add(expense)
                item.lastGeneratedPeriod = period
                generated_count += 1

                # Move to the next calendar month.
                if month == 12:
                    period = f"{year + 1:04d}-01"
                else:
                    period = f"{year:04d}-{month + 1:02d}"

        db.session.flush()
        return generated_count

    def __repr__(self):
        return f"<RecurringExpense {self.recurringId}: {self.amount}>"
