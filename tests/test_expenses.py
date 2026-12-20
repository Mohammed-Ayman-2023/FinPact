"""Add, edit and delete personal expenses (FR-03, FR-04, FR-05, CR-2, CR-3). Owner: Jumana Mostafa Kamel."""
from datetime import date, timedelta
from decimal import Decimal

import pytest

from extensions import db
from models.personal_expense_model import PersonalExpense


def add(client, **overrides):
    data = {"amount": "45.50", "date": "2026-11-20", "categoryId": "1", "description": "Lunch"}
    data.update(overrides)
    return client.post("/expenses/add", data=data)


def count_expenses():
    return db.session.scalar(db.select(db.func.count(PersonalExpense.expenseId)))


# ---------------------------------------------------------------- FR-03
def test_add_expense_success(client, logged_in):
    response = add(client)
    assert response.status_code == 302 and response.location.endswith("/expenses/")
    expense = db.session.scalar(db.select(PersonalExpense))
    assert expense.userId == logged_in.userId
    assert expense.amount == Decimal("45.50") and expense.categoryId == 1
    assert b"Expense added successfully!" in client.get("/expenses/").data


def test_add_expense_description_optional_and_date_defaults_today(client, logged_in):
    html = client.get("/expenses/add").get_data(as_text=True)
    assert date.today().isoformat() in html
    assert add(client, description="").status_code == 302
    assert db.session.scalar(db.select(PersonalExpense)).description is None


@pytest.mark.parametrize("amount", ["0", "-5", "12.345", "1000000.01", "", "abc"])
def test_add_expense_invalid_amounts(client, logged_in, amount):
    response = add(client, amount=amount)
    assert response.status_code == 200
    assert count_expenses() == 0


def test_add_expense_future_date_rejected(client, logged_in):
    response = add(client, date=(date.today() + timedelta(days=1)).isoformat())
    assert b"Expense date cannot be in the future." in response.data
    assert count_expenses() == 0


def test_add_expense_invalid_category_rejected(client, logged_in):
    response = add(client, categoryId="999")
    assert response.status_code == 200 and b"Not a valid choice" in response.data
    assert count_expenses() == 0


def test_add_expense_requires_login(client):
    response = add(client)
    assert response.status_code == 302 and "/auth/login" in response.location
    assert count_expenses() == 0


# ---------------------------------------------------------------- FR-04
def test_edit_expense_success(client, logged_in, expense_factory):
    expense = expense_factory(logged_in, "10.00")
    page = client.get(f"/expenses/{expense.expenseId}/edit").get_data(as_text=True)
    assert 'value="10.00"' in page                   # pre-filled
    response = client.post(f"/expenses/{expense.expenseId}/edit",
                           data={"amount": "99.99", "date": "2026-11-02", "categoryId": "3",
                                 "description": "Shoes"})
    assert response.status_code == 302
    db.session.refresh(expense)
    assert expense.amount == Decimal("99.99") and expense.categoryId == 3 and expense.description == "Shoes"


def test_edit_expense_other_user_forbidden(client, user_factory, login, expense_factory):
    owner = user_factory(email="owner@example.com")
    expense = expense_factory(owner, "10.00")
    user_factory(email="other@example.com")
    login("other@example.com")
    assert client.get(f"/expenses/{expense.expenseId}/edit").status_code == 403
    response = client.post(f"/expenses/{expense.expenseId}/edit",
                           data={"amount": "1.00", "date": "2026-11-02", "categoryId": "1"})
    assert response.status_code == 403 and b"Access denied" in response.data
    db.session.refresh(expense)
    assert expense.amount == Decimal("10.00")


def test_edit_expense_invalid_changes_nothing(client, logged_in, expense_factory):
    expense = expense_factory(logged_in, "10.00", description="Old")
    client.post(f"/expenses/{expense.expenseId}/edit",
                data={"amount": "-1", "date": "2026-11-02", "categoryId": "1", "description": "New"})
    db.session.refresh(expense)
    assert expense.amount == Decimal("10.00") and expense.description == "Old"


def test_edit_unknown_expense_404(client, logged_in):
    assert client.get("/expenses/12345/edit").status_code == 404


# ---------------------------------------------------------------- FR-05
def test_delete_shows_confirmation_page_first(client, logged_in, expense_factory):
    expense = expense_factory(logged_in, "77.00")
    html = client.get(f"/expenses/{expense.expenseId}/delete").get_data(as_text=True)
    assert "Are you sure you want to delete this expense?" in html and "77.00" in html
    assert count_expenses() == 1                     # opening the page (or Cancel) changes nothing


def test_delete_expense_success(client, logged_in, expense_factory):
    expense = expense_factory(logged_in)
    response = client.post(f"/expenses/{expense.expenseId}/delete", follow_redirects=True)
    assert b"Expense deleted successfully!" in response.data
    assert count_expenses() == 0


def test_delete_expense_other_user_forbidden(client, user_factory, login, expense_factory):
    owner = user_factory(email="owner@example.com")
    expense = expense_factory(owner)
    user_factory(email="other@example.com")
    login("other@example.com")
    assert client.get(f"/expenses/{expense.expenseId}/delete").status_code == 403
    assert client.post(f"/expenses/{expense.expenseId}/delete").status_code == 403
    assert count_expenses() == 1
