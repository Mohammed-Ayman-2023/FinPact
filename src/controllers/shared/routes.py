"""Shared-expense routes (FR-24, FR-25). Owner: Haneen Abd El-Karim Mohamed."""
from flask import abort, flash, redirect, url_for
from flask_login import current_user, login_required

from controllers.access_guard import get_member_or_404
from controllers.shared.shared_blueprint import ActionForm, shared_expenses_bp
from models.shared_expense_model import SharedExpense
from models.payment_reminder_model import ReminderError, send_reminder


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
