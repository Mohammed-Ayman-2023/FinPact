"""Summarize a JMeter results file for NFR-01 (SRS 3.4.1). Owner: Mohammed Ayman.

Usage:
    python tests/performance/nfr01_jmeter_summary.py tests/performance/nfr01_jmeter_results.csv
Prints, per measured operation, the number of requests, mean, median, 95th percentile, maximum and errors,
with a PASS / FAIL verdict: PASS when the 95th percentile is 3 s or less and no request failed.
Requests labelled "setup: ..." (login, reading a form's CSRF token) are not measured.
"""
import csv
import statistics
import sys

LIMIT_MS = 3000


def percentile(sorted_values, p):
    """Nearest-rank percentile, the method JMeter's aggregate report uses."""
    rank = max(int(round(p / 100 * len(sorted_values) + 0.5)) - 1, 0)
    return sorted_values[min(rank, len(sorted_values) - 1)]


def main(path):
    rows = list(csv.DictReader(open(path, newline="")))
    measured = [r for r in rows if not r["label"].startswith("setup:")]
    setup_errors = sum(1 for r in rows if r["label"].startswith("setup:") and r["success"] != "true")
    labels = sorted({r["label"] for r in measured})
    start = min(int(r["timeStamp"]) for r in rows)
    end = max(int(r["timeStamp"]) + int(r["elapsed"]) for r in rows)
    lines = [f"{len(measured)} measured requests ({len(rows)} with setup) in {(end - start) / 1000:.1f} s; "
             f"setup errors: {setup_errors}",
             f"{'operation':24} {'n':>5} {'mean s':>7} {'median':>7} {'p95 s':>7} {'max s':>7} {'errors':>6}  result"]
    all_pass = setup_errors == 0
    for label in labels:
        group = [r for r in measured if r["label"] == label]
        times = sorted(int(r["elapsed"]) for r in group)
        errors = sum(1 for r in group if r["success"] != "true")
        p95 = percentile(times, 95)
        verdict = "PASS" if p95 <= LIMIT_MS and errors == 0 else "FAIL"
        all_pass = all_pass and verdict == "PASS"
        lines.append(f"{label:24} {len(times):5d} {statistics.mean(times) / 1000:7.3f} "
                     f"{statistics.median(times) / 1000:7.3f} {p95 / 1000:7.3f} {times[-1] / 1000:7.3f} "
                     f"{errors:6d}  {verdict}")
    lines.append(f"NFR-01 verdict: {'PASS' if all_pass else 'FAIL'} (p95 limit 3 s, 0% errors)")
    print("\n".join(lines))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "tests/performance/nfr01_jmeter_results.csv")
