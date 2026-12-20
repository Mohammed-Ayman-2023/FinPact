"""FR-13 shared history and FR-20 settlements. Owner: Haneen Abd El-Karim Mohamed."""
from datetime import date
from decimal import Decimal

import pytest

from extensions import db
from models import balances_model as balances
from models.settlement_model import Settlement, SettlementError, decide_settlement, record_settlement
from models.shared_expense_model import SharedExpense

D = Decimal


@pytest.fixture
def trio(user_factory):
    return [user_factory("Ali", "a@example.com"), user_factory("Bassem", "b@example.com"),
            user_factory("Carol", "c@example.com")]


@pytest.fixture
def bill(trio):
    a, b, c = trio
    bill = SharedExpense.create_with_participants(a.userId, "Rent", D("300.00"), date(2026, 11, 1), None,
                                                  [b.userId, c.userId], payer_id=a.userId)
    return bill


# ---------------------------------------------------------------- FR-20
def test_only_debtor_can_record(bill, trio):
    a, b, c = trio
    with pytest.raises(SettlementError, match="owes money"):
        record_settlement(bill, a.userId, b.userId, D("10"))


def test_amount_above_debt_rejected(bill, trio):
    a, b, c = trio
    with pytest.raises(SettlementError, match="at most 100.00"):
        record_settlement(bill, b.userId, a.userId, D("150"))


def test_pending_does_not_change_balances_confirm_does(bill, trio):
    a, b, c = trio
    s = record_settlement(bill, b.userId, a.userId, D("40"))
    assert s.status == "Pending"
    db.session.refresh(bill)
    assert balances.net_balances(bill)[b.userId] == D("-100.00")
    decide_settlement(s, a.userId, accept=True)
    db.session.refresh(bill)
    assert balances.net_balances(bill)[b.userId] == D("-60.00")
    assert balances.net_balances(bill)[a.userId] == D("160.00")


def test_reject_keeps_history_without_changing_balances(bill, trio):
    a, b, c = trio
    s = record_settlement(bill, b.userId, a.userId, D("40"))
    decide_settlement(s, a.userId, accept=False)
    db.session.refresh(bill)
    assert s.status == "Rejected" and balances.net_balances(bill)[b.userId] == D("-100.00")


def test_only_receiver_can_confirm(bill, trio):
    a, b, c = trio
    s = record_settlement(bill, b.userId, a.userId, D("40"))
    with pytest.raises(PermissionError):
        decide_settlement(s, c.userId, accept=True)


def test_pending_settlements_count_toward_the_limit(bill, trio):
    a, b, c = trio
    record_settlement(bill, b.userId, a.userId, D("70"))
    with pytest.raises(SettlementError, match="at most 30.00"):
        record_settlement(bill, b.userId, a.userId, D("40"))


def test_full_settlement_makes_bill_settled_and_locks_edit(bill, trio):
    a, b, c = trio
    for debtor in (b, c):
        decide_settlement(record_settlement(bill, debtor.userId, a.userId, D("100")), a.userId, accept=True)
    db.session.refresh(bill)
    assert balances.status(bill) == "Settled"
    assert bill.can_edit(a.userId) is False


def test_settlement_routes(client, bill, trio, login):
    a, b, c = trio
    login("b@example.com")
    page = client.get(f"/shared/{bill.sharedExpenseId}").get_data(as_text=True)
    assert "No money is transferred" in page
    r = client.post(f"/shared/{bill.sharedExpenseId}/settlements",
                    data={"receiver": str(a.userId), "amount": "25.00"}, follow_redirects=True)
    assert b"pending until the receiver confirms" in r.data
    s = db.session.scalar(db.select(Settlement))
    assert client.post(f"/shared/{bill.sharedExpenseId}/settlements/{s.settlementId}/confirm").status_code == 403
    client.post("/auth/logout")
    login("a@example.com")
    r = client.post(f"/shared/{bill.sharedExpenseId}/settlements/{s.settlementId}/confirm", follow_redirects=True)
    assert b"Settlement confirmed" in r.data


def test_failed_confirm_changes_nothing(bill, trio, monkeypatch):
    a, b, c = trio
    s = record_settlement(bill, b.userId, a.userId, D("40"))

    def boom():
        raise RuntimeError("simulated database failure")

    monkeypatch.setattr(db.session, "commit", boom)
    with pytest.raises(RuntimeError):
        decide_settlement(s, a.userId, accept=True)
    monkeypatch.undo()
    db.session.expire_all()
    assert db.session.get(Settlement, s.settlementId).status == "Pending"


# ---------------------------------------------------------------- FR-13
def test_history_filter_share_and_empty(client, bill, trio, login, user_factory):
    a, b, c = trio
    login("b@example.com")
    html = client.get("/shared/").get_data(as_text=True)
    assert "Rent" in html and "100.00 EGP" in html          # share column
    assert "Rent" not in client.get("/shared/?status=Settled").get_data(as_text=True)
    assert "No settled shared expenses" in client.get("/shared/?status=Settled").get_data(as_text=True)
    assert "Rent" in client.get("/shared/?status=Open").get_data(as_text=True)
    client.post("/auth/logout")
    user_factory(email="new@example.com")
    login("new@example.com")
    assert "No shared expenses yet" in client.get("/shared/").get_data(as_text=True)
