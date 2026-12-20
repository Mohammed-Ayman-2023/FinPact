"""Budgets and category limits (FR-14, FR-15, FR-16). Owner: Jumana Mostafa Kamel."""
from extensions import db
from models.budget_model import Budget
from models.category_budget_limit_model import CategoryBudgetLimit
from repositories.base import SqlAlchemyRepository


class BudgetRepository(SqlAlchemyRepository):
    model = Budget

    def for_user_period(self, user_id, period):
        return self.scalar(db.select(Budget).where(Budget.userId == user_id, Budget.period == period))


class LimitRepository(SqlAlchemyRepository):
    model = CategoryBudgetLimit

    def for_budget_category(self, budget_id, category_id):
        return self.scalar(db.select(CategoryBudgetLimit).where(
            CategoryBudgetLimit.budgetId == budget_id, CategoryBudgetLimit.categoryId == category_id))
