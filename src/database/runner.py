"""Runs schema.sql / seed.sql through PyMySQL, so the mysql command-line client is not needed.

Used by `flask --app "app:create_app('development')" init-db`. Owner: Jumana Mostafa Kamel.
"""
import os

import pymysql
from sqlalchemy.engine import make_url

HERE = os.path.dirname(os.path.abspath(__file__))


def split_statements(sql_text):
    """Split a .sql file on ';' at line ends, skipping comment lines."""
    lines = [ln for ln in sql_text.splitlines() if not ln.strip().startswith("--")]
    statements, current = [], []
    for line in lines:
        current.append(line)
        if line.rstrip().endswith(";"):
            stmt = "\n".join(current).strip().rstrip(";").strip()
            if stmt:
                statements.append(stmt)
            current = []
    return statements


def run_sql_files(database_url, filenames):
    url = make_url(database_url)
    conn = pymysql.connect(
        host=url.host or "localhost",
        port=url.port or 3306,
        user=url.username,
        password=url.password or "",
        charset="utf8mb4",
        autocommit=True,
    )
    try:
        with conn.cursor() as cur:
            for name in filenames:
                with open(os.path.join(HERE, name), encoding="utf-8") as f:
                    for stmt in split_statements(f.read()):
                        cur.execute(stmt)
    finally:
        conn.close()
