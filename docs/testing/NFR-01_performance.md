# NFR-01 Performance — results

**Requirement (SRS §3.4.1):** with 10 concurrent users and the SRS data scale, 95% of requests for each operation finish within 3 seconds, with 0% errors. **Verification method:** Apache JMeter.

| Item | Value |
|---|---|
| Tool | Apache JMeter 2.13, non-GUI mode. Plan: `tests/performance/nfr01_test_plan.jmx` (also opens in JMeter 5.x) |
| Data | 100 users, 1,030 personal expenses for the test user, 103 shared expenses (`tests/performance/seed_perf.py`) |
| Load | 10 concurrent threads; each logs in once, then runs 100 loops of the 4 operations = 4,000 measured requests |
| Checks | Every measured request must return 200 and the expected page (for example "Expense added successfully"), so a failure counts as an error, never as a fast response. A smoke run (1 user, 2 loops) passed first; a deliberate wrong-id run was reported as an error, proving the checks work |
| Not measured | Requests labelled `setup:` (log in, reading the CSRF token from the add-expense form) |
| Server | `flask --app app run --cert=adhoc --with-threads` (HTTPS), MariaDB 10.11 (MySQL-compatible), app commit `a4cb18b` |
| Machine | 2-core Intel Xeon 2.10 GHz, 7 GB RAM, Ubuntu 24.04, Python 3.13, Flask 3.1, SQLAlchemy 2.1 |
| Raw data | `tests/performance/nfr01_jmeter_results.csv` (5,020 rows); summary `tests/performance/nfr01_jmeter_summary.txt` made by `nfr01_jmeter_summary.py` |

Run it again:

```
cd src && flask --app app init-db && PYTHONPATH=. python ../tests/performance/seed_perf.py
flask --app app run --cert=adhoc --with-threads          # in a second terminal, from src/
jmeter -n -t tests/performance/nfr01_test_plan.jmx -q tests/performance/nfr01_jmeter.properties -l results.csv
python tests/performance/nfr01_jmeter_summary.py results.csv
```

| Operation | Requests | Mean (s) | Median (s) | p95 (s) | Max (s) | Errors | Result |
|---|---|---|---|---|---|---|---|
| FR-06 view expense history | 1000 | 0.176 | 0.171 | 0.268 | 0.546 | 0 | PASS |
| FR-03 save a new expense | 1000 | 0.312 | 0.311 | 0.424 | 0.585 | 0 | PASS |
| Dashboard | 1000 | 0.292 | 0.284 | 0.413 | 0.591 | 0 | PASS |
| FR-13 shared expense details | 1000 | 0.157 | 0.151 | 0.247 | 0.455 | 0 | PASS |

**Problem found and fixed:** the first load test failed for the Dashboard (p95 = 4.04 s). It loaded the participants, payments and settlements of every shared bill with separate queries. They are now loaded together with `selectinload`, and every later run passed.

**Cross-check:** `tests/performance/nfr01_load_test.py` runs the same plan with Python threads; its results (`nfr01_results.csv`, `nfr01_summary.txt`, p95 0.23 to 0.43 s) agree with JMeter's.

**Verdict: PASS.** Every operation has a p95 under 0.43 s, far below 3 s, and 0% errors.
