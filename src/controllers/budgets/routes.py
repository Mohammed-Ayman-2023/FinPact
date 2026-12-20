
"""Budget routes (FR-14, FR-15, FR-16)."""

from datetime import date
from decimal import Decimal

from flask import (
    Blueprint,
    render_template,
    redirect,
    url_for,
    flash,
    abort,
    request
)
from flask_login import login_required, current_user
from sqlalchemy.exc import SQLAlchemyError

from extensions import db

from models.budget import Budget
from models.budget_monitor import BudgetMonitor
from models.category_budget_limit import CategoryBudgetLimit
from models.budget_warnings import check_thresholds

from forms.budget_forms import BudgetForm, LimitForm


budgets_bp = Blueprint(
    "budgets",
    __name__,
    url_prefix="/budgets"
)


def get_current_period():
    """Return the current month in YYYY-MM format."""
    return date.today().strftime("%Y-%m")


def get_owned_budget(period):
    """Return a budget only if it belongs to the current user."""

    budget = Budget.for_user_period(
        current_user.userId,
        period
    )

    if budget is None:
        abort(404)

    return budget


# FR-16: Display budget usage
@budgets_bp.route("/", methods=["GET"])
@login_required
def index():

    period = request.args.get(
        "period",
        get_current_period()
    )

    # Validate the requested period.
    try:
        if not isinstance(period, str) or len(period) != 7:
            raise ValueError

        parsed_period = date(
            int(period[:4]),
            int(period[5:7]),
            1
        )

        if parsed_period.strftime("%Y-%m") != period:
            raise ValueError

    except (ValueError, TypeError, IndexError):
        abort(400)

    usage = BudgetMonitor.usage(
        current_user.userId,
        period
    )

    return render_template(
        "budgets/index.html",
        usage=usage,
        period=period
    )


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
            budget = Budget.for_user_period(
                current_user.userId,
                period
            )

            # Check whether the user already has a budget.
            if budget is not None:

                if form.confirm_update.data != "yes":
                    return render_template(
                        "budgets/set.html",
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

                db.session.add(budget)

            else:
                budget.totalAmount = total_amount

            # Ensure category limits do not exceed the new budget.
            limits_total = budget.limits_total()

            if total_amount < limits_total:
                db.session.rollback()

                flash(
                    f"Monthly budget cannot be lower than the "
                    f"total category limits (EGP {limits_total:.2f}).",
                    "danger"
                )

                return render_template(
                    "budgets/set.html",
                    form=form
                )

            # Generate warnings within the same transaction.
            db.session.flush()

            notifications = check_thresholds(
                current_user.userId,
                period
            )

            db.session.commit()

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
            db.session.rollback()

            flash(
                "An error occurred while saving the budget.",
                "danger"
            )

    return render_template(
        "budgets/set.html",
        form=form
    )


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

            category_limit = db.session.scalar(
                db.select(CategoryBudgetLimit).where(
                    CategoryBudgetLimit.budgetId == budget.budgetId,
                    CategoryBudgetLimit.categoryId == category_id
                )
            )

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
                    "budgets/limits.html",
                    form=form,
                    budget=budget
                )

            if category_limit is None:
                category_limit = CategoryBudgetLimit(
                    budgetId=budget.budgetId,
                    categoryId=category_id,
                    limitAmount=amount
                )

                db.session.add(category_limit)

            else:
                category_limit.limitAmount = amount

            db.session.flush()

            notifications = check_thresholds(
                current_user.userId,
                period
            )

            db.session.commit()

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
            db.session.rollback()

            flash(
                "An error occurred while saving the category limit.",
                "danger"
            )

    return render_template(
        "budgets/limits.html",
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

    category_limit = db.get_or_404(
        CategoryBudgetLimit,
        limit_id
    )

    if category_limit.budgetId != budget.budgetId:
        abort(403)

    try:
        db.session.delete(category_limit)
        db.session.flush()

        notifications = check_thresholds(
            current_user.userId,
            period
        )

        db.session.commit()

        flash(
            "Category limit removed successfully!",
            "success"
        )

        for notification in notifications:
            flash(notification.message, "warning")

    except SQLAlchemyError:
        db.session.rollback()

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
