"""FR-04 Edit a personal expense (CONTROLLER, owner only). Owner: Jumana Mostafa Kamel.

Model: models/personal_expense_model.py (PersonalExpense), repositories/expense_repository.py
View:  templates/expenses/fr04_edit_expense_view.html
Form:  forms/expense_forms.py (PersonalExpenseForm)
"""
from flask import flash, redirect, render_template, url_for
from flask_login import current_user, login_required
from sqlalchemy.exc import SQLAlchemyError

from controllers.expenses.expenses_blueprint import (expense_repo, expenses_bp, flash_budget_notifications,
                                                     get_owned_expense, refresh_budget_warnings)
from controllers.expenses.fr07_categories_controller import load_category_choices
from forms.expense_forms import PersonalExpenseForm


# FR-04: Edit a personal expense
@expenses_bp.route(
    "/<int:expense_id>/edit",
    methods=["GET", "POST"]
)
@login_required
def edit_expense(expense_id):

    expense = get_owned_expense(expense_id)

    form = PersonalExpenseForm()
    load_category_choices(form)

    if form.validate_on_submit():

        try:
            old_period = expense.date.strftime("%Y-%m")

            expense.amount = form.amount.data
            expense.date = form.date.data
            expense.description = (
                form.description.data or ""
            ).strip() or None
            expense.categoryId = form.categoryId.data

            expense_repo.flush()

            new_period = expense.date.strftime("%Y-%m")

            notifications = refresh_budget_warnings(
                current_user.userId,
                old_period,
                new_period
            )

            expense_repo.commit()

            flash("Expense updated successfully!", "success")
            flash_budget_notifications(notifications)

            return redirect(url_for("history.index"))

        except (SQLAlchemyError, ValueError):
            expense_repo.rollback()

            flash(
                "An error occurred while updating the expense.",
                "danger"
            )

    elif not form.is_submitted():

        form.amount.data = expense.amount
        form.date.data = expense.date
        form.description.data = expense.description
        form.categoryId.data = expense.categoryId

    return render_template(
        "expenses/fr04_edit_expense_view.html",
        form=form,
        expense=expense
    )


