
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

from src.extensions import db
from src.models import Category, PersonalExpense
from src.forms.expense_forms import (
    PersonalExpenseForm,
    DeleteExpenseForm
)


expenses_bp = Blueprint(
    "expenses",
    __name__,
    url_prefix="/expenses"
)


def load_category_choices(form):
    """Load the fixed expense categories into the form."""

    categories = Category.query.order_by(
        Category.categoryId
    ).all()

    form.categoryId.choices = [
        (category.categoryId, category.name)
        for category in categories
    ]


def get_owned_expense(expense_id):
    """Return an expense only if it belongs to the current user."""

    expense = PersonalExpense.query.get_or_404(expense_id)

    if expense.userId != current_user.userId:
        abort(403)

    return expense


def create_personal_expense(data, user_id):
    """Create and save a personal expense."""

    expense = PersonalExpense(
        amount=data["amount"],
        date=data["date"],
        description=(data.get("description") or "").strip() or None,
        userId=user_id,
        categoryId=data["categoryId"]
    )

    try:
        db.session.add(expense)
        db.session.commit()
        return expense

    except SQLAlchemyError:
        db.session.rollback()
        raise


# FR-07: Get the fixed expense categories
@expenses_bp.route("/categories", methods=["GET"])
def get_categories():

    categories = Category.query.order_by(
        Category.categoryId
    ).all()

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
            create_personal_expense(
                {
                    "amount": form.amount.data,
                    "date": form.date.data,
                    "description": form.description.data,
                    "categoryId": form.categoryId.data
                },
                current_user.userId
            )

            flash("Expense added successfully!", "success")
            return redirect(url_for("expenses.add_expense"))

        except SQLAlchemyError:
            flash(
                "An error occurred while saving the expense.",
                "danger"
            )

    return render_template(
        "expenses/add.html",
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
            expense.amount = form.amount.data
            expense.date = form.date.data
            expense.description = (
                form.description.data or ""
            ).strip() or None
            expense.categoryId = form.categoryId.data

            db.session.commit()

            flash("Expense updated successfully!", "success")
            return redirect(url_for("expenses.add_expense"))

        except SQLAlchemyError:
            db.session.rollback()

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
        db.session.delete(expense)
        db.session.commit()

        flash("Expense deleted successfully!", "success")

    except SQLAlchemyError:
        db.session.rollback()

        flash(
            "An error occurred while deleting the expense.",
            "danger"
        )

    return redirect(url_for("expenses.add_expense"))
