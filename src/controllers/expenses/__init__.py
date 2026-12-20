"""Personal expenses domain (FR-03..FR-08)."""
from controllers.expenses.history import history_bp
from controllers.expenses.routes import expenses_bp

BLUEPRINTS = (expenses_bp, history_bp)
