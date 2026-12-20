"""Fixed expense categories (FR-07, A-10). Owner: Jumana Mostafa Kamel."""
from sqlalchemy.dialects import mysql

from extensions import db

# A-10: the categories are fixed; users cannot add, rename or delete them.
FIXED_CATEGORIES = ["Food", "Transportation", "Shopping", "Bills", "Entertainment", "Education", "Other"]


class ExpenseCategory(db.Model):
    __tablename__ = "expense_categories"

    __table_args__ = (
        db.CheckConstraint(
            "name IN ('Food', 'Transportation', 'Shopping', "
            "'Bills', 'Entertainment', 'Education', 'Other')",
            name="check_fixed_expense_categories"
        ),
    )

    categoryId = db.Column(
        db.Integer().with_variant(
            mysql.INTEGER(unsigned=True),
            "mysql"
        ),
        primary_key=True,
        autoincrement=True
    )

    name = db.Column(
        db.String(30),
        unique=True,
        nullable=False
    )

    @classmethod
    def all_ordered(cls):
        return db.session.scalars(db.select(cls).order_by(cls.categoryId)).all()

    def to_dict(self):
        return {
            "categoryId": self.categoryId,
            "name": self.name
        }

    def __repr__(self):
        return f"<ExpenseCategory {self.name}>"


# The personal-expenses branch called this class "Category"; both names work.
Category = ExpenseCategory
