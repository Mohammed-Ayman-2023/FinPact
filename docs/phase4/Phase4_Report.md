::: {custom-style="Subtitle"}
Zewail City of Science, Technology and Innovation

University of Science and Technology

School of Computational Sciences and Artificial Intelligence

CSAI 203 - Fall 2026

Introduction to Software Engineering
:::

::: {custom-style="Title"}
FinPact
:::

::: {custom-style="Subtitle"}
Phase 4: Core Functionality Implementation

Implementation and Traceability Report
:::

::: {custom-style="Author"}
**Team Number:** \_\_\_\_\_

**Team Members:**

Mohammed Ayman Elboghdadi — 202300888 (Representative)

Jumana Mostafa Kamel — 202400369

Haneen Abd El-Karim Mohamed — 202401620

**Representative Contact info:** s-mohammed.elboghdadi@zewailcity.edu.eg

December 2026
:::

```{=openxml}
<w:p><w:r><w:br w:type="page"/></w:r></w:p>
```

# 1. Summary

The FinPact prototype implements **12 functional requirements (FR-01 to FR-12)** from our SRS (Phase 2), using the design in our SDS (Phase 3). The course asks for at least 10.

The 12 requirements cover:

- **Accounts:** register, log in, log out, a 30-minute session timeout, and access control.
- **Personal expenses:** add, edit, delete, fixed categories, history, and search and filter.
- **Shared expenses:** create, add participants by email, equal or custom split, payments, and who owes whom.

The app is built with Python, Flask, MySQL, SQLAlchemy, Jinja2 and Bootstrap 5. It runs locally over HTTPS (`flask --app app run --cert=adhoc`).

An automated suite of **106 pytest tests** checks every implemented requirement and the related constraints (CR-1 to CR-4, NFR-02, NFR-04). All of them pass.

FR-08 (search and filter) was not in the Phase 4 plan of SRS §2.9 (FR-01–FR-07, FR-09–FR-12). We added it so each member owns four requirements and the prototype has 12.

# 2. MVC in the source tree

The folder structure follows SDS §4.1.2, so the three MVC layers are visible in the code:

```
src/
  app.py         create_app(): config, extensions,
                 Blueprints, error pages, init-db
  models/        MODEL: user, category,
                 personal_expense, expense_query,
                 shared_expense, split, payment,
                 balances, settlement
  controllers/   CONTROLLER: auth, dashboard,
                 history, access_guard, expenses,
                 shared_expenses
  forms/         input validation (WTForms, CSRF)
  templates/     VIEW: base.html, auth/,
                 dashboard/, expenses/, shared/,
                 errors/
  static/        css/, js/, vendor/ (Bootstrap)
  database/      schema.sql, seed.sql, runner.py
tests/           pytest suite
deployment/      run guide, database scripts
docs/            SRS, SDS, this report
```

**Request flow (SDS Figure 2, MVC-01).** Each request goes through the same steps:

1. The browser sends a request to a Blueprint route (the Controller).
2. The route checks that the user is logged in (CR-1) and owns the record (CR-2).
3. It validates the input with a WTForms form.
4. It calls the Model, which applies the business rules (CR-3, SDS Table 7) and saves through SQLAlchemy in one transaction (NFR-04).
5. The Controller renders a Jinja2 template (the View) with a success or error message (CR-4).

Views never calculate money values, and Models never build HTML (SDS Table 6).

# 3. Traceability of implemented requirements

Branches: Mohammed → `mohammed/accounts-history`, Jumana → `jumana/personal-expenses` (and `jumana/fr07-categories`), Haneen → `haneen/shared-expenses`. All paths are relative to `src/`.

