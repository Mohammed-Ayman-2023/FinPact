from src.extensions import db


class ExpenseCategory(db.Model):
    __tablename__ = "expense_categories"

    categoryId = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name = db.Column(db.String(30), unique=True, nullable=False)

    @classmethod
    def all_ordered(cls):
        return cls.query.order_by(cls.categoryId).all()

    def __repr__(self):
        return f"<ExpenseCategory {self.name}>"