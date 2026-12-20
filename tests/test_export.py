"""FR-22 (bonus): export personal expenses to CSV. Owner: Jumana Mostafa Kamel."""
import csv
import io
from datetime import date


def rows(response):
    text = response.get_data(as_text=True).lstrip("\ufeff")
    return list(csv.reader(io.StringIO(text)))


def test_export_lists_only_my_expenses(client, logged_in, user_factory, expense_factory):
    other = user_factory("Other", "other@example.com")
    expense_factory(logged_in, "25.50", date(2026, 11, 3), 1, "Lunch")
    expense_factory(other, "99.00", date(2026, 11, 3), 1, "Not mine")
    r = client.get("/expenses/export.csv")
    assert r.status_code == 200 and r.mimetype == "text/csv"
    assert "attachment" in r.headers["Content-Disposition"] and ".csv" in r.headers["Content-Disposition"]
    data = rows(r)
    assert data[0] == ["Date", "Category", "Description", "Amount"]
    assert data[1][0] == "2026-11-03" and data[1][2] == "Lunch" and data[1][3] == "25.50"
    assert len(data) == 2


def test_export_uses_the_history_filters(client, logged_in, expense_factory):
    expense_factory(logged_in, "10.00", date(2026, 10, 1), 1, "October")
    expense_factory(logged_in, "20.00", date(2026, 11, 1), 2, "November")
    data = rows(client.get("/expenses/export.csv?date_from=2026-11-01&date_to=2026-11-30"))
    assert [r[2] for r in data[1:]] == ["November"]


def test_export_blocks_spreadsheet_formulas(client, logged_in, expense_factory):
    expense_factory(logged_in, "5.00", date(2026, 11, 1), 1, "=HYPERLINK(\"http://x\")")
    data = rows(client.get("/expenses/export.csv"))
    assert data[1][2].startswith("'=")


def test_export_needs_login_and_valid_filters(client, logged_in):
    assert client.get("/expenses/export.csv?date_from=2026-12-01&date_to=2026-11-01").status_code == 400
    client.post("/auth/logout")
    assert client.get("/expenses/export.csv").status_code == 302
