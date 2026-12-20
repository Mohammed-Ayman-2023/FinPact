"""Blueprint shared by the shared-expense controllers. Owner: Haneen Abd El-Karim Mohamed.

Routes live in one controller file per functional requirement:
    fr09_create_shared_expense_controller.py  FR-09 create / edit
    fr10_participants_controller.py           FR-10 participants
    fr11_split_bill_controller.py             FR-11 equal or custom split
    fr12_payments_controller.py               FR-12 payments and who owes whom
    fr13_shared_history_controller.py         FR-13 list and detail page
    fr20_settlements_controller.py            FR-20 settlements
    fr24_settlement_reminders_controller.py   FR-24 reminders (bonus)
    fr25_activity_log_controller.py           FR-25 activity log (bonus)
"""
from flask import Blueprint
from flask_wtf import FlaskForm

shared_expenses_bp = Blueprint("shared_expenses", __name__, url_prefix="/shared")


class ActionForm(FlaskForm):
    """Empty form: only carries the CSRF token for one-button POST actions (FR-24)."""


