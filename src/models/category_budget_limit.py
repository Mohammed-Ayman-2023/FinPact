
"""Category spending limits (FR-15)."""

from decimal import Decimal, InvalidOperation

from sqlalchemy.dialects import mysql
from sqlalchemy.orm import validates

from extensions import db


class CategoryBudgetLimit(db.Model):
    """Represents a spending limit for one category in a monthly budget."""

    __tablename__ = "category_budget_limits"

    __table_args__ = (
        db.UniqueConstraint(
            "budgetId",
            "categoryId",
            name="uq_category_budget"
        ),
        db.CheckConstraint(
            "limitAmount BETWEEN 0.01 AND 1000000.00",
            name="chk_category_limit_amount"
        ),
    )

    limitId = db.Column(
        db.Integer().with_variant(
            mysql.INTEGER(unsigned=True),
            "mysql"
        ),
        primary_key=True,
        autoincrement=True
    )

    limitAmount = db.Column(
        db.Numeric(12, 2),
        nullable=False
    )

    budgetId = db.Column(
        db.Integer().with_variant(
            mysql.INTEGER(unsigned=True),
            "mysql"
        ),
        db.ForeignKey(
            "budgets.budgetId",
            ondelete="CASCADE"
        ),
        nullable=False
    )

    categoryId = db.Column(
        db.Integer().with_variant(
            mysql.INTEGER(unsigned=True),
            "mysql"
        ),
        db.ForeignKey(
            "expense_categories.categoryId"
        ),
        nullable=False,
        index=True
    )

    budget = db.relationship(
        "Budget",
        back_populates="category_limits"
    )

    category = db.relationship("ExpenseCategory")

    @validates("limitAmount")
    def validate_limit_amount(self, key, value):
        """Validate the limit amount and decimal precision."""
        try:
            amount = Decimal(str(value))

            if not amount.is_finite():
                raise ValueError("Limit must be a finite number.")

            if amount < Decimal("0.01") or amount > Decimal("1000000.00"):
                raise ValueError(
                    "Limit must be between 0.01 and 1,000,000."
                )

            if amount != amount.quantize(Decimal("0.01")):
                raise ValueError(
                    "Limit cannot have more than two decimal places."
                )

            return amount

        except (InvalidOperation, TypeError):
            raise ValueError("Please enter a valid limit amount.")

    def __repr__(self):
        return (
            f"<CategoryBudgetLimit "
            f"budgetId={self.budgetId} "
            f"categoryId={self.categoryId} "
            f"limitAmount={self.limitAmount}>"
        )
