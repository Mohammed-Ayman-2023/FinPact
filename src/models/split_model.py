"""Bill splitting rules (FR-11). Owner: Haneen Abd El-Karim Mohamed.

All money is Decimal; float is never used, so 0.1 + 0.2 problems cannot happen.
"""
from decimal import Decimal

CENT = Decimal("0.01")


def to_money(value):
    return Decimal(str(value)).quantize(CENT)


def to_cents(amount):
    """100.00 -> 10000. Working in whole piasters keeps the shares exact."""
    return int(to_money(amount) * 100)


def equal_split(total, user_ids, creator_id):
    """Split `total` equally (FR-11).

    The total is split in whole piasters. divmod gives each person the same base
    share; the piasters left over go to the creator, so the shares always add up
    to the exact total:
        100.00 / 3  -> 33.33, 33.33, 33.34 (creator)
        3000.00 / 4 -> 750.00 each
        0.05 / 3    -> 0.01, 0.01, 0.03 (creator)
    Returns {user_id: share}. Raises ValueError if a share would be below 0.01.
    """
    n = len(user_ids)
    if n == 0:
        raise ValueError("Cannot split an expense between zero members.")
    total_cents = to_cents(total)
    base, extra = divmod(total_cents, n)
    if base < 1:
        raise ValueError(f"{to_money(total)} EGP is too small to split among {n} people (minimum 0.01 each).")
    shares = {uid: Decimal(base) / 100 for uid in user_ids}
    shares[creator_id] = Decimal(base + extra) / 100
    return {uid: to_money(v) for uid, v in shares.items()}


def validate_custom_split(total, shares):
    """Custom split: every share >= 0.01 and the shares add up exactly to the total.

    Returns (ok, message). The message explains the difference when the sum is wrong.
    """
    total = to_money(total)
    for value in shares.values():
        if value is None or to_money(value) < CENT:
            return False, "Every share must be at least 0.01 EGP."
    difference = total - sum((to_money(v) for v in shares.values()), Decimal("0"))
    if difference > 0:
        return False, f"Shares are {difference:,.2f} EGP less than the total."
    if difference < 0:
        return False, f"Shares are {-difference:,.2f} EGP more than the total."
    return True, ""
