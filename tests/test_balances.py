"""FR-12 payments, balances, who owes whom, Dashboard totals. Owner: Haneen Abd El-Karim Mohamed."""
from datetime import date
from decimal import Decimal

import pytest

from extensions import db
from models import balances_model as balances
from models.settlement_model import Settlement
from models.shared_expense_model import SharedExpense, SharedExpenseError

D = Decimal


@pytest.fixture
def trio(user_factory):
    return [user_factory("Ali", "a@example.com"), user_factory("Bassem", "b@example.com"),
            user_factory("Carol", "c@example.com")]


@pytest.fixture
def bill(trio):
    a, b, c = trio
    return SharedExpense.create_with_participants(a.userId, "Rent", D("300.00"), date(2026, 11, 1), None,
                                                  [b.userId, c.userId])


def test_payment_payer_must_be_participant(bill, trio, user_factory):
    outsider = user_factory()
    with pytest.raises(SharedExpenseError, match="must be a participant"):
        bill.add_payment(trio[0].userId, outsider.userId, D("10"), date(2026, 11, 2))


def test_payments_cannot_exceed_total(bill, trio):
    bill.add_payment(trio[0].userId, trio[0].userId, D("200"), date(2026, 11, 2))
    with pytest.raises(SharedExpenseError, match="100.00 EGP is left"):
        bill.add_payment(trio[0].userId, trio[1].userId, D("150"), date(2026, 11, 2))
    assert bill.paid_total == D("200")


def test_net_balances_formula(bill, trio):
    a, b, c = trio
    bill.add_payment(a.userId, a.userId, D("300"), date(2026, 11, 2))
    nets = balances.net_balances(bill)
    assert nets == {a.userId: D("200.00"), b.userId: D("-100.00"), c.userId: D("-100.00")}
    # A confirmed settlement from B to A moves both toward zero; a pending one does not count.
    db.session.add(Settlement(amount=D("40"), status="Confirmed", sharedExpenseId=bill.sharedExpenseId,
                              payerId=b.userId, receiverId=a.userId))
    db.session.add(Settlement(amount=D("5"), status="Pending", sharedExpenseId=bill.sharedExpenseId,
                              payerId=c.userId, receiverId=a.userId))
    db.session.commit()
    db.session.refresh(bill)
    nets = balances.net_balances(bill)
    assert nets[a.userId] == D("160.00") and nets[b.userId] == D("-60.00") and nets[c.userId] == D("-100.00")


def test_who_owes_whom_largest_first():
    nets = {1: D("70"), 2: D("30"), 3: D("-60"), 4: D("-40")}
    assert balances.who_owes_whom(nets) == [(3, 1, D("60")), (4, 2, D("30")), (4, 1, D("10"))]


def test_who_owes_whom_example_from_srs(bill, trio):
    a, b, c = trio
    bill.add_payment(a.userId, a.userId, D("300"), date(2026, 11, 2))
    owes = balances.who_owes_whom(balances.net_balances(bill))
    assert sorted(owes) == sorted([(b.userId, a.userId, D("100.00")), (c.userId, a.userId, D("100.00"))])


def test_status_open_and_settled(bill, trio):
    a, b, c = trio
    assert balances.status(bill) == "Open"
    for person in trio:
        bill.add_payment(person.userId, person.userId, D("100"), date(2026, 11, 2))
    assert balances.status(bill) == "Settled"


def test_non_participant_forbidden(client, bill, user_factory, login):
    user_factory(email="outsider@example.com")
    login("outsider@example.com")
    assert client.get(f"/shared/{bill.sharedExpenseId}").status_code == 403
    response = client.post(f"/shared/{bill.sharedExpenseId}/payments",
                           data={"payer": "1", "amount": "10", "paymentDate": "2026-11-02"})
    assert response.status_code == 403


def test_payment_through_page_and_dashboard_totals(client, bill, trio, login):
    a, b, c = trio
    login("a@example.com")
    response = client.post(f"/shared/{bill.sharedExpenseId}/payments",
                           data={"payer": str(a.userId), "amount": "300.00", "paymentDate": "2026-11-02"},
                           follow_redirects=True)
    assert b"Payment recorded" in response.data and b"owes" in response.data
    assert 'id="you-are-owed">200.00 EGP' in client.get("/dashboard").get_data(as_text=True)
    client.post("/auth/logout")
    login("b@example.com")
    assert 'id="you-owe">100.00 EGP' in client.get("/dashboard").get_data(as_text=True)


def test_page_rejects_overpayment(client, bill, trio, login):
    login("a@example.com")
    response = client.post(f"/shared/{bill.sharedExpenseId}/payments",
                           data={"payer": str(trio[0].userId), "amount": "300.01", "paymentDate": "2026-11-02"},
                           follow_redirects=True)
    assert b"cannot exceed the total" in response.data
