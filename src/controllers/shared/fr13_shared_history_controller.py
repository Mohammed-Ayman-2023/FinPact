"""FR-13 Shared expense history and detail page (CONTROLLER). Owner: Haneen Abd El-Karim Mohamed.

Model: models/shared_expense_model.py (SharedExpense), models/balances_model.py, repositories/shared_expense_repository.py
View:  templates/shared/fr13_shared_history_view.html, templates/shared/fr13_shared_expense_detail_view.html
The detail page also shows the FR-10, FR-12, FR-20, FR-24 and FR-25 sections.
"""
from datetime import datetime

from flask import render_template, request
from flask_login import current_user, login_required

from controllers.access_guard import get_member_or_404
from controllers.shared.fr12_payments_controller import payment_form_for
from controllers.shared.shared_blueprint import ActionForm, shared_expenses_bp
from forms.shared_expense_forms import SettlementForm
from models import balances_model as balances
from models.payment_reminder import REMINDER_COOLDOWN
from models.settlement_model import max_settlement
from models.shared_expense_model import SharedExpense
from repositories import ActivityRepository, ReminderRepository, SharedExpenseRepository


# --------------------------------------------------------------------------- list / create
@shared_expenses_bp.route("/")
@login_required
def index():
    """FR-13: my shared expenses, newest first, with an optional Open / Settled filter."""
    status_filter = request.args.get("status")
    if status_filter not in ("Open", "Settled"):
        status_filter = None
    rows = []
    for b in SharedExpenseRepository().for_user(current_user.userId):
        status = balances.status(b)
        if status_filter and status != status_filter:
            continue
        rows.append((b, status, balances.net_balances(b).get(current_user.userId), b.share_of(current_user.userId)))
    return render_template("shared/fr13_shared_history_view.html", rows=rows, status_filter=status_filter)


# --------------------------------------------------------------------------- detail / edit
@shared_expenses_bp.route("/<int:shared_id>")
@login_required
def detail(shared_id):
    bill = get_member_or_404(SharedExpense, shared_id)  # CR-2
    nets = balances.net_balances(bill)
    names = {p.userId: p.user.name for p in bill.participants}
    pay_form = payment_form_for(bill)  # FR-12
    settle_form = None
    my_net = nets.get(current_user.userId)
    creditors = [(uid, names[uid]) for uid, n in nets.items() if n > 0 and uid != current_user.userId]
    if my_net is not None and my_net < 0 and creditors:
        settle_form = SettlementForm()
        settle_form.receiver.choices = creditors
        settle_form.amount.data = max_settlement(bill, current_user.userId, creditors[0][0]) or None
    settlements = sorted(bill.settlements, key=lambda s: s.settlementId, reverse=True)
    # FR-24: a creditor sees the debtors and whether each can be reminded now (24-hour rule).
    debtors = []
    if my_net is not None and my_net > 0:
        last_sent = {}
        for r in ReminderRepository().sent_for_bill(bill.sharedExpenseId):
            last_sent.setdefault(r.toUserId, r.createdAt)
        now = datetime.now()
        for uid, n in nets.items():
            if n < 0:
                sent = last_sent.get(uid)
                debtors.append({"userId": uid, "name": names[uid], "owes": -n, "last_sent": sent,
                                "can_remind": sent is None or now - sent >= REMINDER_COOLDOWN})
    activity = ActivityRepository().for_bill(bill.sharedExpenseId)  # FR-25, newest first
    return render_template("shared/fr13_shared_expense_detail_view.html", bill=bill, nets=nets, names=names,
                           settle_form=settle_form, settlements=settlements, debtors=debtors,
                           activity=activity, action_form=ActionForm(),
                           owes=balances.who_owes_whom(nets), status=balances.status(bill),
                           pay_form=pay_form, can_edit=bill.can_edit(current_user.userId))


