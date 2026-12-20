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

## Status — Final Delivery (Phase 5)

All **20 functional requirements (FR-01 to FR-20)** are implemented. **NFR-01 to NFR-05** are verified (`docs/testing/`). The project has **176 automated tests** (83% line coverage), a **Dockerfile + docker-compose**, and a **GitHub Actions** pipeline that runs the tests and builds and checks the Docker image on every push and pull request.

## Project structure (MVC)

```
.github/workflows/ci.yml  CI: tests (pytest + coverage), then Docker build + smoke test
Dockerfile, docker-compose.yml, .dockerignore
docs/                     SRS, SDS, Phase 4 report, Final Report, testing evidence (docs/testing/)
src/
  app.py                  create_app(): config, extensions, Blueprints, error pages, `init-db` command
  config.py               Config (MySQL) and TestConfig (SQLite in memory)
  extensions.py           db, bcrypt, csrf, login manager, server-side sessions
  models/                 MODEL       users, expenses, categories, budgets, limits, notifications,
                                      shared expenses, payments, settlements, analytics, trends
  controllers/            CONTROLLER  auth, dashboard, expenses, history, shared_expenses, budgets,
                                      notifications, analytics, trends, access_guard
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
pytest                                # from the project root; SQLite in memory, MySQL not needed
pytest --cov=src --cov-report=term    # with coverage
```

## Documents

- [Software Requirements Specification (Phase 2)](docs/CSAI_203_Phase2_SRS_Finpact%20_V1.pdf)
- [Software Design Specification (Phase 3)](docs/CSAI_203_Finpact_SDS_Phase3_s.pdf)
- [Phase 4 report](docs/CSAI203_Phase4_TeamXX_202300888.pdf)
- [Final Report (Phase 5)](docs/FinalReport.pdf)
- [NFR testing evidence](docs/testing/)
