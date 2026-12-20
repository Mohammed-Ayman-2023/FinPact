"""Route tests for controllers/shared_expenses.py (Haneen - shared routes)."""
from datetime import date
from types import SimpleNamespace

import pytest

from app import create_app
from config import TestConfig
from controllers import shared_expenses
from extensions import db
from models.shared_expense import SharedExpense, SharedGroup


class SharedTestConfig(TestConfig):
    # Skip @login_required so we can test the route logic itself.
    LOGIN_DISABLED = True

@pytest.fixture
def app():
    app = create_app(SharedTestConfig)
    with app.app_context():
        yield app
        db.session.remove()
        db.drop_all()
@pytest.fixture
def client(app):
    return app.test_client()

@pytest.fixture
def group(app):
    g = SharedGroup(name="Trip", created_by="tester", members="Ali,Sara,Omar")
    db.session.add(g)
    db.session.commit()
    return g

def add_expense(group, amount=90.0, paid_by="Ali", members=("Ali", "Sara", "Omar")):
    expense = SharedExpense(
        group_id=group.id,
        title="Dinner",
        amount=amount,
        paid_by=paid_by,
        date=date.today(),
    )
    db.session.add(expense)
    expense.split_equally(list(members))
    db.session.commit()
    return expense
def test_current_username_guest_when_not_authenticated(monkeypatch):
    monkeypatch.setattr(
        shared_expenses, "current_user", SimpleNamespace(is_authenticated=False)
    )
    assert shared_expenses.current_username() == "Guest"

def test_current_username_uses_username_then_name_then_email(monkeypatch):
    user = SimpleNamespace(is_authenticated=True, username="haneen")
    monkeypatch.setattr(shared_expenses, "current_user", user)
    assert shared_expenses.current_username() == "haneen"
    user = SimpleNamespace(is_authenticated=True, name="Haneen")
    monkeypatch.setattr(shared_expenses, "current_user", user)
    assert shared_expenses.current_username() == "Haneen"
    user = SimpleNamespace(is_authenticated=True, email="h@x.com")
    monkeypatch.setattr(shared_expenses, "current_user", user)
    assert shared_expenses.current_username() == "h@x.com"


def test_current_username_guest_when_user_has_no_identifying_field(monkeypatch):
    monkeypatch.setattr(
        shared_expenses, "current_user", SimpleNamespace(is_authenticated=True)
    )
    assert shared_expenses.current_username() == "Guest"

def test_groups_page_lists_groups(client, group):
    response = client.get("/shared/groups")
    assert response.status_code == 200
    assert b"Trip" in response.data
def test_groups_page_works_with_no_groups(client):
    assert client.get("/shared/groups").status_code == 200
def test_login_required_redirects_when_login_not_disabled():
    app = create_app(TestConfig)  # LOGIN_DISABLED is not set here
    response = app.test_client().get("/shared/groups")
    assert response.status_code == 302
    assert "/auth/login" in response.headers["Location"]
def test_new_group_form_page_loads(client):
    assert client.get("/shared/groups/new").status_code == 200
def test_new_group_creates_group_and_redirects(client, app):
    response = client.post(
        "/shared/groups/new",
        data={"name": "Flat", "members": "Ali, Sara, ali, Omar"},
    )
    assert response.status_code == 302
    created = SharedGroup.query.filter_by(name="Flat").one()
    assert created.member_list == ["Ali", "Sara", "Omar"]  # duplicate removed
    assert created.created_by == "Guest"
    assert f"/shared/groups/{created.id}" in response.headers["Location"]
def test_new_group_rejects_single_member(client, app):
    response = client.post(
        "/shared/groups/new", data={"name": "Solo", "members": "Ali"}
    )
    assert response.status_code == 200
    assert b"at least 2" in response.data
    assert SharedGroup.query.count() == 0
class CsrfOnConfig(SharedTestConfig):
    # group_detail.html renders settle_form.csrf_token, which only exists
    # when CSRF protection is on.
    WTF_CSRF_ENABLED = True
def test_group_detail_shows_group_and_balances():
    app = create_app(CsrfOnConfig)
    with app.app_context():
        g = SharedGroup(name="Trip", created_by="tester", members="Ali,Sara,Omar")
        db.session.add(g)
        db.session.commit()
        add_expense(g)  # Sara and Omar owe Ali, so the balances table renders
        response = app.test_client().get(f"/shared/groups/{g.id}")
        assert response.status_code == 200
        assert b"Trip" in response.data
        assert b"Mark as settled" in response.data
        db.session.remove()
        db.drop_all()
def test_group_detail_without_balances(client, group):
    response = client.get(f"/shared/groups/{group.id}")
    assert response.status_code == 200
def test_group_detail_404_for_missing_group(client):
    assert client.get("/shared/groups/9999").status_code == 404
def test_add_expense_form_page_loads(client, group):
    assert client.get(f"/shared/groups/{group.id}/add-expense").status_code == 200
def test_add_expense_404_for_missing_group(client):
    assert client.get("/shared/groups/9999/add-expense").status_code == 404

def test_add_expense_saves_and_splits_equally(client, group):
    response = client.post(
        f"/shared/groups/{group.id}/add-expense",
        data={
            "title": "Dinner",
            "amount": "90",
            "paid_by": "Ali",
            "date": date.today().isoformat(),
            "split_with": ["Ali", "Sara", "Omar"],
            "description": "  pizza  ",
        },
    )
    assert response.status_code == 302
    expense = SharedExpense.query.one()
    assert expense.description == "pizza"
    assert len(expense.splits) == 3
    assert all(s.share_amount == 30.0 for s in expense.splits)


def test_add_expense_invalid_amount_shows_form_again(client, group):
    response = client.post(
        f"/shared/groups/{group.id}/add-expense",
        data={
            "title": "Bad",
            "amount": "0",
            "paid_by": "Ali",
            "date": date.today().isoformat(),
            "split_with": ["Ali", "Sara"],
        },
    )
    assert response.status_code == 200
    assert SharedExpense.query.count() == 0

def test_settle_marks_splits_as_paid(client, group):
    add_expense(group, amount=90.0, paid_by="Ali")
    response = client.post(
        f"/shared/groups/{group.id}/settle",
        data={"debtor": "Sara", "creditor": "Ali"},
    )
    assert response.status_code == 302
    db.session.expire_all()
    sara = [s for s in SharedExpense.query.one().splits if s.member_name == "Sara"][0]
    assert sara.is_paid is True


def test_settle_invalid_request_flashes_error(client, group):
    response = client.post(
        f"/shared/groups/{group.id}/settle", data={"debtor": "Sara"}
    )
    assert response.status_code == 302
    with client.session_transaction() as session:
        flashes = session["_flashes"]
    assert flashes[0][0] == "danger"


def test_settle_404_for_missing_group(client):
    response = client.post(
        "/shared/groups/9999/settle", data={"debtor": "A", "creditor": "B"}
    )
    assert response.status_code == 404