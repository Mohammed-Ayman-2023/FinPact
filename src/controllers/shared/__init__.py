"""Shared expenses domain: one CONTROLLER file per functional requirement, all on the shared_expenses Blueprint.

    fr09_create_shared_expense_controller.py  FR-09    fr13_shared_history_controller.py        FR-13
    fr10_participants_controller.py           FR-10    fr20_settlements_controller.py           FR-20
    fr11_split_bill_controller.py             FR-11    fr24_settlement_reminders_controller.py  FR-24
    fr12_payments_controller.py               FR-12    fr25_activity_log_controller.py          FR-25
"""
from controllers.shared import (fr09_create_shared_expense_controller, fr10_participants_controller,  # noqa: F401
                                fr11_split_bill_controller, fr12_payments_controller,
                                fr13_shared_history_controller, fr20_settlements_controller,
                                fr24_settlement_reminders_controller, fr25_activity_log_controller)
from controllers.shared.shared_blueprint import shared_expenses_bp

BLUEPRINTS = (shared_expenses_bp,)
