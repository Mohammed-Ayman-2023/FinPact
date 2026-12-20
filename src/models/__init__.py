"""MODEL layer: one file per entity (SDS Table 5). Owner of this file: Mohammed Ayman.

Feature modules import the models they use directly, e.g.
    from models.personal_expense import PersonalExpense
so a new model file never needs a change here.
"""
from models.user import User  # noqa: F401  (registers the Flask-Login user loader)
from models.category import ExpenseCategory  # noqa: F401
