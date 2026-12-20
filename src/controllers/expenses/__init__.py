"""Personal expenses domain (FR-03..FR-08) plus CSV export (FR-22) and recurring expenses (FR-23)."""
from controllers.expenses import (fr03_add_expense_controller, fr04_edit_expense_controller,  # noqa: F401
                                  fr05_delete_expense_controller, fr07_categories_controller)  # (import = register the routes)
from controllers.expenses.fr22_csv_export_controller import expense_export_bp
from controllers.expenses.expenses_blueprint import expenses_bp
from controllers.expenses.fr06_expense_history_controller import history_bp
from controllers.expenses.fr23_recurring_expenses_controller import recurring_bp

# recurring_bp is registered before expenses_bp so /expenses/recurring/ is matched first.
BLUEPRINTS = (recurring_bp, expense_export_bp, expenses_bp, history_bp)
