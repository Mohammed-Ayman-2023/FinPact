"""REPOSITORY layer (Bonus 1C).

Every database query and every write/commit used by the controllers lives here.
Controllers (Flask route handlers) never import `db`, never build a `select()` and never call
`db.session` directly. They call a repository method named by its intent instead.

Conventions:
- one repository class per aggregate, e.g. ExpenseRepository for PersonalExpense;
- methods return model objects or plain values; they never flash, abort or render;
- add()/delete()/flush()/commit()/rollback() keep a multi-row change in ONE transaction (NFR-04).
"""
from repositories.activity_repository import ActivityRepository
from repositories.budget_repository import BudgetRepository, LimitRepository
from repositories.category_repository import CategoryRepository
from repositories.expense_repository import ExpenseRepository
from repositories.notification_repository import NotificationRepository
from repositories.recurring_repository import RecurringRepository
from repositories.reminder_repository import ReminderRepository
from repositories.shared_expense_repository import SettlementRepository, SharedExpenseRepository
from repositories.user_repository import UserRepository

__all__ = ["ActivityRepository", "ReminderRepository", "BudgetRepository", "LimitRepository", "CategoryRepository", "ExpenseRepository",
           "NotificationRepository", "RecurringRepository", "SettlementRepository",
           "SharedExpenseRepository", "UserRepository"]
