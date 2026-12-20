"""Shared expenses domain: bills, payments, settlements, reminders and activity (FR-09..FR-13, FR-20, FR-24, FR-25)."""
from controllers.shared import (fr09_create_shared_expense_controller, fr10_participants_controller,  # noqa: F401
                                fr11_split_bill_controller, fr12_payments_controller,
                                fr13_shared_history_controller, fr20_settlements_controller,
                                fr24_settlement_reminders_controller)  # (import = register the routes)
from controllers.shared.shared_blueprint import shared_expenses_bp

BLUEPRINTS = (shared_expenses_bp,)
