# NFR-01 Performance — results

**Requirement (SRS §3.4.1):** with 10 concurrent users and the SRS data scale, 95% of requests for each operation finish within 3 seconds.

| Item | Value |
|---|---|
| Data | 100 users, 1,030 personal expenses for the test user, 103 shared expenses (`tests/performance/seed_perf.py`) |
| Load | 10 concurrent users × 100 loops × 4 operations = 4,000 requests |
| Tool | `tests/performance/nfr01_load_test.py` (Python threads + `requests`, same plan as the JMeter plan in the SRS: login once per user, CSRF token read from each form) |
| Server | `flask --app app run --cert=adhoc --with-threads`, MySQL-compatible database (MariaDB 10.11), one laptop-class machine |
| Raw data | `tests/performance/nfr01_results.csv`, summary `tests/performance/nfr01_summary.txt` |

| Operation | Requests | Mean (s) | p95 (s) | Errors | Result |
|---|---|---|---|---|---|
| FR-06 view expense history | 1000 | 0.146 | 0.230 | 0 | PASS |
| FR-03 save a new expense | 1000 | 0.289 | 0.425 | 0 | PASS |
| Dashboard | 1000 | 0.235 | 0.349 | 0 | PASS |
| FR-13 shared expense details | 1000 | 0.151 | 0.240 | 0 | PASS |

**Problem found and fixed:** the first run failed for the Dashboard (p95 = 4.04 s). It loaded the participants, payments and settlements of every shared bill with separate queries. `SharedExpense.for_user()` now loads them with `selectinload`, and the re-run passed (p95 = 0.349 s).

**Verdict: PASS.** Every operation has a p95 well under 3 s and 0% errors.
