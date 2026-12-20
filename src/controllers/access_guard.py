"""AccessGuard (CR-1, CR-2). Owner: Mohammed Ayman.

CR-1 (login required) is done with Flask-Login's @login_required on every route.
CR-2 (ownership) is done here:

    expense = get_owned_or_404(PersonalExpense, expense_id)          # 404 if missing, 403 if not yours
    bill = get_member_or_404(SharedExpense, shared_id)               # 403 if you are not in the bill
"""
from flask import abort
from flask_login import current_user

from repositories.base import SqlAlchemyRepository


def owns_or_abort(record, owner_field="userId"):
    if getattr(record, owner_field) != current_user.userId:
        abort(403)  # shows "Access denied"
    return record


def get_owned_or_404(model, record_id, owner_field="userId"):
    record = SqlAlchemyRepository(model=model).get(record_id)
    if record is None:
        abort(404)
    return owns_or_abort(record, owner_field)


def get_member_or_404(model, record_id):
    """For shared expenses: the creator and the participants may open it, nobody else."""
    record = SqlAlchemyRepository(model=model).get(record_id)
    if record is None:
        abort(404)
    if not record.is_member(current_user.userId):
        abort(403)
    return record
