# FinPact — Shared Expense and Budget Tracker

CSAI 203 Introduction to Software Engineering · Zewail City of Science and Technology · Dr. Mohamed Sami Rakha

![CI](https://github.com/Mohammed-Ayman-2023/FinPact/actions/workflows/ci.yml/badge.svg)

## Team

| Member | ID | Phase 5 branch | Requirements |
|---|---|---|---|
| Mohammed Ayman Elboghdadi (representative) | 202300888 | `mohammed/phase5-analytics-devops` | FR-01, FR-02, FR-06, FR-08, FR-18 · Docker, CI, NFR-01, NFR-02 |
| Jumana Mostafa Kamel | 202400369 | `jumana/phase5-budgets` | FR-03, FR-04, FR-05, FR-07, FR-14, FR-15, FR-16, FR-17 · NFR-03 |
| Haneen Abd El-Karim Mohamed | 202401620 | `haneen/phase5-settlements-notifications` | FR-09, FR-10, FR-11, FR-12, FR-13, FR-19, FR-20 · NFR-04, NFR-05 |

## Description

FinPact helps students track their personal spending and split shared bills (rent, trips, dinners) fairly. Users can:
- Record, search and filter their own expenses.
- Set a monthly budget with category limits, and get warnings at 80% and 100%.
- See spending analytics and month-to-month trends.
- Create shared expenses, split them equally or with custom amounts, record payments and settlements, and see who owes whom.

Built with **Python 3.12, Flask 3, MySQL 8, SQLAlchemy, Jinja2, Bootstrap 5 and Chart.js**, following the **MVC** pattern from our SDS.

## Status — Bonus (SRS v2.0)

This is the **bonus state** of the repository (branches `bonus/...`). On top of the Phase 5 delivery it adds:

| Bonus item | Where in the code |
|---|---|
| 1A Blueprints in domain sub-packages | `src/controllers/{auth,expenses,shared,budgets,insights}/` + `register_blueprints()` |
| 1B Application factory `create_app(config_name)` | `src/app.py`, `src/config.py` (Development / Testing / Production), `src/wsgi.py` |
| 1C Repository layer | `src/repositories/` — controllers never import `db` (checked by `tests/test_architecture.py`) |
| 1D Strategy + Adapter | `src/patterns/split_strategy.py` (bill splitting), `src/patterns/password_hasher.py` (Flask-Bcrypt) |
| 2 Five new FRs (FR-21 – FR-25) | profile & password, CSV export, recurring expenses, settlement reminders, activity log |
| 3 test_client suite + ≥ 80 % coverage in CI | `.github/workflows/ci.yml` (`--cov=controllers --cov=repositories --cov-fail-under=80`) |

Documents: [SRS v2.0](docs/CSAI203_SRS_v2_FinPact_Final_202300888.pdf), [Design Document v2.0](docs/CSAI203_Design_v2_FinPact_Final_202300888.pdf), [Bonus Report](docs/CSAI203_BonusReport_FinPact_Final_202300888.pdf), [UML sources](docs/bonus/diagrams/).

## Every functional requirement by MVC layer

| FR | Owner | Model (`src/models`, `src/repositories`) | View (`src/templates`) | Controller (`src/controllers`, `src/forms`) |
|---|---|---|---|---|
| FR-01 Register | Mohammed | `user.py`, `UserRepository` | `auth/register.html` | `auth/routes.py`, `auth_forms.py` |
| FR-02 Log in / out | Mohammed | `user.py` | `auth/login.html` | `auth/routes.py` |
| FR-03 Add expense | Jumana | `personal_expense.py` | `expenses/add.html` | `expenses/routes.py`, `expense_forms.py` |
| FR-04 Edit expense | Jumana | `personal_expense.py` | `expenses/edit.html` | `expenses/routes.py` |
| FR-05 Delete expense | Jumana | `personal_expense.py` | `expenses/delete.html` | `expenses/routes.py` |
| FR-06 History | Mohammed | `ExpenseRepository` | `expenses/history.html` | `expenses/history.py` |
| FR-07 Categories | Jumana | `category.py`, `CategoryRepository` | category selects | `expenses/routes.py` |
| FR-08 Search & filter | Mohammed | `ExpenseRepository` | `expenses/history.html` | `expenses/history.py`, `filter_form.py` |
| FR-09 Create shared expense | Haneen | `shared_expense.py`, `SharedExpenseRepository` | `shared/form.html` | `shared/routes.py`, `shared_expense_forms.py` |
| FR-10 Participants | Haneen | `shared_expense.py` | `shared/form.html`, `shared/detail.html` | `shared/routes.py` |
| FR-11 Split bill | Haneen | `split.py`, `patterns/split_strategy.py` | `shared/form.html`, `static/js/shared_form.js` | `shared/routes.py` |
| FR-12 Payments & debts | Haneen | `payment.py`, `balances.py` | `shared/detail.html` | `shared/routes.py` |
| FR-13 Shared history | Haneen | `shared_expense.py` | `shared/list.html` | `shared/routes.py` |
| FR-14 Monthly budget | Jumana | `budget.py`, `BudgetRepository` | `budgets/index.html`, `budgets/set.html` | `budgets/routes.py`, `budget_forms.py` |
| FR-15 Category limits | Jumana | `category_budget_limit.py`, `LimitRepository` | `budgets/limits.html` | `budgets/routes.py` |
| FR-16 Budget usage | Jumana | `budget_monitor.py` | `dashboard/_budget.html`, `budgets/index.html` | `budgets/routes.py`, `insights/dashboard.py` |
| FR-17 Warnings | Jumana | `budget_notification.py`, `budget_warnings.py`, `NotificationRepository` | `notifications/index.html` | `budgets/notifications.py` |
| FR-18 Analytics | Mohammed | `spending_analytics.py` | `analytics/index.html` | `insights/analytics.py` |
| FR-19 Trends | Haneen | `spending_trends.py` | `trends/index.html` | `insights/trends.py` |
| FR-20 Settlements | Haneen | `settlement.py`, `SettlementRepository` | `shared/detail.html` | `shared/routes.py` |
| FR-21 Account settings (v2.0) | Mohammed | `user.py`, `UserRepository`, `patterns/password_hasher.py` | `auth/profile.html` | `auth/account.py`, `auth_forms.py` |
| FR-22 CSV export (v2.0) | Jumana | `ExpenseRepository` | `expenses/history.html` (button) | `expenses/export.py` |
| FR-23 Recurring expenses (v2.0) | Jumana | `recurring_expense.py`, `RecurringRepository` | `recurring/index.html`, `recurring/add.html` | `expenses/recurring.py`, `recurring_expense_forms.py` |
| FR-24 Settlement reminders (v2.0) | Haneen | `payment_reminder.py`, `ReminderRepository` | `shared/detail.html`, `notifications/index.html` | `shared/routes.py`, `budgets/notifications.py` |
| FR-25 Activity log (v2.0) | Haneen | `shared_activity.py`, `ActivityRepository` | `shared/detail.html` | `shared/routes.py` |

## Phase 5 delivery

All **20 functional requirements (FR-01 to FR-20)** are implemented. **NFR-01 to NFR-05** are verified (`docs/testing/`). The project has **176 automated tests** (83% line coverage), a **Dockerfile + docker-compose**, and a **GitHub Actions** pipeline that runs the tests and builds and checks the Docker image on every push and pull request.

## Project structure (MVC)

```
.github/workflows/ci.yml  CI: tests (pytest + coverage), then Docker build + smoke test
Dockerfile, docker-compose.yml, .dockerignore
docs/                     SRS, SDS, Phase 4 report, Final Report, testing evidence (docs/testing/)
src/
  app.py                  create_app(config_name): config, extensions, Blueprints, error pages, `init-db`
  wsgi.py                 server / Docker entry point: create_app(FLASK_CONFIG)
  config.py               DevelopmentConfig, TestingConfig (SQLite in memory), ProductionConfig
  extensions.py           db, bcrypt, csrf, login manager, server-side sessions (bound in create_app)
  models/                 MODEL       entities and business rules (users, expenses, budgets, shared
                                      expenses, payments, settlements, reminders, activity log, ...)
  repositories/           REPOSITORY  every query and commit the controllers need (Bonus 1C)
  patterns/               Strategy (split rules) and Adapter (password hashing) (Bonus 1D)
  controllers/            CONTROLLER  Blueprints in domain sub-packages (Bonus 1A):
                                      auth/ expenses/ shared/ budgets/ insights/ + access_guard
  forms/                  input validation (WTForms + CSRF)
  templates/              VIEW        Jinja2 pages per feature
  static/                 CSS, JS, Bootstrap and Chart.js (bundled, works offline)
  database/               schema.sql, seed.sql, runner.py
tests/                    pytest suite, performance/ (NFR-01), compat/ (NFR-05)
deployment/               run guide and database setup scripts
requirements.txt  .env.example  pytest.ini
```

## Run with Docker (easiest)

```bash
docker compose up --build
```
Open **https://localhost:5000** (accept the self-signed certificate warning). MySQL is created and filled with demo data automatically. `docker compose down -v` resets the data.

## Run locally (HTTPS)

Requirements: **Python 3.11+** and **MySQL 8** (or MariaDB 10.6+).

```bash
python -m venv venv
venv\Scripts\activate                 # macOS / Linux: source venv/bin/activate
pip install -r requirements.txt
copy .env.example .env                # macOS / Linux: cp .env.example .env  (set your MySQL user/password)
cd src
flask --app "app:create_app('development')" init-db             # database, tables and demo data
flask --app "app:create_app('development')" run --cert=adhoc    # https://127.0.0.1:5000
```

Demo accounts (password `FinPactDemo1`): `mohammed@finpact.com`, `jumana@finpact.com`, `haneen@finpact.com`.

Full guide and common errors: [`deployment/README.md`](deployment/README.md).

## Tests

```bash
pytest                                # from the project root; uses create_app("testing"): SQLite in memory
pytest --cov=controllers --cov=repositories --cov-fail-under=80   # the Bonus 3 gate used in CI
```

## Documents

- [Software Requirements Specification (Phase 2)](docs/CSAI_203_Phase2_SRS_Finpact%20_V1.pdf)
- [Software Design Specification (Phase 3)](docs/CSAI_203_Finpact_SDS_Phase3_s.pdf)
- [Phase 4 report](docs/CSAI203_Phase4_FinPact_Final_202300888.pdf)
- [Final Report (Phase 5)](docs/FinalReport.pdf)
- [SRS v2.0 (bonus)](docs/CSAI203_SRS_v2_FinPact_Final_202300888.pdf) · [Design Document v2.0 (bonus)](docs/CSAI203_Design_v2_FinPact_Final_202300888.pdf) · [Bonus Report](docs/CSAI203_BonusReport_FinPact_Final_202300888.pdf)
- [NFR testing evidence](docs/testing/)
