"""Shared-expense routes (FR-09, FR-10, FR-11, FR-12). Owner: Haneen Abd El-Karim Mohamed."""
from decimal import Decimal, InvalidOperation

from flask import Blueprint, abort, flash, jsonify, redirect, render_template, request, url_for
from flask_login import current_user, login_required

from controllers.access_guard import get_member_or_404
from forms.shared_expense_forms import PaymentForm, SettlementForm, SharedExpenseForm
from models import balances
from models.settlement import Settlement, SettlementError, decide_settlement, max_settlement, record_settlement
from models.shared_expense import SharedExpense, SharedExpenseError
from repositories import SettlementRepository, SharedExpenseRepository, UserRepository

shared_expenses_bp = Blueprint("shared_expenses", __name__, url_prefix="/shared")


# --------------------------------------------------------------------------- helpers
def _read_participants():
    """Participant ids sent by the form. Every id is checked against the users table."""
    users, seen = [], set()
    for raw in request.form.getlist("participant_ids"):
        try:
            uid = int(raw)
        except ValueError:
            continue
        if uid in seen or uid == current_user.userId:
            continue
        user = UserRepository().get(uid)
        if user is not None:
            users.append(user)
            seen.add(uid)
    return users


def _read_custom_shares(user_ids):
    shares = {}
    for uid in user_ids:
        raw = (request.form.get(f"share_{uid}") or "").strip()
        try:
            shares[uid] = Decimal(raw) if raw else None
        except InvalidOperation:
            shares[uid] = None
    return shares


def _read_payer():
    try:
        return int(request.form.get("paid_by") or 0) or None
    except ValueError:
        return None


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
    return render_template("shared/list.html", rows=rows, status_filter=status_filter)


@shared_expenses_bp.route("/new", methods=["GET", "POST"])
@login_required
def create():
    form = SharedExpenseForm()
    others = _read_participants() if request.method == "POST" else []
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
    return render_template("shared/form.html", form=form, title="New shared expense", others=others,
                           custom=_read_custom_shares([current_user.userId] + [u.userId for u in others])
                           if request.method == "POST" else {},
                           paid_by=_read_payer(), editing=False)


@shared_expenses_bp.route("/lookup", methods=["POST"])
@login_required
def lookup():
    """FR-10: exact email match. Only the matched user's name is returned, never a list."""
    email = (request.get_json(silent=True) or {}).get("email") or request.form.get("email", "")
    user = UserRepository().find_by_email(email)
    if user is None:
        return jsonify(found=False, message="No FinPact account uses this email.")
    if user.userId == current_user.userId:
        return jsonify(found=False, message="You are added automatically as the creator.")
    return jsonify(found=True, userId=user.userId, name=user.name)


# --------------------------------------------------------------------------- detail / edit
@shared_expenses_bp.route("/<int:shared_id>")
@login_required
def detail(shared_id):
    bill = get_member_or_404(SharedExpense, shared_id)  # CR-2
    nets = balances.net_balances(bill)
    names = {p.userId: p.user.name for p in bill.participants}
    pay_form = PaymentForm()
    pay_form.payer.choices = [(p.userId, p.user.name) for p in bill.participants]
    pay_form.payer.data = current_user.userId
    pay_form.amount.data = bill.remaining_to_pay if bill.remaining_to_pay > 0 else None
    settle_form = None
    my_net = nets.get(current_user.userId)
    creditors = [(uid, names[uid]) for uid, n in nets.items() if n > 0 and uid != current_user.userId]
    if my_net is not None and my_net < 0 and creditors:
        settle_form = SettlementForm()
        settle_form.receiver.choices = creditors
        settle_form.amount.data = max_settlement(bill, current_user.userId, creditors[0][0]) or None
    settlements = sorted(bill.settlements, key=lambda s: s.settlementId, reverse=True)
    return render_template("shared/detail.html", bill=bill, nets=nets, names=names,
                           settle_form=settle_form, settlements=settlements,
                           owes=balances.who_owes_whom(nets), status=balances.status(bill),
                           pay_form=pay_form, can_edit=bill.can_edit(current_user.userId))


@shared_expenses_bp.route("/<int:shared_id>/edit", methods=["GET", "POST"])
@login_required
def edit(shared_id):
    bill = get_member_or_404(SharedExpense, shared_id)
    if not bill.can_edit(current_user.userId):
        abort(403)  # FR-09: only the creator, until a settlement is confirmed
    form = SharedExpenseForm(obj=bill)
    current_shares = {p.userId: p.shareAmount for p in bill.participants}
    if not form.is_submitted():
        from models.split import equal_split
        form.split_mode.data = ("equal" if current_shares == equal_split(bill.totalAmount, bill.participant_ids,
                                                                         bill.creatorId) else "custom")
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
    return render_template("shared/form.html", form=form, title="Edit shared expense", bill=bill,
                           others=[p.user for p in bill.participants if p.userId != bill.creatorId],
                           custom=custom, paid_by=None, editing=True)


# --------------------------------------------------------------------------- participants (FR-10)
@shared_expenses_bp.route("/<int:shared_id>/participants", methods=["POST"])
@login_required
def add_participant(shared_id):
    bill = get_member_or_404(SharedExpense, shared_id)
    user = UserRepository().find_by_email(request.form.get("email", ""))
    if user is None:
        flash("No FinPact account uses this email.", "danger")
    else:
        try:
            bill.add_participant(current_user.userId, user)
            flash(f"{user.name} was added. Shares were recalculated equally.", "success")
        except PermissionError:
            abort(403)
        except SharedExpenseError as e:
            flash(str(e), "danger")
    return redirect(url_for("shared_expenses.detail", shared_id=shared_id))


@shared_expenses_bp.route("/<int:shared_id>/participants/<int:user_id>/remove", methods=["POST"])
@login_required
def remove_participant(shared_id, user_id):
    bill = get_member_or_404(SharedExpense, shared_id)
    try:
        bill.remove_participant(current_user.userId, user_id)
        flash("Participant removed. Shares were recalculated equally.", "success")
    except PermissionError:
        abort(403)
    except SharedExpenseError as e:
        flash(str(e), "danger")
    return redirect(url_for("shared_expenses.detail", shared_id=shared_id))


# --------------------------------------------------------------------------- payments (FR-12)
@shared_expenses_bp.route("/<int:shared_id>/payments", methods=["POST"])
@login_required
def add_payment(shared_id):
    bill = get_member_or_404(SharedExpense, shared_id)
    form = PaymentForm()
    form.payer.choices = [(p.userId, p.user.name) for p in bill.participants]
    if form.validate_on_submit():
        try:
            bill.add_payment(current_user.userId, form.payer.data, form.amount.data,
                             form.paymentDate.data, form.description.data)
            flash("Payment recorded", "success")
        except SharedExpenseError as e:
            flash(str(e), "danger")
    else:
        for field_errors in form.errors.values():
            for message in field_errors:
                flash(message, "danger")
    return redirect(url_for("shared_expenses.detail", shared_id=shared_id))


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
