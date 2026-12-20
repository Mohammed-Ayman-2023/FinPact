"""Bonus 1A-1D: Blueprints in sub-packages, application factory, repository layer, Strategy and Adapter.

Owner: Mohammed Ayman.
"""
import pathlib
import re
from datetime import date
from decimal import Decimal

import pytest

from app import create_app
from config import DevelopmentConfig, ProductionConfig, TestingConfig, get_config
from models.user_model import User
from patterns.password_hasher import BcryptPasswordHasher, PasswordHasher, set_password_hasher
from patterns.split_strategy import (CustomSplitStrategy, EqualSplitStrategy, SplitError, available_modes,
                                     get_split_strategy)
from repositories import ExpenseRepository, UserRepository

SRC = pathlib.Path(__file__).resolve().parents[1] / "src"


# ---------------------------------------------------------------- 1A Blueprints
def test_blueprints_come_from_domain_sub_packages(app):
    packages = {bp.import_name.split(".")[1] for bp in app.blueprints.values()}
    assert packages == {"auth", "expenses", "shared", "budgets", "insights"}
    assert {"auth", "account", "expenses", "history", "recurring", "expense_export", "shared_expenses",
            "budgets", "notifications", "dashboard", "analytics", "trends"} <= set(app.blueprints)


# ---------------------------------------------------------------- 1B application factory
def test_factory_builds_independent_apps_per_config():
    a, b = create_app("testing"), create_app("testing")
    assert a is not b and a.config["TESTING"] and a.config["SQLALCHEMY_DATABASE_URI"] == "sqlite:///:memory:"
    assert get_config("development") is DevelopmentConfig and get_config("testing") is TestingConfig
    assert get_config(ProductionConfig) is ProductionConfig
    with pytest.raises(ValueError):
        get_config("staging")


def test_production_refuses_placeholder_secret(monkeypatch):
    monkeypatch.setattr(ProductionConfig, "SECRET_KEY", "change-me-in-env")
    with pytest.raises(RuntimeError, match="SECRET_KEY"):
        create_app("production")
    monkeypatch.setattr(ProductionConfig, "SECRET_KEY", "a-real-secret")
    assert create_app("production").config["DEBUG"] is False


def test_app_module_has_no_global_app():
    import app as app_module
    assert not hasattr(app_module, "app")


# ---------------------------------------------------------------- 1C repository layer
def test_controllers_never_touch_the_database():
    pattern = re.compile(r"db\.session|\.query\b|db\.select|db\.paginate|db\.get_or_404|from extensions import db")
    offenders = [f"{p.relative_to(SRC)}:{n}" for p in (SRC / "controllers").rglob("*.py")
                 for n, line in enumerate(p.read_text().splitlines(), 1) if pattern.search(line)]
    assert offenders == []


def test_user_and_expense_repositories(app, user_factory, expense_factory):
    users = UserRepository()
    u = users.create("Sara", "  SARA@Example.com ", "Secret123")
    assert users.find_by_email("sara@example.com").userId == u.userId
    expense_factory(u, "10.00", date(2026, 11, 2), 1, "Tea")
    expense_factory(u, "30.00", date(2026, 11, 9), 2, "Bus")
    repo = ExpenseRepository()
    assert repo.count_and_total(u.userId) == (2, Decimal("40.00"))
    assert [e.description for e in repo.recent(u.userId)] == ["Bus", "Tea"]
    assert repo.totals_by_category(u.userId, date(2026, 11, 1), date(2026, 11, 30))[0][1] == Decimal("30.00")


# ---------------------------------------------------------------- 1D Strategy + Adapter
def test_split_strategies_are_interchangeable():
    assert available_modes() == ["custom", "equal"]
    assert isinstance(get_split_strategy("equal"), EqualSplitStrategy)
    assert isinstance(get_split_strategy("custom"), CustomSplitStrategy)
    shares = get_split_strategy("equal").split(Decimal("100.00"), [1, 2, 3], creator_id=1)
    assert shares == {1: Decimal("33.34"), 2: Decimal("33.33"), 3: Decimal("33.33")}
    custom = get_split_strategy("custom").split(Decimal("100.00"), [1, 2], 1, {1: Decimal("70"), 2: Decimal("30")})
    assert custom == {1: Decimal("70.00"), 2: Decimal("30.00")}
    with pytest.raises(SplitError, match="less than the total"):
        get_split_strategy("custom").split(Decimal("100.00"), [1, 2], 1, {1: Decimal("50"), 2: Decimal("30")})
    with pytest.raises(SplitError, match="Unknown split mode"):
        get_split_strategy("percent")


class PlainHasher(PasswordHasher):
    """A fake adapter used only to show the model depends on the interface, not on bcrypt."""

    def hash(self, password):
        return "plain$" + password

    def verify(self, password_hash, password):
        return password_hash == "plain$" + password


def test_password_hasher_adapter_is_swappable(app):
    bcrypt_hasher = BcryptPasswordHasher()
    h = bcrypt_hasher.hash("Secret123")
    assert h.startswith("$2") and bcrypt_hasher.verify(h, "Secret123") and not bcrypt_hasher.verify(h, "nope")
    assert bcrypt_hasher.verify("not-a-hash", "x") is False                # malformed hash never crashes
    previous = set_password_hasher(PlainHasher())
    try:
        u = User(name="T", email="t@example.com")
        u.set_password("Secret123")
        assert u.passwordHash == "plain$Secret123" and u.check_password("Secret123")
    finally:
        set_password_hasher(previous)
