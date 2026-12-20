# NFR-04 Reliability — calculation, validation, recalculation and failure tests

**Requirement (SRS §3.4.4):**
- Shares always equal the total, and payments never exceed it.
- Balances and budget usage are always computed from current records.
- Multi-record changes run in one transaction.
- A failed operation never shows a success message.

| Kind | Expected result (written before running) | Test | Result |
|---|---|---|---|
| Calculation | 100.00 / 3 → 33.33, 33.33, 33.34 (creator) | `test_split.py::test_equal_split_rounding_leftover_to_creator` | PASS |
| Calculation | Shares = total for all totals × 2–20 people | `test_split.py::test_equal_split_sum_equals_total` | PASS |
| Calculation | Net = paid − share + confirmed sent − confirmed received | `test_balances.py::test_net_balances_formula` | PASS |
| Calculation | Usage %: 1,650 / 2,000 → 82.5 Warning | `test_budget_monitor.py` | PASS |
| Validation | Custom shares ≠ total → rejected with the difference | `test_split.py::test_custom_split_must_equal_total`, `test_shared_expenses.py::test_custom_split_wrong_total_rejected` | PASS |
| Validation | Payments > total → rejected | `test_balances.py::test_payments_cannot_exceed_total` | PASS |
| Validation | Settlement > debt (pending ones included) → rejected | `test_settlements.py::test_amount_above_debt_rejected`, `test_pending_settlements_count_toward_the_limit` | PASS |
| Recalculation | Adding a participant re-splits; shares still equal the total | `test_shared_expenses.py::test_add_participant_resplits` | PASS |
| Recalculation | Pending settlement: balances unchanged; confirmed: both balances change; rejected: unchanged | `test_settlements.py::test_pending_does_not_change_balances_confirm_does`, `test_reject_keeps_history_without_changing_balances` | PASS |
| Recalculation | Budget usage follows add / edit / delete of expenses | `test_budget_monitor.py` | PASS |
| Failure | Creating a bill fails midway → no expense, participant or payment rows | `test_shared_expenses.py::test_create_is_atomic_on_failure` | PASS |
| Failure | Commit fails while confirming a settlement → status stays Pending | `test_settlements.py::test_failed_confirm_changes_nothing` | PASS |
| Failure | Invalid edit → no field changes | `test_expenses.py::test_edit_expense_invalid_changes_nothing` | PASS |

**Verdict: PASS.** All reliability tests pass, and none leaves the database inconsistent.
