"""FR-24 Settlement reminders (CONTROLLER, bonus). Owner: Haneen Abd El-Karim Mohamed.

Model: models/payment_reminder_model.py (PaymentReminder, send_reminder), repositories/reminder_repository.py
View:  templates/shared/_fr24_settlement_reminders_view.html (in the FR-13 detail page),
       templates/notifications/_fr24_payment_reminders_view.html (in the FR-17 notifications page)
"""
from datetime import datetime

from flask import abort, flash, redirect, url_for
from flask_login import current_user, login_required
from sqlalchemy.exc import SQLAlchemyError

from controllers.access_guard import get_member_or_404
from controllers.budgets.fr17_budget_warnings_controller import NotificationActionForm, notifications_bp, reminder_repo
from controllers.shared.shared_blueprint import ActionForm, shared_expenses_bp
from models.payment_reminder_model import REMINDER_COOLDOWN, ReminderError, send_reminder
from models.shared_expense_model import SharedExpense
from repositories import ReminderRepository


def debtors_for(bill, nets, names):
    """A creditor sees the debtors and whether each can be reminded now (24-hour rule). Others see nobody."""
    my_net = nets.get(current_user.userId)
    if my_net is None or my_net <= 0:
        return []
    last_sent = {}
    for r in ReminderRepository().sent_for_bill(bill.sharedExpenseId):
        last_sent.setdefault(r.toUserId, r.createdAt)
    now = datetime.now()
    debtors = []
    for uid, n in nets.items():
        if n < 0:
            sent = last_sent.get(uid)
            debtors.append({"userId": uid, "name": names[uid], "owes": -n, "last_sent": sent,
                            "can_remind": sent is None or now - sent >= REMINDER_COOLDOWN})
    return debtors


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


# Mark one received payment reminder as read (route on the notifications Blueprint)
@notifications_bp.route("/reminders/<int:reminder_id>/read", methods=["POST"])
@login_required
def mark_reminder_read(reminder_id):
    if not NotificationActionForm().validate_on_submit():
        abort(400)
    reminder = reminder_repo.get(reminder_id)
    if reminder is None:
        abort(404)
    if reminder.toUserId != current_user.userId:
        abort(403)
    try:
        reminder.isRead = True
        reminder_repo.commit()
        flash("Reminder marked as read.", "success")
    except SQLAlchemyError:
        reminder_repo.rollback()
        flash("An error occurred while updating the reminder.", "danger")
    return redirect(url_for("notifications.index"))
