"""Shared test fixtures for everyone. Owner: Mohammed Ayman (moved from issue #3 so nobody waits for it).

Tests run on an in-memory SQLite database, so MySQL is not needed to run `pytest`.
"""
from datetime import date
from decimal import Decimal

import pytest

from app import create_app
from config import TestConfig
from extensions import db
from models.category import ExpenseCategory
from models.user import User

PASSWORD = "Secret123"
# The 7 fixed categories (A-10), in the same order as seed.sql.
CATEGORIES = ["Food", "Transportation", "Shopping", "Bills", "Entertainment", "Education", "Other"]


@pytest.fixture
def app():
    app = create_app(TestConfig)
    with app.app_context():
        db.create_all()
        for i, name in enumerate(CATEGORIES, start=1):
            db.session.add(ExpenseCategory(categoryId=i, name=name))
        db.session.commit()
        yield app
        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def user_factory(app):
    counter = {"n": 0}

    def make(name=None, email=None, password=PASSWORD):
        counter["n"] += 1
        n = counter["n"]
        return User.register(name or f"User {n}", email or f"user{n}@example.com", password)

    return make


@pytest.fixture
def login(client):
    def do(email, password=PASSWORD):
        return client.post("/auth/login", data={"email": email, "password": password})

    return do


@pytest.fixture
def logged_in(user_factory, login):
    """A registered and logged-in user."""
    user = user_factory("Mohammed Ayman", "mohammed@example.com")
    login("mohammed@example.com")
    return user


@pytest.fixture
def expense_factory(app):
    def make(user, amount="10.00", day=None, category_id=1, description=None):
        from models.personal_expense import PersonalExpense  # Jumana's model (FR-03)

        expense = PersonalExpense(userId=user.userId, amount=Decimal(amount), date=day or date(2026, 11, 1),
                                  categoryId=category_id, description=description)
        db.session.add(expense)
        db.session.commit()
        return expense

    return make
