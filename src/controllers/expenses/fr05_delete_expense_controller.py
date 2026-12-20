"""FR-05 Delete a personal expense with confirmation (CONTROLLER, owner only). Owner: Jumana Mostafa Kamel.

Model: models/personal_expense_model.py (PersonalExpense), repositories/expense_repository.py
View:  templates/expenses/fr05_delete_expense_view.html
Form:  forms/expense_forms.py (DeleteExpenseForm)
"""
from flask import abort, flash, redirect, render_template, url_for
from flask_login import current_user, login_required
from sqlalchemy.exc import SQLAlchemyError

from controllers.expenses.expenses_blueprint import (expense_repo, expenses_bp, flash_budget_notifications,
                                                     get_owned_expense, refresh_budget_warnings)
from forms.expense_forms import DeleteExpenseForm


# FR-05: Display the delete confirmation page
@expenses_bp.route(
    "/<int:expense_id>/delete",
    methods=["GET"]
)
@login_required
def confirm_delete_expense(expense_id):

    expense = get_owned_expense(expense_id)
    form = DeleteExpenseForm()

    return render_template(
        "expenses/fr05_delete_expense_view.html",
        expense=expense,
        form=form
    )


# FR-05: Delete a personal expense
@expenses_bp.route(
    "/<int:expense_id>/delete",
    methods=["POST"]
)
@login_required
def delete_expense(expense_id):

    expense = get_owned_expense(expense_id)

    form = DeleteExpenseForm()

    if not form.validate_on_submit():
        abort(400)

    try:
        affected_period = expense.date.strftime("%Y-%m")

        expense_repo.delete(expense)
        expense_repo.flush()

        notifications = refresh_budget_warnings(
            current_user.userId,
            affected_period
        )

        expense_repo.commit()

        flash("Expense deleted successfully!", "success")
        flash_budget_notifications(notifications)

    except (SQLAlchemyError, ValueError):
        expense_repo.rollback()

        flash(
            "An error occurred while deleting the expense.",
            "danger"
        )

    return redirect(url_for("history.index"))
