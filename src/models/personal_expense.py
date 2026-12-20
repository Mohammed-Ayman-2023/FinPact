"""Personal expense (FR-03, FR-04, FR-05). Owner: Jumana Mostafa Kamel."""
from datetime import date
from decimal import Decimal, InvalidOperation

from sqlalchemy.dialects import mysql
from sqlalchemy.orm import validates

from extensions import db


class PersonalExpense(db.Model):
    """Represents a personal expense created by a user."""

    __tablename__ = "personal_expenses"

    __table_args__ = (
        db.CheckConstraint(
            "amount >= 0.01 AND amount <= 1000000.00",
            name="check_personal_expense_amount"
        ),
    )

    expenseId = db.Column(
        db.Integer().with_variant(
            mysql.INTEGER(unsigned=True),
            "mysql"
        ),
        primary_key=True,
        autoincrement=True
    )

    amount = db.Column(
        db.Numeric(12, 2),
        nullable=False
    )

    date = db.Column(
        db.Date,
        nullable=False
    )

    description = db.Column(
        db.String(255),
        nullable=True
    )

    userId = db.Column(
        db.Integer().with_variant(
            mysql.INTEGER(unsigned=True),
            "mysql"
        ),
        db.ForeignKey("users.userId"),
        nullable=False
    )

    categoryId = db.Column(
        db.Integer().with_variant(
            mysql.INTEGER(unsigned=True),
            "mysql"
        ),
        db.ForeignKey("expense_categories.categoryId"),
        nullable=False
    )

    category = db.relationship("ExpenseCategory")

    @validates("amount")
    def validate_amount(self, key, value):
        """Ensure the expense amount is within the allowed range."""

        try:
            amount = Decimal(str(value))

            if not amount.is_finite():
                raise ValueError("Amount must be a finite number.")

            if amount < Decimal("0.01") or amount > Decimal("1000000.00"):
                raise ValueError(
                    "Amount must be between 0.01 and 1,000,000."
                )

            if amount != amount.quantize(Decimal("0.01")):
                raise ValueError(
                    "Amount cannot have more than two decimal places."
                )

            return amount

        except (InvalidOperation, TypeError):
            raise ValueError("Please enter a valid amount.")

    @validates("date")
    def validate_date(self, key, value):
        """Prevent expenses from having a future date."""

        if not isinstance(value, date):
            raise ValueError("Please enter a valid expense date.")

        if value > date.today():
            raise ValueError("Expense date cannot be in the future.")

        return value

    def __repr__(self):
        return f"<PersonalExpense {self.expenseId}: {self.amount}>"
