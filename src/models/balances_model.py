"""Balances: who owes whom (FR-12). Owner: Haneen Abd El-Karim Mohamed.

net = paid - share + confirmed settlements sent - confirmed settlements received
A positive net means the person is owed money; a negative net means they owe money.
"""
from decimal import Decimal

from models.shared_expense_model import SharedExpense

ZERO = Decimal("0.00")


def _confirmed(expense, user_id, field):
    return sum((s.amount for s in expense.settlements
                if s.status == "Confirmed" and getattr(s, field) == user_id), ZERO)


def net_balances(expense):
    """{user_id: net} for every participant of one shared expense."""
    nets = {}
    for p in expense.participants:
        paid = sum((pay.amount for pay in expense.payments if pay.payerId == p.userId), ZERO)
        sent = _confirmed(expense, p.userId, "payerId")       # Phase 5 (FR-20); 0 for now
        received = _confirmed(expense, p.userId, "receiverId")  # Phase 5 (FR-20); 0 for now
        nets[p.userId] = paid - p.shareAmount + sent - received
    return nets


def who_owes_whom(nets):
    """Match the largest debtor with the largest creditor, again and again.

    Returns a list of (debtor_id, creditor_id, amount).
    """
    debtors = {uid: -n for uid, n in nets.items() if n < 0}
    creditors = {uid: n for uid, n in nets.items() if n > 0}
    result = []
    while debtors and creditors:
        debtor = max(debtors, key=lambda u: (debtors[u], -u))
        creditor = max(creditors, key=lambda u: (creditors[u], -u))
        amount = min(debtors[debtor], creditors[creditor])
        result.append((debtor, creditor, amount))
        debtors[debtor] -= amount
        creditors[creditor] -= amount
        if debtors[debtor] == 0:
            del debtors[debtor]
        if creditors[creditor] == 0:
            del creditors[creditor]
    return result


def status(expense):
    """'Settled' when every net balance is 0, otherwise 'Open'."""
    return "Settled" if all(n == 0 for n in net_balances(expense).values()) else "Open"


def user_totals(user_id):
    """Dashboard: (you owe, you are owed) across all of the user's shared expenses."""
    owe, owed = ZERO, ZERO
    for expense in SharedExpense.for_user(user_id):
        for debtor, creditor, amount in who_owes_whom(net_balances(expense)):
            if debtor == user_id:
                owe += amount
            elif creditor == user_id:
                owed += amount
    return owe, owed
