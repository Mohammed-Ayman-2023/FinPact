"""FR-11 Split a shared expense equally or by custom shares (CONTROLLER). Owner: Haneen Abd El-Karim Mohamed.

Model: models/split_model.py, patterns/split_strategy.py (EqualSplitStrategy, CustomSplitStrategy)
View:  templates/shared/_fr11_split_view.html (inside the FR-09 form)
"""
from decimal import Decimal, InvalidOperation

from flask import request

from patterns.split_strategy import get_split_strategy


def read_custom_shares(user_ids):
    """Custom share per user id from the form (None when empty or not a number)."""
    shares = {}
    for uid in user_ids:
        raw = (request.form.get(f"share_{uid}") or "").strip()
        try:
            shares[uid] = Decimal(raw) if raw else None
        except InvalidOperation:
            shares[uid] = None
    return shares




def current_split_mode(bill):
    """'equal' when the saved shares are an equal split, otherwise 'custom' (pre-selects the edit form)."""
    current_shares = {p.userId: p.shareAmount for p in bill.participants}
    equal = get_split_strategy("equal").split(bill.totalAmount, bill.participant_ids, bill.creatorId)
    return "equal" if current_shares == equal else "custom"
