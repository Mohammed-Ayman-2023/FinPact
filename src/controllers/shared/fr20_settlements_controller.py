"""FR-20 Record and confirm settlements (CONTROLLER). Owner: Haneen Abd El-Karim Mohamed.

Model: models/settlement_model.py (Settlement, record_settlement, decide_settlement), repositories/settlement_repository.py
View:  templates/shared/_fr20_settlements_view.html (in the FR-13 detail page)
Form:  forms/shared_expense_forms.py (SettlementForm)
"""
from flask import abort, flash, redirect, url_for
from flask_login import current_user, login_required

from controllers.access_guard import get_member_or_404
from controllers.shared.shared_blueprint import shared_expenses_bp
from forms.shared_expense_forms import SettlementForm
from models.settlement_model import SettlementError, decide_settlement, max_settlement, record_settlement
from models.shared_expense_model import SharedExpense
from repositories import SettlementRepository


def settlement_form_for(bill, nets, names):
    """The 'Settle up' form, only for a participant who owes money and has someone to pay back."""
    my_net = nets.get(current_user.userId)
    creditors = [(uid, names[uid]) for uid, n in nets.items() if n > 0 and uid != current_user.userId]
    if my_net is None or my_net >= 0 or not creditors:
        return None
    settle_form = SettlementForm()
    settle_form.receiver.choices = creditors
    settle_form.amount.data = max_settlement(bill, current_user.userId, creditors[0][0]) or None
    return settle_form


def settlements_newest_first(bill):
    return sorted(bill.settlements, key=lambda s: s.settlementId, reverse=True)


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


