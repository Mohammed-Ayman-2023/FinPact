"""STRATEGY pattern for bill splitting (Bonus 1D, FR-11). Owner: Haneen Abd El-Karim Mohamed.

SharedExpense needs "a rule that turns a total into one share per participant". The rule changes
with what the user picks on the form (equal or custom), so each rule is its own Strategy class with
the same interface. SharedExpense asks get_split_strategy(mode) for one and calls .split(); it never
branches on the mode itself. Adding a new rule (e.g. by percentage) means adding one class and one
registry entry: no edits to SharedExpense or to the controller (open/closed principle).
"""
from abc import ABC, abstractmethod

from models.split_model import equal_split, to_money, validate_custom_split


class SplitError(ValueError):
    """The chosen rule cannot split this total (message is shown to the user)."""


class SplitStrategy(ABC):
    """Common interface: split(total, user_ids, creator_id, custom_shares) -> {user_id: Decimal}."""

    mode = None

    @abstractmethod
    def split(self, total, user_ids, creator_id, custom_shares=None):
        raise NotImplementedError


class EqualSplitStrategy(SplitStrategy):
    """Same share for everyone; left-over piasters go to the creator."""

    mode = "equal"

    def split(self, total, user_ids, creator_id, custom_shares=None):
        try:
            return equal_split(total, user_ids, creator_id)
        except ValueError as e:
            raise SplitError(str(e))


class CustomSplitStrategy(SplitStrategy):
    """Shares typed by the user; each >= 0.01 and the sum must equal the total exactly."""

    mode = "custom"

    def split(self, total, user_ids, creator_id, custom_shares=None):
        shares = {uid: (custom_shares or {}).get(uid) for uid in user_ids}
        ok, message = validate_custom_split(total, shares)
        if not ok:
            raise SplitError(message)
        return {uid: to_money(v) for uid, v in shares.items()}


_STRATEGIES = {cls.mode: cls() for cls in (EqualSplitStrategy, CustomSplitStrategy)}


def get_split_strategy(mode):
    """Return the strategy registered for `mode` ('equal' or 'custom')."""
    try:
        return _STRATEGIES[mode]
    except KeyError:
        raise SplitError(f"Unknown split mode: {mode!r}.")


def available_modes():
    return sorted(_STRATEGIES)
