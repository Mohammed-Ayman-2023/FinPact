"""FR-03 Add a personal expense (CONTROLLER). Owner: Jumana Mostafa Kamel.

Model: models/personal_expense_model.py (PersonalExpense), repositories/expense_repository.py
View:  templates/expenses/fr03_add_expense_view.html
Form:  forms/expense_forms.py (PersonalExpenseForm)
"""
from flask import flash, redirect, render_template, url_for
from flask_login import current_user, login_required
from sqlalchemy.exc import SQLAlchemyError

from controllers.expenses.expenses_blueprint import (expense_repo, expenses_bp, flash_budget_notifications,
                                                     refresh_budget_warnings)
from controllers.expenses.fr07_categories_controller import load_category_choices
from forms.expense_forms import PersonalExpenseForm
from models import PersonalExpense


def create_personal_expense(data, user_id):
    """Create a personal expense without committing the transaction."""

    expense = PersonalExpense(
        amount=data["amount"],
        date=data["date"],
        description=(data.get("description") or "").strip() or None,
        userId=user_id,
        categoryId=data["categoryId"]
    )

    expense_repo.add(expense)

    return expense


# FR-03: Add a personal expense
@expenses_bp.route("/add", methods=["GET", "POST"])
@login_required
def add_expense():

    form = PersonalExpenseForm()
    load_category_choices(form)

    if form.validate_on_submit():

        try:
            expense = create_personal_expense(
                {
                    "amount": form.amount.data,
                    "date": form.date.data,
                    "description": form.description.data,
                    "categoryId": form.categoryId.data
                },
                current_user.userId
            )

            expense_repo.flush()

            notifications = refresh_budget_warnings(
                current_user.userId,
                expense.date.strftime("%Y-%m")
            )

            expense_repo.commit()

            flash("Expense added successfully!", "success")
            flash_budget_notifications(notifications)

            return redirect(url_for("history.index"))

        except (SQLAlchemyError, ValueError):
            expense_repo.rollback()

            flash(
                "An error occurred while saving the expense.",
                "danger"
            )

    return render_template(
        "expenses/fr03_add_expense_view.html",
        form=form
    )


