"""FR-10 Add and remove participants by email (CONTROLLER). Owner: Haneen Abd El-Karim Mohamed.

Model: models/shared_expense_model.py (SharedExpenseParticipant), repositories/user_repository.py
View:  templates/shared/_fr10_participant_picker_view.html (create form), templates/shared/_fr10_participants_view.html
"""
from flask import abort, flash, jsonify, redirect, request, url_for
from flask_login import current_user, login_required

from controllers.access_guard import get_member_or_404
from controllers.shared.shared_blueprint import shared_expenses_bp
from models.shared_expense_model import SharedExpense, SharedExpenseError
from repositories import UserRepository


# --------------------------------------------------------------------------- helpers
def read_participants():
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


