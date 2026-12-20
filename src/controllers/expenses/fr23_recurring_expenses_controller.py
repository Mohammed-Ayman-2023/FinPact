
"""FR-23 Recurring monthly expenses (CONTROLLER, bonus). Owner: Jumana Mostafa Kamel.

Model: models/recurring_expense_model.py (RecurringExpense), repositories/recurring_repository.py
View:  templates/recurring/fr23_recurring_expenses_view.html, templates/recurring/fr23_add_recurring_expense_view.html
Form:  forms/recurring_expense_forms.py
"""

from datetime import date

from flask import (
    Blueprint,
    abort,
    current_app,
    flash,
    redirect,
    render_template,
    request,
    url_for
)
from flask_login import current_user, login_required
from sqlalchemy.exc import SQLAlchemyError

from repositories import RecurringRepository
from forms.recurring_expense_forms import RecurringExpenseForm
from models.recurring_expense_model import RecurringExpense


recurring_repo = RecurringRepository()

recurring_bp = Blueprint(
    "recurring",
    __name__,
    url_prefix="/expenses/recurring"
)


def get_owned_recurring(recurring_id):
    """Return a recurring expense only if it belongs to current user."""

    item = recurring_repo.get(recurring_id)

    if item is None:
        abort(404)

    if item.userId != current_user.userId:
        abort(403)

    return item


@recurring_bp.before_app_request
def generate_due_recurring_expenses():
    """Generate due expenses when Dashboard or History is opened."""

    if not current_user.is_authenticated:
        return

    if request.endpoint not in ("dashboard.index", "history.index"):
        return

    try:
        RecurringExpense.generate_due(date.today())
        recurring_repo.commit()

    except SQLAlchemyError:
        recurring_repo.rollback()
        current_app.logger.exception(
            "Failed to generate recurring expenses."
        )


@recurring_bp.route("/", methods=["GET"])
@login_required
def index():
    """Display the current user's recurring expenses."""

    items = recurring_repo.list_for_user(current_user.userId)

    return render_template(
        "recurring/fr23_recurring_expenses_view.html",
        items=items
    )


@recurring_bp.route("/add", methods=["GET", "POST"])
@login_required
def add():
    """Create a new recurring expense."""

    form = RecurringExpenseForm()

    if form.validate_on_submit():
        try:
            item = RecurringExpense(
                amount=form.amount.data,
                categoryId=form.categoryId.data,
                description=(
                    (form.description.data or "").strip() or None
                ),
                dayOfMonth=form.dayOfMonth.data,
                startPeriod=form.startPeriod.data,
                lastGeneratedPeriod=None,
                isActive=True,
                userId=current_user.userId
            )

            recurring_repo.add(item)
            recurring_repo.commit()

            flash(
                "Recurring expense created successfully.",
                "success"
            )

            return redirect(url_for("recurring.index"))

        except (SQLAlchemyError, ValueError):
            recurring_repo.rollback()

            flash(
                "Could not create recurring expense.",
                "danger"
            )

    return render_template(
        "recurring/fr23_add_recurring_expense_view.html",
        form=form
    )


@recurring_bp.route(
    "/<int:recurring_id>/pause",
    methods=["POST"]
)
@login_required
def pause(recurring_id):
    """Pause a recurring expense."""

    item = get_owned_recurring(recurring_id)

    item.isActive = False
    recurring_repo.commit()

    flash("Recurring expense paused.", "success")

    return redirect(url_for("recurring.index"))


@recurring_bp.route(
    "/<int:recurring_id>/resume",
    methods=["POST"]
)
@login_required
def resume(recurring_id):
    """Resume a recurring expense."""

    item = get_owned_recurring(recurring_id)

    item.isActive = True
    recurring_repo.commit()

    flash("Recurring expense resumed.", "success")

    return redirect(url_for("recurring.index"))


@recurring_bp.route(
    "/<int:recurring_id>/delete",
    methods=["POST"]
)
@login_required
def delete(recurring_id):
    """Delete the recurrence without deleting generated expenses."""

    item = get_owned_recurring(recurring_id)

    recurring_repo.delete(item)
    recurring_repo.commit()

    flash(
        "Recurring expense deleted. Existing expenses were kept.",
        "success"
    )

    return redirect(url_for("recurring.index"))
