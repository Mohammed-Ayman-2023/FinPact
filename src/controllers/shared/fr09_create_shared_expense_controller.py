"""FR-09 Create or edit a shared expense (CONTROLLER). Owner: Haneen Abd El-Karim Mohamed.

Model: models/shared_expense_model.py (SharedExpense), repositories/shared_expense_repository.py
View:  templates/shared/fr09_shared_expense_form_view.html
Form:  forms/shared_expense_forms.py (SharedExpenseForm)
"""
from flask import abort, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required

from controllers.access_guard import get_member_or_404
from controllers.shared.fr10_participants_controller import read_participants
from controllers.shared.routes import _read_custom_shares, _read_payer
from controllers.shared.shared_blueprint import shared_expenses_bp
from forms.shared_expense_forms import SharedExpenseForm
from models.shared_expense_model import SharedExpense, SharedExpenseError
from patterns.split_strategy import get_split_strategy


@shared_expenses_bp.route("/new", methods=["GET", "POST"])
@login_required
def create():
    form = SharedExpenseForm()
    others = read_participants() if request.method == "POST" else []
    if form.validate_on_submit():
        user_ids = [current_user.userId] + [u.userId for u in others]
        try:
            bill = SharedExpense.create_with_participants(
                creator_id=current_user.userId, title=form.title.data, total=form.totalAmount.data,
                date=form.date.data, description=form.description.data,
                participant_ids=[u.userId for u in others], split_mode=form.split_mode.data,
                custom_shares=_read_custom_shares(user_ids), payer_id=_read_payer())
        except SharedExpenseError as e:
            flash(str(e), "danger")
        else:
            flash("Shared expense created", "success")
            return redirect(url_for("shared_expenses.detail", shared_id=bill.sharedExpenseId))
    return render_template("shared/fr09_shared_expense_form_view.html", form=form, title="New shared expense", others=others,
                           custom=_read_custom_shares([current_user.userId] + [u.userId for u in others])
                           if request.method == "POST" else {},
                           paid_by=_read_payer(), editing=False)


@shared_expenses_bp.route("/<int:shared_id>/edit", methods=["GET", "POST"])
@login_required
def edit(shared_id):
    bill = get_member_or_404(SharedExpense, shared_id)
    if not bill.can_edit(current_user.userId):
        abort(403)  # FR-09: only the creator, until a settlement is confirmed
    form = SharedExpenseForm(obj=bill)
    current_shares = {p.userId: p.shareAmount for p in bill.participants}
    if not form.is_submitted():
        equal = get_split_strategy("equal").split(bill.totalAmount, bill.participant_ids, bill.creatorId)
        form.split_mode.data = "equal" if current_shares == equal else "custom"
    if form.validate_on_submit():
        try:
            bill.update_details(current_user.userId, form.title.data, form.totalAmount.data, form.date.data,
                                form.description.data, form.split_mode.data,
                                _read_custom_shares(bill.participant_ids))
        except SharedExpenseError as e:
            flash(str(e), "danger")
        else:
            flash("Shared expense updated", "success")
            return redirect(url_for("shared_expenses.detail", shared_id=shared_id))
    custom = _read_custom_shares(bill.participant_ids) if request.method == "POST" else current_shares
    return render_template("shared/fr09_shared_expense_form_view.html", form=form, title="Edit shared expense", bill=bill,
                           others=[p.user for p in bill.participants if p.userId != bill.creatorId],
                           custom=custom, paid_by=None, editing=True)


