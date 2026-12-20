"""Shared expenses domain: bills, payments, settlements, reminders and activity (FR-09..FR-13, FR-20, FR-24, FR-25)."""
from controllers.shared.routes import shared_expenses_bp

BLUEPRINTS = (shared_expenses_bp,)
