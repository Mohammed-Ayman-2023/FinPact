"""FR-14 Set or update the monthly budget (CONTROLLER). Owner: Jumana Mostafa Kamel.

Model: models/budget_model.py (Budget), repositories/budget_repository.py
View:  templates/budgets/fr14_monthly_budget_view.html
Form:  forms/budget_forms.py (BudgetForm)
"""
from flask import flash, redirect, render_template, url_for
from flask_login import current_user, login_required
from sqlalchemy.exc import SQLAlchemyError

from controllers.budgets.budgets_blueprint import budget_repo, budgets_bp, get_current_period
from forms.budget_forms import BudgetForm
from models.budget_model import Budget
from models.budget_warnings_model import check_thresholds


# FR-14: Set or update monthly budget
@budgets_bp.route("/set", methods=["GET", "POST"])
@login_required
def set_budget():

    form = BudgetForm()

    if not form.is_submitted():
        form.period.data = get_current_period()

    if form.validate_on_submit():

        period = form.period.data
        total_amount = form.totalAmount.data

        try:
            budget = budget_repo.for_user_period(
                current_user.userId,
                period
            )

            # Check whether the user already has a budget.
            if budget is not None:

                if form.confirm_update.data != "yes":
                    return render_template(
                        "budgets/fr14_monthly_budget_view.html",
                        form=form,
                        existing_budget=budget,
                        confirm_update=True
                    )

            # Create a new budget or update the existing one.
            if budget is None:
                budget = Budget(
                    userId=current_user.userId,
                    period=period,
                    totalAmount=total_amount
                )

                budget_repo.add(budget)

            else:
                budget.totalAmount = total_amount

            # Ensure category limits do not exceed the new budget.
            limits_total = budget.limits_total()

            if total_amount < limits_total:
                budget_repo.rollback()

                flash(
                    f"Monthly budget cannot be lower than the "
                    f"total category limits (EGP {limits_total:.2f}).",
                    "danger"
                )

                return render_template(
                    "budgets/fr14_monthly_budget_view.html",
                    form=form
                )

            # Generate warnings within the same transaction.
            budget_repo.flush()

            notifications = check_thresholds(
                current_user.userId,
                period
            )

            budget_repo.commit()

            flash("Budget saved successfully!", "success")

            for notification in notifications:
                flash(notification.message, "warning")

            return redirect(
                url_for(
                    "budgets.index",
                    period=period
                )
            )

        except (SQLAlchemyError, ValueError):
            budget_repo.rollback()

            flash(
                "An error occurred while saving the budget.",
                "danger"
            )

    return render_template(
        "budgets/fr14_monthly_budget_view.html",
        form=form
    )


