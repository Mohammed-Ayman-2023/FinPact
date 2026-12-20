"""FR-13 Shared expense history and detail page (CONTROLLER). Owner: Haneen Abd El-Karim Mohamed.

Model: models/shared_expense_model.py (SharedExpense), models/balances_model.py, repositories/shared_expense_repository.py
View:  templates/shared/fr13_shared_history_view.html, templates/shared/fr13_shared_expense_detail_view.html
The detail page also shows the FR-10, FR-12, FR-20, FR-24 and FR-25 sections.
"""
from flask import render_template, request
from flask_login import current_user, login_required

from controllers.access_guard import get_member_or_404
from controllers.shared.fr12_payments_controller import payment_form_for
from controllers.shared.fr20_settlements_controller import settlement_form_for, settlements_newest_first
from controllers.shared.fr24_settlement_reminders_controller import debtors_for
from controllers.shared.fr25_activity_log_controller import activity_for
from controllers.shared.shared_blueprint import ActionForm, shared_expenses_bp
from models import balances_model as balances
from models.shared_expense_model import SharedExpense
from repositories import SharedExpenseRepository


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
    settle_form = settlement_form_for(bill, nets, names)  # FR-20
    settlements = settlements_newest_first(bill)
    debtors = debtors_for(bill, nets, names)  # FR-24
    activity = activity_for(bill)  # FR-25, newest first
    return render_template("shared/fr13_shared_expense_detail_view.html", bill=bill, nets=nets, names=names,
                           settle_form=settle_form, settlements=settlements, debtors=debtors,
                           activity=activity, action_form=ActionForm(),
                           owes=balances.who_owes_whom(nets), status=balances.status(bill),
                           pay_form=pay_form, can_edit=bill.can_edit(current_user.userId))


