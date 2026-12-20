"""Settlement (FR-20, Phase 5). Owner: Haneen Abd El-Karim Mohamed.

A debtor records a repayment (Pending); the receiver confirms or rejects it.
Only confirmed settlements change balances (FR-12 formula) and they lock editing (FR-09).
FinPact only records settlements: no money is moved.
"""
from datetime import datetime
from decimal import Decimal

from extensions import db


class Settlement(db.Model):
    __tablename__ = "settlements"

    settlementId = db.Column(db.Integer, primary_key=True)
    amount = db.Column(db.Numeric(12, 2), nullable=False)
    settlementDate = db.Column(db.DateTime, nullable=False, server_default=db.func.now())
    status = db.Column(db.Enum("Pending", "Confirmed", "Rejected", name="settlement_status"),
                       nullable=False, default="Pending")
    sharedExpenseId = db.Column(db.Integer, db.ForeignKey("shared_expenses.sharedExpenseId"), nullable=False)
    payerId = db.Column(db.Integer, db.ForeignKey("users.userId"), nullable=False)
    receiverId = db.Column(db.Integer, db.ForeignKey("users.userId"), nullable=False)

    payer = db.relationship("User", foreign_keys=[payerId])
    receiver = db.relationship("User", foreign_keys=[receiverId])
    sharedExpense = db.relationship("SharedExpense", viewonly=True)


# ----------------------------------------------------------------- FR-20 rules
class SettlementError(ValueError):
    """A settlement rule was broken; the message is shown to the user."""


def _name(expense, user_id):
    user = next((p.user for p in expense.participants if p.userId == user_id), None)
    return user.name if user else f"user #{user_id}"


def _pending_total(expense, user_id, field):
    return sum((s.amount for s in expense.settlements
                if s.status == "Pending" and getattr(s, field) == user_id), Decimal("0.00"))


def max_settlement(expense, payer_id, receiver_id):
    """Largest amount payer can still settle with receiver: min(debt, credit), minus pending settlements."""
    from models.balances_model import net_balances

    nets = net_balances(expense)
    debt = -nets.get(payer_id, Decimal("0")) - _pending_total(expense, payer_id, "payerId")
    credit = nets.get(receiver_id, Decimal("0")) - _pending_total(expense, receiver_id, "receiverId")
    return max(min(debt, credit), Decimal("0.00"))


def record_settlement(expense, payer_id, receiver_id, amount):
    """FR-20: a debtor records a repayment to a creditor of the same expense. Saved as Pending."""
    from models.balances_model import net_balances

    amount = Decimal(str(amount)).quantize(Decimal("0.01"))
    nets = net_balances(expense)
    if payer_id == receiver_id:
        raise SettlementError("You cannot settle with yourself.")
    if nets.get(payer_id, Decimal("0")) >= 0:
        raise SettlementError("Only a participant who owes money can record a settlement.")
    if nets.get(receiver_id, Decimal("0")) <= 0:
        raise SettlementError("The receiver must be a participant who is owed money.")
    if amount <= 0:
        raise SettlementError("Amount must be greater than 0.")
    limit = max_settlement(expense, payer_id, receiver_id)
    if amount > limit:
        raise SettlementError(f"You can settle at most {limit:,.2f} EGP with this person.")
    try:
        settlement = Settlement(amount=amount, status="Pending", sharedExpenseId=expense.sharedExpenseId,
                                payerId=payer_id, receiverId=receiver_id, settlementDate=datetime.now())
        db.session.add(settlement)
        from models.shared_activity_model import log as log_activity
        log_activity(expense, payer_id, "settlement_recorded", f"{amount:,.2f} EGP to {_name(expense, receiver_id)}")
        db.session.commit()
        return settlement
    except Exception:
        db.session.rollback()
        raise


def decide_settlement(settlement, user_id, accept):
    """FR-20: only the receiver confirms or rejects, and only while Pending."""
    if settlement.receiverId != user_id:
        raise PermissionError("Only the receiver can confirm or reject this settlement.")
    if settlement.status != "Pending":
        raise SettlementError("This settlement has already been decided.")
    try:
        settlement.status = "Confirmed" if accept else "Rejected"
        from models.shared_activity_model import log as log_activity
        log_activity(settlement.sharedExpense, user_id, "settlement_confirmed" if accept else "settlement_rejected",
                     f"{settlement.amount:,.2f} EGP from {_name(settlement.sharedExpense, settlement.payerId)}")
        db.session.commit()
    except Exception:
        db.session.rollback()
        raise
