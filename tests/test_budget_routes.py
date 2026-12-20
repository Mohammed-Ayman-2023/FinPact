"""Bonus 3: end-to-end HTTP tests (Flask test_client) for budgets, limits and notifications (FR-14..FR-17).

Owner: Jumana Mostafa Kamel.
"""
from datetime import date
from decimal import Decimal

import pytest

from extensions import db
from models.budget_model import Budget
from models.budget_notification_model import BudgetNotification
from models.category_budget_limit_model import CategoryBudgetLimit

PERIOD = date.today().strftime("%Y-%m")
TODAY = date.today()


def set_budget(client, amount, confirm=""):
    return client.post("/budgets/set", data={"period": PERIOD, "totalAmount": amount, "confirm_update": confirm})


def budget_of(user):
    return db.session.query(Budget).filter_by(userId=user.userId, period=PERIOD).one_or_none()


def test_set_budget_then_update_needs_confirmation(client, logged_in):
    r = set_budget(client, "5000")
    assert r.status_code == 302 and budget_of(logged_in).totalAmount == Decimal("5000.00")
    r = set_budget(client, "6000")                                   # existing budget: asks first
    assert r.status_code == 200 and budget_of(logged_in).totalAmount == Decimal("5000.00")
    set_budget(client, "6000", confirm="yes")
    assert budget_of(logged_in).totalAmount == Decimal("6000.00")
    page = client.get(f"/budgets/?period={PERIOD}").get_data(as_text=True)
    assert "6,000.00" in page or "6000.00" in page


def test_budget_form_validation(client, logged_in):
    assert set_budget(client, "0").status_code == 200 and budget_of(logged_in) is None
    assert set_budget(client, "10.999").status_code == 200 and budget_of(logged_in) is None
    r = client.post("/budgets/set", data={"period": "2020-01", "totalAmount": "100"})
    assert "Past months cannot be changed." in r.get_data(as_text=True)


def test_limits_add_replace_delete(client, logged_in):
    set_budget(client, "1000")
    url = f"/budgets/{PERIOD}/limits"
    assert client.get(url).status_code == 200
    assert client.post(url, data={"categoryId": "1", "limitAmount": "300"}).status_code == 302
    client.post(url, data={"categoryId": "1", "limitAmount": "400"})               # replaces, not adds
    limits = db.session.query(CategoryBudgetLimit).all()
    assert len(limits) == 1 and limits[0].limitAmount == Decimal("400.00")
    r = client.post(url, data={"categoryId": "2", "limitAmount": "700"})            # 400 + 700 > 1000
    assert "Only EGP 600.00 is left" in r.get_data(as_text=True)
    r = set_budget(client, "300", confirm="yes")                                     # below the limits total
    assert "cannot be lower than the total category limits" in r.get_data(as_text=True)
    client.post(f"{url}/{limits[0].limitId}/delete")
    assert db.session.query(CategoryBudgetLimit).count() == 0


def test_limits_access_rules(client, logged_in, user_factory, login):
    assert client.get(f"/budgets/{PERIOD}/limits").status_code == 404                # no budget yet
    set_budget(client, "1000")
    client.post(f"/budgets/{PERIOD}/limits", data={"categoryId": "1", "limitAmount": "100"})
    limit_id = db.session.query(CategoryBudgetLimit).one().limitId
    assert client.post(f"/budgets/{PERIOD}/limits/9999/delete").status_code == 404
    client.post("/auth/logout")
    other = user_factory("Other", "other@example.com")
    login("other@example.com")
    set_budget(client, "500")
    assert client.post(f"/budgets/{PERIOD}/limits/{limit_id}/delete").status_code == 403
    assert db.session.query(CategoryBudgetLimit).count() == 1
    assert other.userId != logged_in.userId


def test_spending_creates_warning_notifications(client, logged_in, expense_factory):
    set_budget(client, "1000")
    client.post(f"/budgets/{PERIOD}/limits", data={"categoryId": "1", "limitAmount": "100"})
    expense_factory(logged_in, "85.00", TODAY, 1, "Groceries")
    r = set_budget(client, "1000", confirm="yes")                                    # re-checks thresholds
    assert r.status_code == 302
    notes = db.session.query(BudgetNotification).all()
    assert any(n.thresholdReached == 80 for n in notes)


@pytest.fixture
def two_notes(client, logged_in):
    set_budget(client, "1000")
    budget = budget_of(logged_in)
    notes = [BudgetNotification(budgetId=budget.budgetId, message=f"Warning {i}", thresholdReached=80)
             for i in (1, 2)]
    db.session.add_all(notes)
    db.session.commit()
    return notes


def test_notifications_list_mark_one_and_all(client, two_notes):
    page = client.get("/notifications/").get_data(as_text=True)
    assert "Warning 1" in page and "2 unread" in page and 'id="unread-badge">2<' in page
    first = two_notes[0].notificationId
    r = client.post(f"/notifications/{first}/read", follow_redirects=True)
    assert "Notification marked as read." in r.get_data(as_text=True)
    r = client.post(f"/notifications/{first}/read", follow_redirects=True)
    assert "already marked as read" in r.get_data(as_text=True)
    client.post("/notifications/read-all")
    assert db.session.query(BudgetNotification).filter_by(isRead=False).count() == 0
    assert "unread-badge" not in client.get("/dashboard").get_data(as_text=True)


def test_notifications_belong_to_their_owner(client, two_notes, user_factory, login):
    client.post("/auth/logout")
    user_factory("Other", "other@example.com")
    login("other@example.com")
    assert client.post(f"/notifications/{two_notes[0].notificationId}/read").status_code == 403
    assert client.post("/notifications/9999/read").status_code == 404
    assert "Warning 1" not in client.get("/notifications/").get_data(as_text=True)
