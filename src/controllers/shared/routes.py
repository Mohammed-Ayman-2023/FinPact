"""Shared-expense routes (FR-20, FR-24, FR-25). Owner: Haneen Abd El-Karim Mohamed."""
from flask import abort, flash, redirect, url_for
from flask_login import current_user, login_required

from controllers.access_guard import get_member_or_404
from controllers.shared.shared_blueprint import ActionForm, shared_expenses_bp
from forms.shared_expense_forms import SettlementForm
from models.settlement_model import SettlementError, decide_settlement, record_settlement
from models.shared_expense_model import SharedExpense
from models.payment_reminder import ReminderError, send_reminder
from repositories import SettlementRepository


# --------------------------------------------------------------------------- settlements (FR-20)
@shared_expenses_bp.route("/<int:shared_id>/settlements", methods=["POST"])
@login_required
def add_settlement(shared_id):
    bill = get_member_or_404(SharedExpense, shared_id)
    form = SettlementForm()
    form.receiver.choices = [(p.userId, p.user.name) for p in bill.participants]
    if form.validate_on_submit():
        try:
            record_settlement(bill, current_user.userId, form.receiver.data, form.amount.data)
            flash("Settlement recorded. It is pending until the receiver confirms it.", "success")
        except SettlementError as e:
            flash(str(e), "danger")
    else:
        for errors in form.errors.values():
            for message in errors:
                flash(message, "danger")
    return redirect(url_for("shared_expenses.detail", shared_id=shared_id))


@shared_expenses_bp.route("/<int:shared_id>/settlements/<int:settlement_id>/<action>", methods=["POST"])
@login_required
def decide(shared_id, settlement_id, action):
    bill = get_member_or_404(SharedExpense, shared_id)
    settlement = SettlementRepository().get(settlement_id)
    if settlement is None or settlement.sharedExpenseId != bill.sharedExpenseId or action not in ("confirm", "reject"):
        abort(404)
    try:
        decide_settlement(settlement, current_user.userId, accept=(action == "confirm"))
        flash("Settlement confirmed" if action == "confirm" else "Settlement rejected", "success")
    except PermissionError:
        abort(403)
    except SettlementError as e:
        flash(str(e), "danger")
    return redirect(url_for("shared_expenses.detail", shared_id=shared_id))


# --------------------------------------------------------------------------- FR-24 reminders (bonus)
@shared_expenses_bp.route("/<int:shared_id>/remind/<int:user_id>", methods=["POST"])
@login_required
def remind(shared_id, user_id):
    """A creditor sends a debtor of the same expense an in-app reminder (max one per 24 hours)."""
    bill = get_member_or_404(SharedExpense, shared_id)
    if not ActionForm().validate_on_submit():
        abort(400)
    try:
        reminder = send_reminder(bill, current_user.userId, user_id)
    except PermissionError:
        abort(403)
    except ReminderError as e:
        flash(str(e), "warning")
    else:
        flash(f"Reminder sent to {reminder.receiver.name} for {reminder.amount:,.2f} EGP.", "success")
    return redirect(url_for("shared_expenses.detail", shared_id=shared_id) + "#reminders")
