"""FR-09 create, FR-10 participants, FR-11 split. Owner: Haneen Abd El-Karim Mohamed."""
from datetime import date
from decimal import Decimal

import pytest

from extensions import db
from models.payment_model import PaymentRecord
from models.settlement_model import Settlement
from models.shared_expense_model import SharedExpense, SharedExpenseError, SharedExpenseParticipant


def count(model):
    return db.session.scalar(db.select(db.func.count()).select_from(model))


def create(client, participant_ids, **overrides):
    data = {"title": "October Rent", "totalAmount": "3000.00", "date": "2026-11-01", "description": "",
            "split_mode": "equal", "participant_ids": [str(i) for i in participant_ids]}
    data.update(overrides)
    return client.post("/shared/new", data=data)


@pytest.fixture
def friends(user_factory):
    return [user_factory("Jumana Mostafa", "jumana@example.com"), user_factory("Haneen Abd", "haneen@example.com")]


# ---------------------------------------------------------------- FR-09
def test_create_shared_expense_adds_creator(client, logged_in, friends):
    response = create(client, [f.userId for f in friends])
    assert response.status_code == 302
    bill = db.session.scalar(db.select(SharedExpense))
    assert bill.creatorId == logged_in.userId
    assert sorted(bill.participant_ids) == sorted([logged_in.userId] + [f.userId for f in friends])
    assert all(p.shareAmount == Decimal("1000.00") for p in bill.participants)


def test_create_is_atomic_on_failure(app, logged_in, friends, monkeypatch):
    def broken_init(self, **kwargs):
        raise RuntimeError("simulated database failure")

    monkeypatch.setattr(SharedExpenseParticipant, "__init__", broken_init)
    with pytest.raises(RuntimeError):
        SharedExpense.create_with_participants(logged_in.userId, "Rent", Decimal("300"), date(2026, 11, 1), None,
                                               [f.userId for f in friends], payer_id=logged_in.userId)
    assert count(SharedExpense) == 0 and count(SharedExpenseParticipant) == 0 and count(PaymentRecord) == 0


def test_paid_by_creates_full_payment(client, logged_in, friends):
    create(client, [f.userId for f in friends], paid_by=str(friends[0].userId))
    payment = db.session.scalar(db.select(PaymentRecord))
    assert payment.payerId == friends[0].userId and payment.amount == Decimal("3000.00")


def test_paid_by_must_be_participant(client, logged_in, friends, user_factory):
    outsider = user_factory(email="outsider@example.com")
    response = create(client, [friends[0].userId], paid_by=str(outsider.userId))
    assert b"must be a participant" in response.data
    assert count(SharedExpense) == 0


def test_only_creator_can_edit(client, logged_in, friends, login):
    create(client, [f.userId for f in friends])
    bill = db.session.scalar(db.select(SharedExpense))
    assert client.get(f"/shared/{bill.sharedExpenseId}/edit").status_code == 200
    client.post("/auth/logout")
    login("jumana@example.com")
    assert client.get(f"/shared/{bill.sharedExpenseId}/edit").status_code == 403
    assert client.get(f"/shared/{bill.sharedExpenseId}").status_code == 200   # participants can still view


def test_edit_locked_after_confirmed_settlement(client, logged_in, friends):
    create(client, [f.userId for f in friends])
    bill = db.session.scalar(db.select(SharedExpense))
    db.session.add(Settlement(amount=Decimal("10"), status="Confirmed", sharedExpenseId=bill.sharedExpenseId,
                              payerId=friends[0].userId, receiverId=logged_in.userId))
    db.session.commit()
    assert client.get(f"/shared/{bill.sharedExpenseId}/edit").status_code == 403


def test_edit_updates_total_and_shares(client, logged_in, friends):
    create(client, [friends[0].userId], totalAmount="100.00")
    bill = db.session.scalar(db.select(SharedExpense))
    response = client.post(f"/shared/{bill.sharedExpenseId}/edit",
                           data={"title": "Rent v2", "totalAmount": "90.00", "date": "2026-11-01",
                                 "split_mode": "custom", f"share_{logged_in.userId}": "60.00",
                                 f"share_{friends[0].userId}": "30.00"})
    assert response.status_code == 302
    db.session.refresh(bill)
    assert bill.title == "Rent v2" and bill.share_of(logged_in.userId) == Decimal("60.00")


def test_create_validates_fields(client, logged_in, friends):
    response = create(client, [friends[0].userId], title="", totalAmount="0")
    assert b"Title is required" in response.data
    assert count(SharedExpense) == 0


# ---------------------------------------------------------------- FR-10
def test_lookup_exact_email_only(client, logged_in, friends):
    found = client.post("/shared/lookup", json={"email": "JUMANA@example.com"}).get_json()
    assert found == {"found": True, "userId": friends[0].userId, "name": "Jumana Mostafa"}
    partial = client.post("/shared/lookup", json={"email": "jumana@"}).get_json()
    assert partial["found"] is False and "name" not in partial
    unknown = client.post("/shared/lookup", json={"email": "ghost@example.com"}).get_json()
    assert unknown == {"found": False, "message": "No FinPact account uses this email."}


