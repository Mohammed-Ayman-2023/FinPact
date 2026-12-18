
"""Recurring monthly expense routes (FR-23)."""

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

from extensions import db
from forms.recurring_expense_forms import RecurringExpenseForm
from models.recurring_expense import RecurringExpense


recurring_bp = Blueprint(
    "recurring",
    __name__,
    url_prefix="/expenses/recurring"
)


def get_owned_recurring(recurring_id):
    """Return a recurring expense only if it belongs to current user."""

    item = db.get_or_404(RecurringExpense, recurring_id)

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
        db.session.commit()

    except SQLAlchemyError:
        db.session.rollback()
        current_app.logger.exception(
            "Failed to generate recurring expenses."
        )


@recurring_bp.route("/", methods=["GET"])
@login_required
def index():
    """Display the current user's recurring expenses."""

    items = db.session.scalars(
        db.select(RecurringExpense)
        .where(
            RecurringExpense.userId == current_user.userId
        )
        .order_by(
            RecurringExpense.isActive.desc(),
            RecurringExpense.recurringId.desc()
        )
    ).all()

    return render_template(
        "recurring/index.html",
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

            db.session.add(item)
            db.session.commit()

            flash(
                "Recurring expense created successfully.",
                "success"
            )

            return redirect(url_for("recurring.index"))

        except (SQLAlchemyError, ValueError):
            db.session.rollback()

            flash(
                "Could not create recurring expense.",
                "danger"
            )

    return render_template(
        "recurring/add.html",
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
    db.session.commit()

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
    db.session.commit()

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

    db.session.delete(item)
    db.session.commit()

    flash(
        "Recurring expense deleted. Existing expenses were kept.",
        "success"
    )

    return redirect(url_for("recurring.index"))
