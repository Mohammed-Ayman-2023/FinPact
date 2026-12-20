"""Form validation for personal expenses (FR-03, FR-04, FR-07, CR-3). Owner: Jumana Mostafa Kamel."""

from datetime import date, timedelta

import pytest

from forms.expense_forms import PersonalExpenseForm


@pytest.fixture
def form_data():
    return {
        "amount": "250.50",
        "date": date.today().isoformat(),
        "description": "Lunch",
        "categoryId": "1"
    }


@pytest.fixture
def app():
    from flask import Flask

    app = Flask(__name__)

    app.config.update(
        TESTING=True,
        SECRET_KEY="test-secret-key",
        WTF_CSRF_ENABLED=False
    )

    return app

def create_form(app, data, categories=None):
    with app.test_request_context(method="POST", data=data):
        form = PersonalExpenseForm()
        form.categoryId.choices = categories or [
            (1, "Food"),
            (2, "Transportation"),
            (3, "Shopping"),
            (4, "Bills"),
            (5, "Entertainment"),
            (6, "Education"),
            (7, "Other")
        ]
        return form


def test_valid_expense_data(app, form_data):
    form = create_form(app, form_data)

    assert form.validate() is True


def test_invalid_amount(app, form_data):
    form_data["amount"] = "-50"

    form = create_form(app, form_data)

    assert form.validate() is False
    assert form.amount.errors


def test_future_date(app, form_data):
    future_date = date.today() + timedelta(days=1)
    form_data["date"] = future_date.isoformat()

    form = create_form(app, form_data)

    assert form.validate() is False
    assert form.date.errors


def test_invalid_category(app, form_data):
    form_data["categoryId"] = "999"

    form = create_form(app, form_data)

    assert form.validate() is False
    assert form.categoryId.errors


def test_long_description(app, form_data):
    form_data["description"] = "A" * 256

    form = create_form(app, form_data)

    assert form.validate() is False
    assert form.description.errors


def test_missing_amount(app, form_data):
    form_data["amount"] = ""

    form = create_form(app, form_data)

    assert form.validate() is False
    assert form.amount.errors


def test_zero_amount(app, form_data):
    form_data["amount"] = "0"

    form = create_form(app, form_data)

    assert form.validate() is False
    assert form.amount.errors


def test_amount_above_maximum(app, form_data):
    form_data["amount"] = "1000000.01"

    form = create_form(app, form_data)

    assert form.validate() is False
    assert form.amount.errors

def test_more_than_two_decimals(app, form_data):
    form_data["amount"] = "12.345"

    form = create_form(app, form_data)

    assert form.validate() is False
    assert form.amount.errors
