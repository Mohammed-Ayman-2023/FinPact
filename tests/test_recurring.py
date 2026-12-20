"""FR-23 (bonus): recurring monthly expenses. Owner: Jumana Mostafa Kamel."""
from datetime import date
from decimal import Decimal

from extensions import db
from models.personal_expense_model import PersonalExpense
from models.recurring_expense_model import RecurringExpense


def make(user, day=5, start="2026-10", amount="1500.00", active=True):
    item = RecurringExpense(amount=Decimal(amount), categoryId=3, description="Rent", dayOfMonth=day,
                            startPeriod=start, lastGeneratedPeriod=None, isActive=active, userId=user.userId)
    db.session.add(item)
    db.session.commit()
    return item


def generated(user):
    return db.session.query(PersonalExpense).filter_by(userId=user.userId).order_by(PersonalExpense.date).all()


def test_generates_each_due_month_once(user_factory):
    user = user_factory()
    make(user, day=5, start="2026-10")
    assert RecurringExpense.generate_due(date(2026, 12, 4)) == 2          # Oct 5, Nov 5 (Dec 5 not due yet)
    db.session.commit()
    assert [e.date for e in generated(user)] == [date(2026, 10, 5), date(2026, 11, 5)]
    assert RecurringExpense.generate_due(date(2026, 12, 4)) == 0          # running again adds nothing
    assert RecurringExpense.generate_due(date(2026, 12, 5)) == 1


def test_paused_item_generates_nothing(user_factory):
    user = user_factory()
    make(user, active=False)
    assert RecurringExpense.generate_due(date(2026, 12, 31)) == 0


def test_add_validates_and_saves(client, logged_in):
    r = client.post("/expenses/recurring/add", data={"amount": "0", "categoryId": "1", "dayOfMonth": "31",
                                                     "startPeriod": "2026/12"})
    assert r.status_code == 200 and db.session.query(RecurringExpense).count() == 0
    r = client.post("/expenses/recurring/add", data={"amount": "300.00", "categoryId": "1", "dayOfMonth": "1",
                                                     "startPeriod": "2026-12", "description": "Gym"})
    assert r.status_code == 302
    item = db.session.query(RecurringExpense).one()
    assert item.userId == logged_in.userId and item.amount == Decimal("300.00") and item.isActive
    assert "Gym" in client.get("/expenses/recurring/").get_data(as_text=True)


def test_pause_resume_delete_keep_generated_expenses(client, logged_in):
    item = make(logged_in, day=1, start="2026-11")
    RecurringExpense.generate_due(date(2026, 11, 2))
    db.session.commit()
    rid = item.recurringId
    client.post(f"/expenses/recurring/{rid}/pause")
    assert db.session.get(RecurringExpense, rid).isActive is False
    client.post(f"/expenses/recurring/{rid}/resume")
    assert db.session.get(RecurringExpense, rid).isActive is True
    client.post(f"/expenses/recurring/{rid}/delete")
    assert db.session.get(RecurringExpense, rid) is None
    assert len(generated(logged_in)) == 1                                  # the generated expense is kept


def test_other_users_item_is_forbidden(client, logged_in, user_factory):
    other = make(user_factory("Other", "other@example.com"))
    assert client.post(f"/expenses/recurring/{other.recurringId}/pause").status_code == 403
    assert client.post("/expenses/recurring/9999/pause").status_code == 404