| FR    | Requirement   | Owner    | Model (`models/`)                         | Controller (`controllers/`) · View (`templates/`)                      | Tests (`tests/`)                             |
|--------|-------------|-----------|----------------------|------------------------------|----------------|
| FR-01 | Register           | Mohammed | `user.py`                                 | `auth.py` (register), `forms/auth_forms.py` · `auth/register.html`    | `test_auth.py`                               |
| FR-02 | Log in / log out   | Mohammed | `user.py`                                 | `auth.py` (login, logout), `access_guard.py` · `auth/login.html`      | `test_auth.py`                               |
| FR-03 | Add expense        | Jumana   | `personal_expense.py`                     | `expenses.py` (add_expense), `forms/expense_forms.py` · `expenses/add.html` | `test_expenses.py`, `test_expense_validation.py` |
| FR-04 | Edit expense       | Jumana   | `personal_expense.py`                     | `expenses.py` (edit_expense) · `expenses/edit.html`                   | `test_expenses.py`                           |
| FR-05 | Delete expense     | Jumana   | `personal_expense.py`                     | `expenses.py` (confirm_delete_expense, delete_expense) · `expenses/delete.html` | `test_expenses.py`                   |
| FR-06 | Expense history    | Mohammed | `expense_query.py` (history_for)          | `history.py` · `expenses/history.html`                                 | `test_history_search.py`                     |
| FR-07 | Categories         | Jumana   | `category.py`                             | `expenses.py` (get_categories), `forms/expense_forms.py` (category_choices) · dropdown | `test_categories.py`            |
| FR-08 | Search and filter  | Mohammed | `expense_query.py` (search, count_and_total) | `history.py`, `forms/filter_form.py` · `expenses/history.html`     | `test_history_search.py`                     |
| FR-09 | Create shared      | Haneen   | `shared_expense.py` (create_with_participants, update_details, can_edit) | `shared_expenses.py` (create, edit, detail) · `shared/form.html`, `shared/list.html` | `test_shared_expenses.py` |
| FR-10 | Participants       | Haneen   | `shared_expense.py` (add / remove participant) | `shared_expenses.py` (lookup, add, remove) · `shared/form.html`, `static/js/shared_form.js` | `test_shared_expenses.py` |
| FR-11 | Equal / custom split | Haneen | `split.py`                                | `shared_expenses.py` · split controls in `shared/form.html`           | `test_split.py`, `test_shared_expenses.py`   |
| FR-12 | Payments and debts | Haneen   | `payment.py`, `balances.py`, `settlement.py` | `shared_expenses.py` (add_payment), `dashboard.py` · `shared/detail.html`, `dashboard/index.html` | `test_balances.py` |

**Shared work.**

- **Mohammed:** project skeleton — `app.py`, `config.py`, `extensions.py`, `base.html`, error pages, `README.md`.
- **Jumana:** database schema and seed data (`src/database/`).
- **Haneen:** test fixtures (`tests/conftest.py`, `pytest.ini`) and the run guide (`deployment/`).

# 4. Constraints and non-functional requirements covered

| Requirement | How it is met | Evidence (tests) |
|------------------|------------------------------------------|----------------------------------------|
| CR-1 Login required | `@login_required` on every route except Register and Login | `test_protected_pages_require_login` (10 pages), `test_categories_endpoint_requires_login` |
| CR-2 Own data only | Jumana's `get_owned_expense`; `access_guard.get_member_or_404` for shared bills → 403 "Access denied" | `test_edit_expense_other_user_forbidden`, `test_delete_expense_other_user_forbidden`, `test_non_participant_forbidden`, `test_search_only_own_expenses`, `test_shared_list_shows_only_my_bills` |
| CR-3 Money values | 0.01–1,000,000.00 with at most 2 decimals, checked in the forms and again in the `PersonalExpense` model; `Decimal` everywhere; DB `CHECK` constraints | `test_add_expense_invalid_amounts` (6 cases), `test_expense_validation.py` (9) |
| CR-4 Messages, no partial changes | flash message after every action; `rollback()` on any failure | `test_edit_expense_invalid_changes_nothing`, `test_create_is_atomic_on_failure` |
| NFR-02 Security | bcrypt hashes; generic login error; new session id on login; server-side sessions deleted on logout; CSRF on every form; ORM queries only; error pages show no internal details | `test_register_success_hashes_password`, `test_login_generic_error_message`, `test_logout_invalidates_session` (cookie replay), `test_sql_injection_login_fails`, `test_sql_injection_keyword_is_plain_text`, `test_app_starts_and_unknown_page_is_friendly` |
| NFR-04 Money integrity | shares always equal the total; payments never exceed it; multi-row changes run in one transaction | `test_equal_split_sum_equals_total` (all totals × 2–20 people), `test_custom_split_must_equal_total`, `test_payments_cannot_exceed_total`, `test_create_is_atomic_on_failure` |

# 5. Database

`src/database/schema.sql` creates all 10 tables from SDS Table 9 (figures SCH-01 and SCH-02), using the SRS column names. It defines:

- Primary and foreign keys, with the delete rules from the SDS.
- UNIQUE constraints on email and on (shared expense, participant).
- CHECK constraints on money ranges, warning thresholds and settlement parties.
- An index on every foreign key.

The budget, warning and settlement tables are created now so that the database matches the SDS, but their features belong to Phase 5. The FR-12 balance formula already reads confirmed settlements.

`seed.sql` adds:

- The 7 fixed categories.
- 3 demo users (bcrypt hashes only).
- 30 personal expenses.
- 3 shared expenses: an equal split of 100.00 into 33.34 (creator) / 33.33 / 33.33, a custom split of 300.00, and one open bill that shows who owes whom.

