"""Personal-expense routes (FR-04, FR-05, FR-07). Owner: Jumana Mostafa Kamel."""
from flask import abort, flash, jsonify, redirect, render_template, url_for
from flask_login import current_user, login_required
from sqlalchemy.exc import SQLAlchemyError

from controllers.expenses.expenses_blueprint import (expense_repo, expenses_bp, flash_budget_notifications,
                                                     get_owned_expense, refresh_budget_warnings)
from forms.expense_forms import DeleteExpenseForm, PersonalExpenseForm, category_choices
from repositories import CategoryRepository


def load_category_choices(form):
    """Load the fixed expense categories into the form."""

    form.categoryId.choices = category_choices()


# FR-07: Get the fixed expense categories
@expenses_bp.route("/categories", methods=["GET"])
@login_required
def get_categories():

    categories = CategoryRepository().all_ordered()

    return jsonify([
        category.to_dict()
        for category in categories
    ]), 200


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
        "expenses/delete.html",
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
