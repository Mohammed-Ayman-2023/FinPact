"""Budgets domain: monthly budget, category limits, warnings and notifications (FR-14..FR-17)."""
from controllers.budgets.fr17_budget_warnings_controller import notifications_bp
from controllers.budgets import (fr14_monthly_budget_controller, fr15_category_limits_controller,  # noqa: F401
                                 fr16_budget_usage_controller)  # (import = register the routes)
from controllers.budgets.budgets_blueprint import budgets_bp

BLUEPRINTS = (budgets_bp, notifications_bp)
