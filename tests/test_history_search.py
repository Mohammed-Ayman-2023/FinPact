"""FR-06 history and FR-08 search/filter. Owner: Mohammed Ayman."""
import re
from datetime import date, timedelta

import pytest

# Runs once Jumana's PersonalExpense model is on main (history needs it).
pytest.importorskip("models.personal_expense")


def test_history_shows_only_own_expenses(client, user_factory, login, expense_factory):
    me = user_factory(email="me@example.com")
    other = user_factory(email="other@example.com")
    expense_factory(me, description="mine")
    expense_factory(other, description="secret of other")
    login("me@example.com")
    html = client.get("/expenses/").get_data(as_text=True)
    assert "mine" in html and "secret of other" not in html


def test_history_sorted_newest_first(client, logged_in, expense_factory):
    expense_factory(logged_in, day=date(2026, 10, 1), description="exp-older-row")
    expense_factory(logged_in, day=date(2026, 11, 1), description="exp-newer-row")
    html = client.get("/expenses/").get_data(as_text=True)
    assert html.index("exp-newer-row") < html.index("exp-older-row")


def test_history_paginates_20(client, logged_in, expense_factory):
    start = date(2026, 1, 1)
    for i in range(45):
        expense_factory(logged_in, day=start + timedelta(days=i), description=f"item-{i:02d}")
    page1 = client.get("/expenses/").get_data(as_text=True)
    page3 = client.get("/expenses/?page=3").get_data(as_text=True)
    assert page1.count("item-") == 20 and "45 expenses" in page1
    assert page3.count("item-") == 5


def test_history_empty_state(client, logged_in):
    html = client.get("/expenses/").get_data(as_text=True)
    assert "No expenses recorded yet" in html and "/expenses/add" in html


def test_search_keyword_case_insensitive(client, logged_in, expense_factory):
    expense_factory(logged_in, description="uber to campus")
    expense_factory(logged_in, description="groceries")
    html = client.get("/expenses/?q=UBER").get_data(as_text=True)
    assert "uber to campus" in html and "groceries" not in html
    assert "1 expense found" in html


def test_filters_combined_with_and(client, logged_in, expense_factory):
    expense_factory(logged_in, "50.00", date(2026, 11, 5), 1, "nov food")
    expense_factory(logged_in, "50.00", date(2026, 10, 5), 1, "oct food")
    expense_factory(logged_in, "50.00", date(2026, 11, 6), 2, "nov taxi")
    expense_factory(logged_in, "500.00", date(2026, 11, 7), 1, "nov big food")
    html = client.get("/expenses/?categories=1&date_from=2026-11-01&max_amount=100").get_data(as_text=True)
    assert "nov food" in html
    assert "oct food" not in html and "nov taxi" not in html and "nov big food" not in html
    assert "total 50.00 EGP" in html


def test_multiple_categories(client, logged_in, expense_factory):
    expense_factory(logged_in, category_id=1, description="food one")
    expense_factory(logged_in, category_id=2, description="taxi one")
    expense_factory(logged_in, category_id=3, description="shop one")
    html = client.get("/expenses/?categories=1&categories=2").get_data(as_text=True)
    assert "food one" in html and "taxi one" in html and "shop one" not in html


def test_invalid_ranges_rejected(client, logged_in, expense_factory):
    expense_factory(logged_in, description="still listed")
    html = client.get("/expenses/?date_from=2026-12-01&date_to=2026-11-01").get_data(as_text=True)
    assert "must not be after" in html and "still listed" in html
    html = client.get("/expenses/?min_amount=100&max_amount=10").get_data(as_text=True)
    assert "must not be greater" in html


def test_search_only_own_expenses(client, user_factory, login, expense_factory):
    me = user_factory(email="me@example.com")
    other = user_factory(email="other@example.com")
    expense_factory(other, description="coffee other")
    expense_factory(me, description="coffee mine")
    login("me@example.com")
    html = client.get("/expenses/?q=coffee").get_data(as_text=True)
    assert "coffee mine" in html and "coffee other" not in html


def test_no_results_message(client, logged_in, expense_factory):
    expense_factory(logged_in, description="lunch")
    assert "No results found" in client.get("/expenses/?q=zzz").get_data(as_text=True)


def test_sql_injection_keyword_is_plain_text(client, logged_in, expense_factory):
    expense_factory(logged_in, description="lunch")
    html = client.get("/expenses/?q=%25' OR 1=1 --").get_data(as_text=True)
    assert "No results found" in html and "lunch" not in html.split('id="summary"')[1]


def test_pagination_keeps_filters(client, logged_in, expense_factory):
    for i in range(25):
        expense_factory(logged_in, description=f"taxi {i}", category_id=2)
    html = client.get("/expenses/?categories=2").get_data(as_text=True)
    assert re.search(r'href="[^"]*page=2[^"]*categories=2|href="[^"]*categories=2[^"]*page=2', html)