`flask --app app init-db` runs both files.

# 6. Not implemented yet (Phase 5)

| Item | Status / plan |
|-----------------------------------|-----------------------------------------------------------------|
| FR-13 Edit a shared expense after a settlement | Editing is already locked after the first confirmed settlement; the settlement flow comes in Phase 5 |
| FR-14 – FR-17 Monthly budgets, category limits, recalculation, 80 % / 100 % warnings | Tables are created; the add-expense flow has a place for the budget check |
| FR-18, FR-19 Spending analytics and trends | — |
| FR-20 Settlements (record, confirm, reject) | Table and model exist; balances already include confirmed settlements |
| Dockerfile, GitHub Actions (tests and Docker build on push and PR), final report | Phase 5 deliverables |

# 7. Running and testing

The full guide is in `deployment/README.md`:

1. `pip install -r requirements.txt`
2. Copy `.env.example` to `.env`.
3. `cd src`
4. `flask --app app init-db`
5. `flask --app app run --cert=adhoc`
6. Open `https://127.0.0.1:5000`.

Demo login: `mohammed@finpact.com` / `FinPactDemo1`.

**Test result** (`pytest` from the project root): **106 passed**. The suite uses an in-memory SQLite database, so it needs no MySQL. One extra test, `test_categories_from_database`, checks the real MySQL database when it is running.

| Test file | Tests | Owner |
|-------------------------------|------|-------------|
| `test_smoke.py` | 2 | Mohammed |
| `test_auth.py` | 25 | Mohammed |
| `test_history_search.py` | 12 | Mohammed |
| `test_expenses.py` | 18 | Jumana |
| `test_expense_validation.py` | 9 | Jumana |
| `test_categories.py` | 4 | Jumana |
| `test_shared_expenses.py` | 19 | Haneen |
| `test_split.py` | 8 | Haneen |
| `test_balances.py` | 9 | Haneen |

We also ran the schema and seed scripts twice in a row on a MySQL-compatible server, and walked through every feature in a browser over HTTPS (screenshots in the appendix).

# 8. Git workflow

- **Branches:** each member works on their own branch, and the work is tracked in GitHub issues under the milestone *Phase 4 — Core Functionality Prototype*.
- **Commits:** each commit message refers to its issue, for example `feat(models): add ordered category query (Refs #6)`.
- **Merging:** each member opens a pull request into `main`, a teammate reviews it, and it is merged. Branches are kept after merging.
- **Submission:** the zip is made from `main`, so it matches the repository.

| Branch | Pull request(s) | Merged |
|------------------------------|------------------|--------|
| `mohammed/accounts-history`, `mohammed/project-docs` | #19, #20, #21, #\_\_ | ☐ |
| `jumana/fr07-categories`, `jumana/personal-expenses` | #22, #\_\_ | ☐ |
| `haneen/shared-expenses` | #23, #\_\_ | ☐ |

# Appendix: Screenshots

![FR-01 — registration rejects a password without a digit](screenshots/fr01_register_error.png){width=70%}

![FR-02 — one message for any wrong email or password](screenshots/fr02_login_error.png){width=70%}

![Dashboard — month total, "You owe" and "You are owed" (FR-12)](screenshots/fr12_dashboard.png){width=95%}

![FR-03 / FR-07 — add expense with the fixed category list](screenshots/fr03_fr07_add_form.png){width=80%}

![FR-03 — CR-3 check: at most two decimal places](screenshots/fr03_add_error.png){width=80%}

![FR-04 — edit form, pre-filled](screenshots/fr04_edit_form.png){width=80%}

![FR-05 — delete confirmation page (Cancel changes nothing)](screenshots/fr05_delete_confirm.png){width=80%}

![FR-06 — history, newest first, with count and total](screenshots/fr06_history.png){width=95%}

![FR-08 — keyword and date filters](screenshots/fr08_search.png){width=95%}

![FR-08 — "Min must not be greater than Max"](screenshots/fr08_invalid_range.png){width=95%}

![CR-2 — opening another user's expense](screenshots/cr2_access_denied.png){width=70%}

![FR-10 / FR-11 — participant lookup by exact email and the custom split helper](screenshots/fr11_custom_remaining.png){width=75%}

![FR-11 — a custom split that does not equal the total is rejected](screenshots/fr11_custom_rejected.png){width=75%}

![FR-09 / FR-11 — equal split of 100.00 among 3: leftover piaster to the creator](screenshots/fr09_fr11_created_equal.png){width=95%}

![FR-12 — payment recorded; who owes whom updates](screenshots/fr12_payment_recorded.png){width=95%}

![FR-12 — an open bill from the demo data](screenshots/fr12_detail_bill3.png){width=95%}
