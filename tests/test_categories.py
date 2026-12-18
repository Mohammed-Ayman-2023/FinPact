"""FR-07 fixed expense categories. Owner: Jumana Mostafa Kamel.

The first test checks the real MySQL database after `flask --app app init-db`.
It reads the connection from SQLALCHEMY_DATABASE_URI in .env (no password in the code)
and is skipped when MySQL is not running. The other tests use the in-memory test app.
"""
import os

import pymysql
import pytest
from sqlalchemy.engine import make_url

import config  # noqa: F401  (loads .env)

EXPECTED_NAMES = [
    "Food",
    "Transportation",
    "Shopping",
    "Bills",
    "Entertainment",
    "Education",
    "Other"
]


def test_categories_from_database():
    url = os.environ.get("SQLALCHEMY_DATABASE_URI", "")
    if not url.startswith("mysql"):
        pytest.skip("SQLALCHEMY_DATABASE_URI is not a MySQL URL")
    url = make_url(url)

    try:
        connection = pymysql.connect(
            host=url.host or "localhost",
            user=url.username,
            password=url.password or "",
            database=url.database,
            port=url.port or 3306
        )
    except pymysql.MySQLError:
        pytest.skip("MySQL is not running")

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT categoryId, name "
                "FROM expense_categories "
                "ORDER BY categoryId"
            )

            categories = cursor.fetchall()

        assert len(categories) == 7

        actual_names = [category[1] for category in categories]

        assert actual_names == EXPECTED_NAMES

    finally:
        connection.close()


def test_category_dropdown_has_seven_fixed_values(client, logged_in):
    html = client.get("/expenses/add").get_data(as_text=True)
    positions = [html.index(f">{name}</option>") for name in EXPECTED_NAMES]
    assert positions == sorted(positions)          # A-10 order
    assert html.count("<option") == 7


def test_categories_endpoint_returns_fixed_list(client, logged_in):
    data = client.get("/expenses/categories").get_json()
    assert [c["name"] for c in data] == EXPECTED_NAMES


def test_categories_endpoint_requires_login(client):
    response = client.get("/expenses/categories")
    assert response.status_code == 302 and "/auth/login" in response.location
