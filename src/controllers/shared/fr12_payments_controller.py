"""FR-12 Record payments and show who owes whom (CONTROLLER). Owner: Haneen Abd El-Karim Mohamed.

Model: models/payment_model.py (PaymentRecord), models/balances_model.py (net balances, who owes whom)
View:  templates/shared/_fr12_record_payment_view.html, _fr12_who_owes_whom_view.html, _fr12_payments_list_view.html,
       _fr12_paid_by_view.html (create form)
Form:  forms/shared_expense_forms.py (PaymentForm)
"""
from flask import flash, redirect, request, url_for
from flask_login import current_user, login_required

from controllers.access_guard import get_member_or_404
from controllers.shared.shared_blueprint import shared_expenses_bp
from forms.shared_expense_forms import PaymentForm
from models.shared_expense_model import SharedExpense, SharedExpenseError


def read_payer():
    """The optional 'paid by' user id from the create form (FR-09 + FR-12)."""
    try:
        return int(request.form.get("paid_by") or 0) or None
    except ValueError:
        return None


def payment_form_for(bill):
    """The 'Record a payment' form for the detail page: any participant can pay, the amount left is suggested."""
    pay_form = PaymentForm()
    pay_form.payer.choices = [(p.userId, p.user.name) for p in bill.participants]
    pay_form.payer.data = current_user.userId
    pay_form.amount.data = bill.remaining_to_pay if bill.remaining_to_pay > 0 else None
    return pay_form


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


