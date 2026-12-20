"""History and search queries over personal expenses (FR-06, FR-08). Owner: Mohammed Ayman.

Bonus 1C: the query code now lives in repositories/expense_repository.py. These functions are kept
as thin wrappers so older imports keep working; new code should use ExpenseRepository directly.
"""
from repositories.expense_repository import ExpenseRepository

_repo = ExpenseRepository()


def history_for(user_id):
    return _repo.history_statement(user_id)


def search(user_id, **filters):
    return _repo.history_statement(user_id, **filters)


def count_and_total(user_id, **filters):
    return _repo.count_and_total(user_id, **filters)


def month_total(user_id, first_day, last_day):
    return _repo.count_and_total(user_id, date_from=first_day, date_to=last_day)[1]