def test_no_duplicate_participants(app, logged_in, friends):
    with pytest.raises(SharedExpenseError, match="twice"):
        SharedExpense.create_with_participants(logged_in.userId, "Rent", Decimal("300"), date(2026, 11, 1), None,
                                               [friends[0].userId, friends[0].userId])
    bill = SharedExpense.create_with_participants(logged_in.userId, "Rent", Decimal("300"), date(2026, 11, 1),
                                                  None, [friends[0].userId])
    with pytest.raises(SharedExpenseError, match="already"):
        bill.add_participant(logged_in.userId, friends[0])


def test_participant_limits_2_to_20(client, logged_in, user_factory):
    response = create(client, [])
    assert b"2 to 20 participants" in response.data
    many = [user_factory().userId for _ in range(20)]  # 20 friends + creator = 21
    response = create(client, many)
    assert b"2 to 20 participants" in response.data
    assert create(client, many[:19]).status_code == 302  # exactly 20


def test_add_participant_resplits(client, logged_in, friends):
    create(client, [friends[0].userId], totalAmount="100.00")
    bill = db.session.scalar(db.select(SharedExpense))
    client.post(f"/shared/{bill.sharedExpenseId}/participants", data={"email": "haneen@example.com"})
    db.session.refresh(bill)
    assert len(bill.participants) == 3
    assert sum(p.shareAmount for p in bill.participants) == Decimal("100.00")
    assert bill.share_of(logged_in.userId) == Decimal("33.34")


def test_remove_rechecks_minimum(client, logged_in, friends):
    create(client, [friends[0].userId])
    bill = db.session.scalar(db.select(SharedExpense))
    response = client.post(f"/shared/{bill.sharedExpenseId}/participants/{friends[0].userId}/remove",
                           follow_redirects=True)
    assert b"2 to 20 participants" in response.data
    db.session.refresh(bill)
    assert len(bill.participants) == 2


def test_remove_participant(client, logged_in, friends):
    create(client, [f.userId for f in friends], totalAmount="90.00")
    bill = db.session.scalar(db.select(SharedExpense))
    client.post(f"/shared/{bill.sharedExpenseId}/participants/{friends[1].userId}/remove")
    db.session.refresh(bill)
    assert sorted(bill.participant_ids) == sorted([logged_in.userId, friends[0].userId])
    assert all(p.shareAmount == Decimal("45.00") for p in bill.participants)


# ---------------------------------------------------------------- FR-11 (first version of these tests used groups)
def test_split_equally_even_amount(app, logged_in, friends):
    bill = SharedExpense.create_with_participants(logged_in.userId, "Dinner", Decimal("90.00"), date(2026, 11, 1),
                                                  None, [f.userId for f in friends])
    assert len(bill.participants) == 3
    assert all(p.shareAmount == Decimal("30.00") for p in bill.participants)


def test_split_equally_keeps_exact_total(app, logged_in, friends):
    bill = SharedExpense.create_with_participants(logged_in.userId, "Taxi", Decimal("100.00"), date(2026, 11, 1),
                                                  None, [f.userId for f in friends])
    shares = sorted(p.shareAmount for p in bill.participants)
    assert shares == [Decimal("33.33"), Decimal("33.33"), Decimal("33.34")]
    assert bill.share_of(logged_in.userId) == Decimal("33.34")      # leftover piaster to the creator
    assert sum(shares) == Decimal("100.00")


def test_custom_split_saved(client, logged_in, friends):
    a, b = friends
    response = create(client, [a.userId, b.userId], totalAmount="300.00", split_mode="custom",
                      **{f"share_{logged_in.userId}": "100.00", f"share_{a.userId}": "120.00",
                         f"share_{b.userId}": "80.00"})
    assert response.status_code == 302
    bill = db.session.scalar(db.select(SharedExpense))
    assert bill.share_of(a.userId) == Decimal("120.00") and bill.share_of(b.userId) == Decimal("80.00")


def test_custom_split_wrong_total_rejected(client, logged_in, friends):
    a, b = friends
    response = create(client, [a.userId, b.userId], totalAmount="300.00", split_mode="custom",
                      **{f"share_{logged_in.userId}": "100.00", f"share_{a.userId}": "100.00",
                         f"share_{b.userId}": "80.00"})
    assert b"Shares are 20.00 EGP less than the total." in response.data
    assert count(SharedExpense) == 0


def test_shared_list_shows_only_my_bills(client, logged_in, friends, user_factory, login):
    create(client, [friends[0].userId], title="Our rent")
    client.post("/auth/logout")
    user_factory(email="stranger@example.com")
    login("stranger@example.com")
    assert b"Our rent" not in client.get("/shared/").data
