"""NFR-01 load test: 10 concurrent users, each doing every operation LOOPS times.

Usage (app running with the perf data from seed_perf.py):
    python tests/performance/nfr01_load_test.py https://127.0.0.1:5000
Writes tests/performance/nfr01_results.csv and prints p95 per operation.
Pass criterion (SRS NFR-01): p95 <= 3 s for every operation and no errors.
Owner: Mohammed Ayman.
"""
import csv
import os
import re
import statistics
import sys
import threading
import time

import requests
import urllib3

urllib3.disable_warnings()
BASE = sys.argv[1] if len(sys.argv) > 1 else "https://127.0.0.1:5000"
THREADS = 10
LOOPS = int(os.environ.get("LOOPS", "100"))
TOKEN = re.compile(r'name="csrf_token"[^>]*value="([^"]+)"')
results = []
lock = threading.Lock()


def timed(name, call):
    started = time.perf_counter()
    try:
        ok = call().status_code < 400
    except requests.RequestException:
        ok = False
    with lock:
        results.append((name, time.perf_counter() - started, ok))


def worker(shared_id):
    session = requests.Session()
    session.verify = False
    session.trust_env = False  # do not send local requests through a proxy
    session.headers["Referer"] = BASE + "/"  # Flask-WTF checks the Referer on HTTPS, as a browser sends it
    login_page = session.get(f"{BASE}/auth/login").text
    session.post(f"{BASE}/auth/login", data={"csrf_token": TOKEN.search(login_page).group(1),
                                             "email": "mohammed@finpact.com", "password": "FinPactDemo1"})
    for i in range(LOOPS):
        timed("FR-06 view history", lambda: session.get(f"{BASE}/expenses/"))
        token = TOKEN.search(session.get(f"{BASE}/expenses/add").text).group(1)
        form = {"csrf_token": token, "amount": "12.50", "date": time.strftime("%Y-%m-%d"),
                "categoryId": "1", "description": f"load {i}"}
        timed("FR-03 save expense", lambda: session.post(f"{BASE}/expenses/add", data=form))
        timed("Dashboard", lambda: session.get(f"{BASE}/dashboard"))
        timed("FR-13 shared details", lambda: session.get(f"{BASE}/shared/{shared_id}"))


def main():
    threads = [threading.Thread(target=worker, args=(3,)) for _ in range(THREADS)]
    started = time.perf_counter()
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "nfr01_results.csv")
    with open(out, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(("operation", "seconds", "ok"))
        writer.writerows(results)
    print(f"{len(results)} requests in {time.perf_counter() - started:.1f} s ({THREADS} users x {LOOPS} loops)")
    print(f"{'operation':24} {'n':>5} {'mean':>7} {'p95':>7} {'errors':>6}  result")
    for op in sorted({r[0] for r in results}):
        times = sorted(r[1] for r in results if r[0] == op)
        errors = sum(1 for r in results if r[0] == op and not r[2])
        p95 = times[max(int(0.95 * len(times)) - 1, 0)]
        verdict = "PASS" if p95 <= 3 and errors == 0 else "FAIL"
        print(f"{op:24} {len(times):5d} {statistics.mean(times):7.3f} {p95:7.3f} {errors:6d}  {verdict}")


if __name__ == "__main__":
    main()
