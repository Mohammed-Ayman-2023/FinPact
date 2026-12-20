"""FR-25 (bonus): shared-expense activity log. Owner: Haneen Abd El-Karim Mohamed."""
from datetime import date
from decimal import Decimal

import pytest

from extensions import db
from models.payment_reminder_model import ReminderError, send_reminder
from models.settlement_model import decide_settlement, record_settlement
from models.shared_activity_model import SharedActivity
from models.shared_expense_model import SharedExpense, SharedExpenseError
from repositories import ActivityRepository

D = Decimal


@pytest.fixture
def trio(user_factory):
    return [user_factory("Ali", "a@example.com"), user_factory("Bassem", "b@example.com"),
            user_factory("Carol", "c@example.com")]


def actions(bill):
    return [a.action for a in ActivityRepository().for_bill(bill.sharedExpenseId)]


def test_every_change_adds_one_entry_newest_first(trio, user_factory):
    a, b, c = trio
    d = user_factory("Dina", "d@example.com")
    bill = SharedExpense.create_with_participants(a.userId, "Trip", D("300.00"), date(2026, 11, 1), None,
                                                  [b.userId, c.userId])
    bill.update_details(a.userId, "Trip to Dahab", D("300.00"), date(2026, 11, 1), None)
    bill.add_participant(a.userId, d)
    bill.remove_participant(a.userId, d.userId)
    bill.add_payment(a.userId, a.userId, D("300.00"), date(2026, 11, 2))
    s = record_settlement(bill, b.userId, a.userId, D("50"))
    decide_settlement(s, a.userId, accept=True)
    s2 = record_settlement(bill, c.userId, a.userId, D("20"))
    decide_settlement(s2, a.userId, accept=False)
    send_reminder(bill, a.userId, c.userId)
    assert actions(bill) == ["reminder_sent", "settlement_rejected", "settlement_recorded", "settlement_confirmed",
                             "settlement_recorded", "payment_recorded", "participant_removed",
                             "participant_added", "edited", "created"]
    newest = ActivityRepository().for_bill(bill.sharedExpenseId)[0]
    assert newest.user.name == "Ali" and newest.label == "sent a reminder" and "Carol" in newest.detail


def test_failed_change_logs_nothing(trio):
    a, b, c = trio
    bill = SharedExpense.create_with_participants(a.userId, "Rent", D("300.00"), date(2026, 11, 1), None,
                                                  [b.userId, c.userId], payer_id=a.userId)
    before = db.session.query(SharedActivity).count()
    with pytest.raises(SharedExpenseError):
        bill.add_payment(a.userId, b.userId, D("1.00"), date(2026, 11, 2))   # nothing left to pay
    with pytest.raises(PermissionError):
        bill.update_details(b.userId, "Hacked", D("300.00"), date(2026, 11, 1), None)
    assert db.session.query(SharedActivity).count() == before
    with pytest.raises(ReminderError, match="does not owe"):
        bill2 = SharedExpense.create_with_participants(a.userId, "Food", D("300.00"), date(2026, 11, 1), None,
                                                       [b.userId, c.userId])
        bill2.add_payment(a.userId, a.userId, D("200.00"), date(2026, 11, 1))
        bill2.add_payment(b.userId, b.userId, D("100.00"), date(2026, 11, 1))  # Bassem paid his share: owes 0
        before = db.session.query(SharedActivity).count()
        send_reminder(bill2, a.userId, b.userId)
    assert db.session.query(SharedActivity).count() == before


def test_activity_card_for_members_only(client, login, trio, user_factory):
    a, b, c = trio
    bill = SharedExpense.create_with_participants(a.userId, "Rent", D("300.00"), date(2026, 11, 1), None,
                                                  [b.userId, c.userId], payer_id=a.userId)
    login("b@example.com")
    page = client.get(f"/shared/{bill.sharedExpenseId}").get_data(as_text=True)
    assert 'id="activity"' in page
    assert "Ali</strong> created the expense: Rent" in page
    client.post("/auth/logout")
    user_factory("Dina", "d@example.com")
    login("d@example.com")
    assert client.get(f"/shared/{bill.sharedExpenseId}").status_code == 403


def test_detail_text_is_trimmed_to_200_chars(trio):
    a, b, c = trio
    bill = SharedExpense.create_with_participants(a.userId, "X" * 100, D("30.00"), date(2026, 11, 1),
                                                  None, [b.userId])
    bill.update_details(a.userId, "Y" * 100, D("30.00"), date(2026, 11, 1), "z" * 400)
    assert all(len(e.detail) <= 200 for e in ActivityRepository().for_bill(bill.sharedExpenseId))
