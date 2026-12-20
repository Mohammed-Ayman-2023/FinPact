"""NFR-02 security verification across all features. Owner: Mohammed Ayman."""
from datetime import date
from decimal import Decimal

import pytest

from extensions import db
from models.budget_model import Budget
from models.budget_notification_model import BudgetNotification
from models.user_model import User

PROTECTED = ["/dashboard", "/expenses/", "/expenses/add", "/expenses/categories", "/shared/", "/shared/new",
             "/budgets/", "/budgets/set", "/notifications/", "/analytics/", "/trends/"]


@pytest.mark.parametrize("url", PROTECTED)
def test_every_page_requires_login(client, url):
    r = client.get(url)
    assert r.status_code == 302 and "/auth/login" in r.location


def test_only_hashes_are_stored(app, user_factory):
    user_factory(email="h@example.com", password="Secret123")
    stored = db.session.scalar(db.select(User.passwordHash))
    assert stored.startswith("$2b$") and "Secret123" not in stored


def test_cannot_mark_another_users_notification(client, user_factory, login):
    owner = user_factory(email="owner@example.com")
    budget = Budget(totalAmount=Decimal("1000"), period=date.today().strftime("%Y-%m"), userId=owner.userId)
    db.session.add(budget)
    db.session.flush()
    note = BudgetNotification(message="80% used", thresholdReached=80, isRead=False, budgetId=budget.budgetId)
    db.session.add(note)
    db.session.commit()
    user_factory(email="intruder@example.com")
    login("intruder@example.com")
    assert client.post(f"/notifications/{note.notificationId}/read").status_code == 403
    db.session.refresh(note)
    assert note.isRead is False


def test_budget_pages_only_show_own_budget(client, user_factory, login):
    owner = user_factory(email="owner@example.com")
    db.session.add(Budget(totalAmount=Decimal("4321.00"), period=date.today().strftime("%Y-%m"), userId=owner.userId))
    db.session.commit()
    user_factory(email="other@example.com")
    login("other@example.com")
    assert "4,321.00" not in client.get("/budgets/").get_data(as_text=True)


@pytest.mark.parametrize("payload", ["' OR '1'='1' --", "\"; DROP TABLE users; --"])
def test_injection_text_is_treated_as_data(client, logged_in, payload):
    r = client.get("/expenses/", query_string={"q": payload})
    assert r.status_code == 200 and "SQL" not in r.get_data(as_text=True)
    assert db.session.scalar(db.select(db.func.count(User.userId))) == 1


def test_errors_show_no_internal_details(client):
    r = client.get("/no-such-page")
    assert r.status_code == 404 and b"Traceback" not in r.data and b"sqlalchemy" not in r.data.lower()
