"""FR-24 (bonus): settlement reminders. Owner: Haneen Abd El-Karim Mohamed."""
from datetime import date, datetime, timedelta
from decimal import Decimal

import pytest

from extensions import db
from models.payment_reminder_model import PaymentReminder, ReminderError, send_reminder
from models.shared_expense_model import SharedExpense

D = Decimal


@pytest.fixture
def trio(user_factory):
    return [user_factory("Ali", "a@example.com"), user_factory("Bassem", "b@example.com"),
            user_factory("Carol", "c@example.com")]


@pytest.fixture
def bill(trio):
    """Ali paid 300 for three people: Bassem and Carol owe 100 each, Ali is owed 200."""
    a, b, c = trio
    return SharedExpense.create_with_participants(a.userId, "Rent", D("300.00"), date(2026, 11, 1), None,
                                                  [b.userId, c.userId], payer_id=a.userId)


def test_creditor_reminds_debtor_with_amount_owed(bill, trio):
    a, b, _ = trio
    r = send_reminder(bill, a.userId, b.userId)
    assert r.amount == D("100.00") and r.isRead is False
    assert "Ali reminds you that you owe 100.00 EGP" in r.message


def test_only_creditor_can_send_and_only_to_debtor(bill, trio):
    a, b, c = trio
    with pytest.raises(ReminderError, match="owed money"):
        send_reminder(bill, b.userId, c.userId)               # Bassem owes money: he cannot remind
    with pytest.raises(ReminderError, match="owed money"):
        send_reminder(bill, b.userId, a.userId)
    assert db.session.query(PaymentReminder).count() == 0


def test_cannot_remind_yourself_or_outsider(bill, trio, user_factory):
    a, _, _ = trio
    outsider = user_factory("Dina", "d@example.com")
    with pytest.raises(ReminderError, match="yourself"):
        send_reminder(bill, a.userId, a.userId)
    with pytest.raises(PermissionError):
        send_reminder(bill, a.userId, outsider.userId)


def test_one_reminder_per_debtor_per_24_hours(bill, trio):
    a, b, c = trio
    t0 = datetime(2026, 12, 1, 10, 0)
    send_reminder(bill, a.userId, b.userId, now=t0)
    with pytest.raises(ReminderError, match="last 24 hours"):
        send_reminder(bill, a.userId, b.userId, now=t0 + timedelta(hours=23, minutes=59))
    send_reminder(bill, a.userId, c.userId, now=t0 + timedelta(minutes=1))    # another debtor is fine
    send_reminder(bill, a.userId, b.userId, now=t0 + timedelta(hours=24))     # after 24 h it is allowed
    assert db.session.query(PaymentReminder).count() == 3


def test_debtor_sees_reminder_and_marks_it_read(client, login, bill, trio):
    a, b, _ = trio
    login("a@example.com")
    r = client.post(f"/shared/{bill.sharedExpenseId}/remind/{b.userId}", follow_redirects=True)
    assert "Reminder sent to Bassem for 100.00 EGP." in r.get_data(as_text=True)
    client.post("/auth/logout")
    login("b@example.com")
    page = client.get("/notifications/").get_data(as_text=True)
    assert "Payment reminders" in page and "Ali reminds you that you owe 100.00 EGP" in page
    assert 'id="unread-badge">1<' in page
    reminder = db.session.query(PaymentReminder).one()
    client.post(f"/notifications/reminders/{reminder.reminderId}/read")
    assert db.session.get(PaymentReminder, reminder.reminderId).isRead is True


def test_reminder_routes_check_access(client, login, bill, trio, user_factory):
    a, b, c = trio
    send_reminder(bill, a.userId, b.userId)
    reminder = db.session.query(PaymentReminder).one()
    login("c@example.com")                                    # Carol is not the receiver
    assert client.post(f"/notifications/reminders/{reminder.reminderId}/read").status_code == 403
    r = client.post(f"/shared/{bill.sharedExpenseId}/remind/{b.userId}", follow_redirects=True)
    assert "owed money" in r.get_data(as_text=True)           # a debtor cannot send
    client.post("/auth/logout")
    user_factory("Dina", "d@example.com")
    login("d@example.com")
    assert client.post(f"/shared/{bill.sharedExpenseId}/remind/{b.userId}").status_code == 403
