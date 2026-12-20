
"""Personal-expense routes (FR-03, FR-04, FR-05, FR-07). Owner: Jumana Mostafa Kamel."""

from flask import (
    Blueprint,
    jsonify,
    render_template,
    redirect,
    url_for,
    flash,
    abort
)

from flask_login import login_required, current_user
from sqlalchemy.exc import SQLAlchemyError

from repositories import ExpenseRepository
from models import PersonalExpense
from repositories import CategoryRepository
from forms.expense_forms import (
    PersonalExpenseForm,
    DeleteExpenseForm,
    category_choices
)
from models.budget_warnings import check_thresholds


expenses_bp = Blueprint(
    "expenses",
    __name__,
    url_prefix="/expenses"
)


def load_category_choices(form):
    """Load the fixed expense categories into the form."""

    form.categoryId.choices = category_choices()


expense_repo = ExpenseRepository()


def get_owned_expense(expense_id):
    """Return an expense only if it belongs to the current user."""

    expense = expense_repo.get(expense_id)

    if expense is None:
        abort(404)

    if expense.userId != current_user.userId:
        abort(403)

    return expense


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


def refresh_budget_warnings(user_id, *periods):
    """Check budget thresholds for the affected months."""

    affected_periods = set(periods)

    new_notifications = []

    for period in affected_periods:
        new_notifications.extend(
            check_thresholds(user_id, period)
        )

    return new_notifications


def flash_budget_notifications(notifications):
    """Inform the user when new budget warnings are generated."""

    for notification in notifications:
        flash(notification.message, "warning")


# FR-07: Get the fixed expense categories
@expenses_bp.route("/categories", methods=["GET"])
@login_required
def get_categories():

    categories = CategoryRepository().all_ordered()

    return jsonify([
        category.to_dict()
        for category in categories
    ]), 200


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
        "expenses/edit.html",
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
