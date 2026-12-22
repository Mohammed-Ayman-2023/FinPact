# Requirements traceability

Every functional requirement has its own files, and each file name says which MVC layer it belongs to.

| Layer | Naming rule |
|---|---|
| Model | `src/models/<entity>_model.py` |
| View | `src/templates/<area>/frNN_<name>_view.html` for a page, `_frNN_<name>_view.html` for a section included in a page |
| Controller | `src/controllers/<domain>/frNN_<name>_controller.py` |

Controllers of one domain share a Blueprint in `<domain>_blueprint.py`, so their URLs stay grouped. FR-21 to FR-25 were added in version 2.0 of the [SRS](requirements/FinPact_SRS_v2.0.pdf).

## Functional requirements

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
| FR-21 Account settings (new in v2.0) | Mohammed | `user_model.py`, `UserRepository`, `patterns/password_hasher.py` | `auth/fr21_account_settings_view.html` | `auth/fr21_account_settings_controller.py`, `auth_forms.py` |
| FR-22 CSV export (new in v2.0) | Jumana | `personal_expense_model.py`, `ExpenseRepository` | `expenses/_fr22_csv_export_view.html` | `expenses/fr22_csv_export_controller.py` |
| FR-23 Recurring expenses (new in v2.0) | Jumana | `recurring_expense_model.py`, `RecurringRepository` | `recurring/fr23_recurring_expenses_view.html`, `recurring/fr23_add_recurring_expense_view.html` | `expenses/fr23_recurring_expenses_controller.py`, `recurring_expense_forms.py` |
| FR-24 Settlement reminders (new in v2.0) | Haneen | `payment_reminder_model.py`, `ReminderRepository` | `shared/_fr24_settlement_reminders_view.html`, `notifications/_fr24_payment_reminders_view.html` | `shared/fr24_settlement_reminders_controller.py` |
| FR-25 Activity log (new in v2.0) | Haneen | `shared_activity_model.py`, `ActivityRepository` | `shared/_fr25_activity_log_view.html` | `shared/fr25_activity_log_controller.py` |

## Non-functional requirements

| NFR | Topic | Evidence |
|---|---|---|
| NFR-01 | Performance | [JMeter results](testing/NFR-01_performance.md), [test plan](../tests/performance/nfr01_test_plan.jmx) |
| NFR-02 | Security | [Checklist](testing/NFR-02_security.md) |
| NFR-03 | Usability | [Test plan](testing/NFR-03_usability.md); user sessions not recorded yet |
| NFR-04 | Reliability | [Results](testing/NFR-04_reliability.md) |
| NFR-05 | Compatibility | [Results matrix](testing/NFR-05_compatibility.md); Firefox not recorded yet |
