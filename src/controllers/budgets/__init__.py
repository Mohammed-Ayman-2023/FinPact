"""Budgets domain: monthly budget, category limits, warnings and notifications (FR-14..FR-17)."""
from controllers.budgets.notifications import notifications_bp
from controllers.budgets.routes import budgets_bp

BLUEPRINTS = (budgets_bp, notifications_bp)
