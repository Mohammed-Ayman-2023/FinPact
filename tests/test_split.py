"""FR-11 split rules (NFR-04). Owner: Haneen Abd El-Karim Mohamed."""
from decimal import Decimal

import pytest

from models.split_model import equal_split, validate_custom_split

D = Decimal


@pytest.mark.parametrize("total, n, expected_others, expected_creator", [
    ("100.00", 3, "33.33", "33.34"),
    ("3000.00", 4, "750.00", "750.00"),
    ("0.05", 3, "0.01", "0.03"),
    ("10.00", 7, "1.42", "1.48"),
])
def test_equal_split_rounding_leftover_to_creator(total, n, expected_others, expected_creator):
    ids = list(range(1, n + 1))
    shares = equal_split(D(total), ids, creator_id=1)
    assert shares[1] == D(expected_creator)
    assert all(shares[i] == D(expected_others) for i in ids[1:])


def test_equal_split_sum_equals_total():
    for cents in [2, 3, 7, 99, 100, 101, 12345, 99999, 100000000]:
        total = D(cents) / 100
        for n in range(2, 21):
            if total < D("0.01") * n:
                continue
            shares = equal_split(total, list(range(n)), creator_id=0)
            assert sum(shares.values()) == total
            assert min(shares.values()) >= D("0.01")


def test_equal_split_too_small_rejected():
    with pytest.raises(ValueError):
        equal_split(D("0.01"), [1, 2, 3], creator_id=1)


def test_custom_split_must_equal_total():
    ok, message = validate_custom_split(D("100.00"), {1: D("40"), 2: D("50")})
    assert not ok and "10.00 EGP less" in message
    ok, message = validate_custom_split(D("100.00"), {1: D("60"), 2: D("50")})
    assert not ok and "10.00 EGP more" in message
    assert validate_custom_split(D("100.00"), {1: D("40"), 2: D("60")}) == (True, "")


def test_custom_split_min_share():
    ok, message = validate_custom_split(D("100.00"), {1: D("100.00"), 2: D("0.00")})
    assert not ok and "at least 0.01" in message
    ok, _ = validate_custom_split(D("100.00"), {1: D("100.00"), 2: None})
    assert not ok
