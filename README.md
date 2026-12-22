<div align="center">

# FinPact

**Track your own spending. Split shared bills fairly. Always know who owes whom.**

[![CI](https://github.com/Mohammed-Ayman-2023/FinPact/actions/workflows/ci.yml/badge.svg)](https://github.com/Mohammed-Ayman-2023/FinPact/actions/workflows/ci.yml)
![Python 3.12](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![Flask 3](https://img.shields.io/badge/Flask-3-000000?logo=flask&logoColor=white)
![MySQL 8](https://img.shields.io/badge/MySQL-8-4479A1?logo=mysql&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-ready-2496ED?logo=docker&logoColor=white)
[![License: MIT](https://img.shields.io/badge/License-MIT-green)](LICENSE)

[Quick start](#quick-start) · [Features](#features) · [Architecture](#architecture) · [Testing](#testing) · [Documentation](docs/README.md)

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/screenshots/dashboard_dark.png">
  <img src="docs/screenshots/dashboard.png" alt="FinPact dashboard with monthly spending, budget usage, category chart and shared balances" width="850">
</picture>

</div>

## About

FinPact is a web app for students, roommates and friends who share costs. It keeps personal expenses, monthly budgets and shared bills in one place, so nobody needs a spreadsheet to work out who paid for dinner.

FinPact only records expenses and balances. It never moves money and never asks for bank details.

## Features

| | |
|---|---|
| **Personal expenses** | Add, edit, search and filter expenses, set up monthly recurring ones, and export to CSV |
| **Shared bills** | Split a bill between 2 to 20 people, equally or with custom amounts |
| **Who owes whom** | Balances come from the recorded payments. A settlement counts only after the person who received it confirms |
| **Budgets** | Set a monthly budget and category limits, with warnings at 80% and 100% |
| **Insights** | See spending by category, compare two months and follow a six-month trend |
| **Reminders and history** | Remind people who owe you, at most once every 24 hours, and see an activity log for each bill |
| **Any screen** | Responsive layout for phone, tablet and desktop, with light and dark themes |

## Screenshots

| Shared bill: shares, balances and activity | Budgets and category limits |
|---|---|
| <img src="docs/screenshots/shared_expense.png" alt="Shared expense page" width="420"> | <img src="docs/screenshots/budgets.png" alt="Monthly budget page" width="420"> |
| **Spending by category** | **Monthly trends** |
| <img src="docs/screenshots/analytics.png" alt="Spending analytics page" width="420"> | <img src="docs/screenshots/trends.png" alt="Spending trends page" width="420"> |

<p align="center">
  <img src="docs/screenshots/dashboard_phone.png" alt="Dashboard on a phone" width="230">
  &nbsp;&nbsp;
  <img src="docs/screenshots/expenses_phone.png" alt="Expense history on a phone" width="230">
</p>

More in [docs/screenshots](docs/screenshots/).

## Quick start

You need [Docker](https://www.docker.com/products/docker-desktop/).

```bash
git clone https://github.com/Mohammed-Ayman-2023/FinPact.git
cd FinPact
docker compose up --build
```

Open **https://localhost:5000** and accept the certificate warning (the local certificate is self-signed). The database is created and filled with demo data on the first start.

| Demo account | Password |
|---|---|
| `mohammed@finpact.com` | `FinPactDemo1` |
| `jumana@finpact.com` | `FinPactDemo1` |
| `haneen@finpact.com` | `FinPactDemo1` |

To delete the data and start fresh, run `docker compose down -v`.

> The Compose file is meant for local use. Before you host FinPact anywhere, set your own `SECRET_KEY` and database passwords, and remove the demo accounts.

<details>
<summary><b>Run without Docker</b></summary>

You need Python 3.11 or newer, and MySQL 8 or MariaDB 10.6 or newer.

```bash
python -m venv venv
source venv/bin/activate              # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env                  # Windows: copy .env.example .env
```

Put your secret key and MySQL login in `.env`, then:

```bash
cd src
flask --app "app:create_app('development')" init-db
flask --app "app:create_app('development')" run --cert=adhoc
```

The [setup guide](deployment/README.md) covers each step and the common errors.

</details>

## Architecture

FinPact follows **MVC** on Flask, with a repository layer between the controllers and the database.

<p align="center">
  <img src="docs/diagrams/fig1_system_architecture.png" alt="FinPact system architecture" width="760">
</p>

- **Application factory:** `create_app()` builds the app for development, testing or production.
- **Blueprints by domain:** `auth`, `expenses`, `shared`, `budgets` and `insights`.
- **Repositories:** controllers never touch the database, and a test fails the build if one does.
- **Strategy and Adapter:** split rules and password hashing can be replaced without changing the models.

```
src/
  app.py, config.py, wsgi.py    application factory, settings, server entry point
  models/                       entities and business rules
  templates/, static/           views, styles and scripts
  controllers/                  one controller file per requirement, grouped by domain
  repositories/                 database queries
  forms/, patterns/             input validation, Strategy and Adapter
  database/                     schema and demo data
tests/                          pytest suite, JMeter load test, responsive checks
docs/                           requirements, design, reports, diagrams, test evidence
deployment/                     setup guide and scripts
```

File names carry the requirement number, for example `fr11_split_bill_controller.py`. The [traceability table](docs/TRACEABILITY.md) maps all 25 requirements to their model, view and controller.

**Built with** Python, Flask, SQLAlchemy, MySQL, Jinja2, Bootstrap 5 and Chart.js.

## Testing

```bash
pytest
```

The tests use an in-memory database, so they don't need MySQL. GitHub Actions runs them and builds the Docker image on every push and pull request.

| Check | Result |
|---|---|
| Automated tests | 218 tests in 23 files (one runs only with a live MySQL server) |
| Coverage | 91% of controllers and repositories; the build fails below 80% |
| Load test (Apache JMeter) | 10 users at once, 4,000 requests, 0 errors, 95% of requests within 0.43 s for every operation |
| Security | Login required, per-user access, CSRF, SQL injection and session replay are all tested; passwords are stored as bcrypt hashes |
| Responsive layout | Checked in Chromium at 4 screen sizes, from 360 × 640 to 1920 × 1080 |

Not done yet: the [usability sessions](docs/testing/NFR-03_usability.md) with real users and the [Firefox check](docs/testing/NFR-05_compatibility.md). The evidence for everything else is in [docs/testing](docs/testing/).

## Documentation

| Document | |
|---|---|
| Software Requirements Specification v2.0 | [PDF](docs/requirements/FinPact_SRS_v2.0.pdf) |
| Design Document v2.0 | [PDF](docs/design/FinPact_Design_v2.0.pdf) |
| Final Report | [PDF](docs/reports/FinPact_Final_Report.pdf) |
| Architecture and Bonus Report | [PDF](docs/reports/FinPact_Architecture_and_Bonus_Report.pdf) |

Word versions, draw.io sources and earlier versions are in the [documentation index](docs/README.md).

## Team

| Member | Main areas |
|---|---|
| **Mohammed Ayman Elboghdadi** | Accounts and security, expense history and search, analytics, dashboard, Docker and CI |
| **Jumana Mostafa Kamel** | Personal expenses and categories, budgets, limits and warnings, CSV export, recurring expenses |
| **Haneen Abd El-Karim Mohamed** | Shared expenses, splitting, payments and settlements, trends, reminders, activity log |

FinPact was built for CSAI 203, Introduction to Software Engineering, at Zewail City of Science, Technology and Innovation (Fall 2026), taught by Dr. Mohamed Sami Rakha.

## Contributing

Found a bug or have an idea? [Open an issue](https://github.com/Mohammed-Ayman-2023/FinPact/issues). For code changes, fork the repository, create a branch, add a test, and open a pull request. CI must pass before it is merged.

## License

FinPact is released under the [MIT License](LICENSE). The bundled copies of Bootstrap, Bootstrap Icons and Chart.js are also MIT-licensed, and their license files are in `src/static/vendor/`.
