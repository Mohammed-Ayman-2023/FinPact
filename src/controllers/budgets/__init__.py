"""Budgets domain: monthly budget, category limits, warnings and notifications (FR-14..FR-17)."""
from controllers.budgets.notifications import notifications_bp
from controllers.budgets import fr14_monthly_budget_controller, fr15_category_limits_controller, routes  # noqa: F401  (register the routes)
from controllers.budgets.budgets_blueprint import budgets_bp

BLUEPRINTS = (budgets_bp, notifications_bp)
