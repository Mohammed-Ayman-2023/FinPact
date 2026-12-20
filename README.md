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

Every functional requirement has its own files, and each file name says its MVC layer:
**Model** `src/models/<entity>_model.py` · **View** `src/templates/<area>/frNN_<name>_view.html` (a page) or
`_frNN_<name>_view.html` (a section included in a page) · **Controller** `src/controllers/<domain>/frNN_<name>_controller.py`.
Several FR controllers of one domain share a Blueprint from `<domain>_blueprint.py`, so the URLs stay grouped.

| FR | Owner | Model (`src/models`, `src/repositories`) | View (`src/templates`) | Controller (`src/controllers`, `src/forms`) |
|---|---|---|---|---|
| FR-01 Register | Mohammed | `user_model.py`, `UserRepository` | `auth/fr01_register_view.html` | `auth/fr01_register_controller.py`, `auth_forms.py` |
| FR-02 Log in / out | Mohammed | `user_model.py`, `UserRepository` | `auth/fr02_login_view.html` | `auth/fr02_login_logout_controller.py` |
| FR-03 Add expense | Jumana | `personal_expense_model.py`, `ExpenseRepository` | `expenses/fr03_add_expense_view.html` | `expenses/fr03_add_expense_controller.py`, `expense_forms.py` |
| FR-04 Edit expense | Jumana | `personal_expense_model.py`, `ExpenseRepository` | `expenses/fr04_edit_expense_view.html` | `expenses/fr04_edit_expense_controller.py` |
| FR-05 Delete expense | Jumana | `personal_expense_model.py`, `ExpenseRepository` | `expenses/fr05_delete_expense_view.html` | `expenses/fr05_delete_expense_controller.py` |
| FR-06 History | Mohammed | `expense_query_model.py`, `ExpenseRepository` | `expenses/fr06_expense_history_view.html` | `expenses/fr06_expense_history_controller.py` |
| FR-07 Categories | Jumana | `category_model.py`, `CategoryRepository` | `expenses/_fr07_category_select_view.html` | `expenses/fr07_categories_controller.py` |
| FR-08 Search & filter | Mohammed | `expense_query_model.py`, `ExpenseRepository` | `expenses/_fr08_search_filter_view.html` | `expenses/fr08_search_filter_controller.py`, `filter_form.py` |
| FR-09 Create shared expense | Haneen | `shared_expense_model.py`, `SharedExpenseRepository` | `shared/fr09_shared_expense_form_view.html` | `shared/fr09_create_shared_expense_controller.py`, `shared_expense_forms.py` |
| FR-10 Participants | Haneen | `shared_expense_model.py`, `UserRepository` | `shared/_fr10_participant_picker_view.html`, `shared/_fr10_participants_view.html` | `shared/fr10_participants_controller.py` |
| FR-11 Split bill | Haneen | `split_model.py`, `patterns/split_strategy.py` | `shared/_fr11_split_view.html` | `shared/fr11_split_bill_controller.py` |
| FR-12 Payments & debts | Haneen | `payment_model.py`, `balances_model.py` | `shared/_fr12_record_payment_view.html`, `shared/_fr12_who_owes_whom_view.html`, `shared/_fr12_payments_list_view.html`, `shared/_fr12_paid_by_view.html` | `shared/fr12_payments_controller.py` |
| FR-13 Shared history | Haneen | `shared_expense_model.py`, `SharedExpenseRepository` | `shared/fr13_shared_history_view.html`, `shared/fr13_shared_expense_detail_view.html` | `shared/fr13_shared_history_controller.py` |
| FR-14 Monthly budget | Jumana | `budget_model.py`, `BudgetRepository` | `budgets/fr14_monthly_budget_view.html` | `budgets/fr14_monthly_budget_controller.py`, `budget_forms.py` |
| FR-15 Category limits | Jumana | `category_budget_limit_model.py`, `LimitRepository` | `budgets/fr15_category_limits_view.html` | `budgets/fr15_category_limits_controller.py` |
| FR-16 Budget usage | Jumana | `budget_monitor_model.py` | `budgets/fr16_budget_usage_view.html`, `dashboard/_fr16_budget_usage_view.html` | `budgets/fr16_budget_usage_controller.py` |
| FR-17 Warnings | Jumana | `budget_warnings_model.py`, `budget_notification_model.py`, `NotificationRepository` | `notifications/fr17_budget_warnings_view.html`, `dashboard/_fr17_budget_warnings_view.html` | `budgets/fr17_budget_warnings_controller.py` |
| FR-18 Analytics | Mohammed | `spending_analytics_model.py` | `analytics/fr18_spending_analytics_view.html` | `insights/fr18_spending_analytics_controller.py` |
| FR-19 Trends | Haneen | `spending_trends_model.py` | `trends/fr19_spending_trends_view.html` | `insights/fr19_spending_trends_controller.py` |
| FR-20 Settlements | Haneen | `settlement_model.py`, `SettlementRepository` | `shared/_fr20_settlements_view.html` | `shared/fr20_settlements_controller.py` |
| FR-21 Account settings (v2.0) | Mohammed | `user_model.py`, `UserRepository`, `patterns/password_hasher.py` | `auth/fr21_account_settings_view.html` | `auth/fr21_account_settings_controller.py`, `auth_forms.py` |
| FR-22 CSV export (v2.0) | Jumana | `personal_expense_model.py`, `ExpenseRepository` | `expenses/_fr22_csv_export_view.html` | `expenses/fr22_csv_export_controller.py` |
| FR-23 Recurring expenses (v2.0) | Jumana | `recurring_expense_model.py`, `RecurringRepository` | `recurring/fr23_recurring_expenses_view.html`, `recurring/fr23_add_recurring_expense_view.html` | `expenses/fr23_recurring_expenses_controller.py`, `recurring_expense_forms.py` |
| FR-24 Settlement reminders (v2.0) | Haneen | `payment_reminder_model.py`, `ReminderRepository` | `shared/_fr24_settlement_reminders_view.html`, `notifications/_fr24_payment_reminders_view.html` | `shared/fr24_settlement_reminders_controller.py` |
| FR-25 Activity log (v2.0) | Haneen | `shared_activity_model.py`, `ActivityRepository` | `shared/_fr25_activity_log_view.html` | `shared/fr25_activity_log_controller.py` |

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
  models/                 MODEL       <entity>_model.py: entities and business rules (users, expenses,
                                      budgets, shared expenses, payments, settlements, reminders, ...)
  repositories/           REPOSITORY  every query and commit the controllers need (Bonus 1C)
  patterns/               Strategy (split rules) and Adapter (password hashing) (Bonus 1D)
  controllers/            CONTROLLER  Blueprints in domain sub-packages (Bonus 1A): auth/ expenses/
                                      shared/ budgets/ insights/, one frNN_<name>_controller.py per FR
  forms/                  input validation (WTForms + CSRF)
  templates/              VIEW        Jinja2 views, one frNN_<name>_view.html (or _frNN partial) per FR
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
