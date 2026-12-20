"""Fixed categories (FR-07). Owner: Jumana Mostafa Kamel."""
from extensions import db
from models.category_model import ExpenseCategory
from repositories.base import SqlAlchemyRepository


class CategoryRepository(SqlAlchemyRepository):
    model = ExpenseCategory

    def all_ordered(self):
        return self.scalars(db.select(ExpenseCategory).order_by(ExpenseCategory.categoryId))
