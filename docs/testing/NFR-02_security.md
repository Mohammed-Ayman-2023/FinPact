# NFR-02 Security — verification checklist

All checks are automated with pytest (`pytest` from the project root).

| Check | How | Evidence (test) | Result |
|---|---|---|---|
| Every protected page requires login (CR-1) | GET each page while logged out → redirect to login | `test_security.py::test_every_page_requires_login` (11 pages), `test_auth.py::test_protected_pages_require_login` | PASS |
| Users only reach their own records (CR-2) | Second user opens/changes another user's expense, bill, notification, budget | `test_expenses.py::test_edit_expense_other_user_forbidden`, `test_delete_expense_other_user_forbidden`, `test_balances.py::test_non_participant_forbidden`, `test_security.py::test_cannot_mark_another_users_notification`, `test_budget_pages_only_show_own_budget`, `test_settlements.py::test_only_receiver_can_confirm` | PASS |
| Passwords stored only as bcrypt hashes | Read the stored value | `test_security.py::test_only_hashes_are_stored`, `test_auth.py::test_register_success_hashes_password` | PASS |
| Same message for wrong email / wrong password | Compare responses | `test_auth.py::test_login_generic_error_message` | PASS |
| New session id on login; session unusable after logout (replay) | Re-send old cookie after logout | `test_auth.py::test_new_session_id_on_login`, `test_logout_invalidates_session` | PASS |
| 30-minute inactivity timeout | Configuration value | `test_auth.py::test_session_lifetime_is_30_minutes` | PASS |
| SQL injection | Injection strings in login and search | `test_auth.py::test_sql_injection_login_fails`, `test_history_search.py::test_sql_injection_keyword_is_plain_text`, `test_security.py::test_injection_text_is_treated_as_data` | PASS |
| CSRF on every form | Flask-WTF `CSRFProtect`; forms carry `csrf_token`; POST without a token is rejected in the running app (the NFR-01 load test had to send the token and Referer) | `src/extensions.py`, `tests/performance/nfr01_load_test.py` | PASS |
| No internal details in errors | Unknown page → friendly page, no traceback or SQL | `test_security.py::test_errors_show_no_internal_details`, `test_smoke.py` | PASS |

**Verdict: PASS.** 100% of unauthenticated and cross-user attempts were rejected, and the records stayed unchanged.
