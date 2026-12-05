
from sqlalchemy.dialects import mysql

from src.extensions import db


class Category(db.Model):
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

    def to_dict(self):
        return {
            "categoryId": self.categoryId,
            "name": self.name
        }

    def __repr__(self):
        return f"<Category {self.name}>"
