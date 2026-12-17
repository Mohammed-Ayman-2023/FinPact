# FinPact — Shared Expense and Budget Tracker

CSAI 203 Introduction to Software Engineering · Zewail City of Science and Technology · Dr. Mohamed Sami Rakha

## Team

| Member | ID | Phase 4 branch | Requirements |
|---|---|---|---|
| Mohammed Ayman Elboghdadi (representative) | 202300888 | `mohammed/accounts-history` | FR-01, FR-02, FR-06, FR-08 |
| Jumana Mostafa Kamel | 202400369 | `jumana/personal-expenses` | FR-03, FR-04, FR-05, FR-07 |
| Haneen Abd El-Karim Mohamed | 202401620 | `haneen/shared-expenses` | FR-09, FR-10, FR-11, FR-12 |

## Description

FinPact is a web app that helps students track personal spending and split shared bills (rent, trips, dinners) fairly.
Users record and search their own expenses, create shared expenses with friends, split them equally or with custom amounts,
record who paid, and see at a glance who owes whom. Budgets, warnings, analytics and settlements come in Phase 5.

Built with **Python 3.11+, Flask 3, MySQL 8, SQLAlchemy, Jinja2 and Bootstrap 5**, following the **MVC** pattern from our SDS.

## Phase 4 status — Core Functionality Prototype

12 functional requirements are implemented and tested (FR-01 to FR-12). See the traceability report in
[`docs/CSAI203_Phase4_TeamXX_202300888.pdf`](docs/CSAI203_Phase4_TeamXX_202300888.pdf).

## Project structure (MVC)

```
docs/                     SRS (Phase 2), SDS (Phase 3), Phase 4 report
src/
  app.py                  create_app(): config, extensions, Blueprints, error pages, `init-db` command
  config.py               Config (MySQL) and TestConfig (SQLite in memory)
  extensions.py           db, bcrypt, csrf, login manager, server-side sessions
  models/                 MODEL       User, ExpenseCategory, PersonalExpense, SharedExpense, PaymentRecord, ...
  controllers/            CONTROLLER  auth, dashboard, history, access_guard, expenses, shared_expenses
  forms/                  input validation (WTForms + CSRF)
  templates/              VIEW        Jinja2 pages: auth/, dashboard/, expenses/, shared/, errors/
  static/                 CSS, JS, Bootstrap (bundled, works offline)
  database/               schema.sql, seed.sql, runner.py (`flask --app app init-db`)
tests/                    pytest suite
deployment/               run guide and database setup scripts
requirements.txt  .env.example  pytest.ini
```

## Setup and run (local, HTTPS)

Requirements: **Python 3.11+** and **MySQL 8** (or MariaDB 10.6+) running on your machine.

```bash
# 1. Python environment
python -m venv venv
venv\Scripts\activate                 # macOS / Linux: source venv/bin/activate
pip install -r requirements.txt

# 2. Settings
copy .env.example .env                # macOS / Linux: cp .env.example .env
#    then edit SQLALCHEMY_DATABASE_URI in .env with your MySQL user and password

# 3. Database (creates the `finpact` database, all tables, and demo data)
cd src
flask --app app init-db

# 4. Run
flask --app app run --cert=adhoc
```

Open **https://127.0.0.1:5000** and accept the browser warning (the certificate is self-signed).

Demo accounts (password `FinPactDemo1`): `mohammed@finpact.com`, `jumana@finpact.com`, `haneen@finpact.com`.

Full guide, MySQL user setup and common errors: [`deployment/README.md`](deployment/README.md).

## Working on a feature before the other parts are merged

Each feature is its own Blueprint module. `src/app.py` registers a feature as soon as its files exist,
and navbar links and Dashboard cards appear by themselves, so nobody has to edit shared files.

Without the MySQL schema files you can still run the app on SQLite:

```bash
# in .env
SQLALCHEMY_DATABASE_URI=sqlite:///finpact_dev.db
SESSION_COOKIE_SECURE=false
# then, inside src/
flask --app app create-tables
flask --app app run
```

## Tests

```bash
pytest            # from the project root; uses SQLite in memory, MySQL is not needed
```

## Documents

- [Software Requirements Specification (Phase 2)](docs/CSAI_203_Phase2_SRS_Finpact%20_V1.pdf)
- [Software Design Specification (Phase 3)](docs/CSAI_203_Finpact_SDS_Phase3_s.pdf)
- [Phase 4 traceability report](docs/CSAI203_Phase4_TeamXX_202300888.pdf)
