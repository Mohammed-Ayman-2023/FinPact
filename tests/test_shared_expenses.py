import os
import sys
from datetime import date
import pytest
from flask import Flask
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "src")))
from extensions import db  # noqa: E402
from models.shared_expense import SharedExpense, SharedGroup  # noqa: E402
@pytest.fixture
def app():
    app = Flask(__name__)
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///:memory:"
    app.config["TESTING"] = True
    db.init_app(app)
    with app.app_context():
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()
def make_group():
    group = SharedGroup(name="Trip", created_by="tester", members="Ali,Sara,Omar")
    db.session.add(group)
    db.session.commit()
    return group
def add_expense(group, title, amount, paid_by, members):
    expense = SharedExpense(
        group_id=group.id,
        title=title,
        amount=amount,
        paid_by=paid_by,
        date=date.today(),
    )
    db.session.add(expense)
    expense.split_equally(members)
    db.session.commit()
    return expense
def test_split_equally_even_amount(app):
    group = make_group()
    expense = add_expense(group, "Dinner", 90.0, "Ali", ["Ali", "Sara", "Omar"])
    assert len(expense.splits) == 3
    assert all(split.share_amount == 30.0 for split in expense.splits)
    # the payer's own share is already paid
    ali_split = [s for s in expense.splits if s.member_name == "Ali"][0]
    assert ali_split.is_paid is True
def test_split_equally_keeps_exact_total(app):
    group = make_group()
    expense = add_expense(group, "Taxi", 100.0, "Sara", ["Ali", "Sara", "Omar"])
    shares = sorted(split.share_amount for split in expense.splits)
    assert shares == [33.33, 33.33, 33.34]
    assert round(sum(shares), 2) == 100.0
def test_calculate_balances_nets_debts(app):
    group = make_group()
    add_expense(group, "Hotel", 90.0, "Ali", ["Ali", "Sara", "Omar"])
    add_expense(group, "Lunch", 60.0, "Sara", ["Ali", "Sara"])
    balances = group.calculate_balances()
    assert balances == [{"debtor": "Omar", "creditor": "Ali", "amount": 30.0}]
