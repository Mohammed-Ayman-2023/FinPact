"""FR-15 Category spending limits (CONTROLLER). Owner: Jumana Mostafa Kamel.

Model: models/category_budget_limit_model.py (CategoryBudgetLimit), repositories/budget_repository.py
View:  templates/budgets/fr15_category_limits_view.html
Form:  forms/budget_forms.py (LimitForm)
"""
from decimal import Decimal

from flask import abort, flash, redirect, render_template, url_for
from flask_login import current_user, login_required
from sqlalchemy.exc import SQLAlchemyError

from controllers.budgets.budgets_blueprint import budget_repo, budgets_bp, get_current_period, get_owned_budget, limit_repo
from forms.budget_forms import LimitForm
from models.budget_warnings_model import check_thresholds
from models.category_budget_limit_model import CategoryBudgetLimit


# FR-15: Add or replace a category spending limit
@budgets_bp.route(
    "/<period>/limits",
    methods=["GET", "POST"]
)
@login_required
def manage_limits(period):

    budget = get_owned_budget(period)

    if period < get_current_period():
        abort(403)

    form = LimitForm()

    if form.validate_on_submit():

        try:
            category_id = form.categoryId.data
            amount = form.limitAmount.data

            category_limit = limit_repo.for_budget_category(budget.budgetId, category_id)

            # Calculate the remaining amount, excluding
            # the old value when replacing an existing limit.
            current_limits = budget.limits_total()

            if category_limit is not None:
                current_limits -= Decimal(
                    str(category_limit.limitAmount)
                )

            available = (
                Decimal(str(budget.totalAmount))
                - current_limits
            )

            if amount > available:
                flash(
                    f"Only EGP {available:.2f} is left "
                    f"for category limits in {period}.",
                    "danger"
                )

                return render_template(
                    "budgets/fr15_category_limits_view.html",
                    form=form,
                    budget=budget
                )

            if category_limit is None:
                category_limit = CategoryBudgetLimit(
                    budgetId=budget.budgetId,
                    categoryId=category_id,
                    limitAmount=amount
                )

                budget_repo.add(category_limit)

            else:
                category_limit.limitAmount = amount

            budget_repo.flush()

            notifications = check_thresholds(
                current_user.userId,
                period
            )

            budget_repo.commit()

            flash(
                "Category limit saved successfully!",
                "success"
            )

            for notification in notifications:
                flash(notification.message, "warning")

            return redirect(
                url_for(
                    "budgets.manage_limits",
                    period=period
                )
            )

        except (SQLAlchemyError, ValueError):
            budget_repo.rollback()

            flash(
                "An error occurred while saving the category limit.",
                "danger"
            )

    return render_template(
        "budgets/fr15_category_limits_view.html",
        form=form,
        budget=budget
    )


# FR-15: Remove a category spending limit
@budgets_bp.route(
    "/<period>/limits/<int:limit_id>/delete",
    methods=["POST"]
)
@login_required
def delete_limit(period, limit_id):

    budget = get_owned_budget(period)

    if period < get_current_period():
        abort(403)

    category_limit = limit_repo.get(limit_id)

    if category_limit is None:
        abort(404)

    if category_limit.budgetId != budget.budgetId:
        abort(403)

    try:
        budget_repo.delete(category_limit)
        budget_repo.flush()

        notifications = check_thresholds(
            current_user.userId,
            period
        )

        budget_repo.commit()

        flash(
            "Category limit removed successfully!",
            "success"
        )

        for notification in notifications:
            flash(notification.message, "warning")

    except SQLAlchemyError:
        budget_repo.rollback()

        flash(
            "An error occurred while removing the category limit.",
            "danger"
        )

    return redirect(
        url_for(
            "budgets.manage_limits",
            period=period
        )
    )
