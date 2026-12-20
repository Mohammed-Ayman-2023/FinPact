"""NFR-05 automated responsive check (Chromium engine = Chrome and Edge).

For every main page and the four SRS viewports it checks that the page has no horizontal
scroll and that the navbar is usable, and saves a screenshot.
Usage (app running with the demo data):
    python tests/compat/nfr05_responsive_check.py https://127.0.0.1:5000
Owner: Haneen Abd El-Karim Mohamed.
"""
import os
import sys

from playwright.sync_api import sync_playwright

BASE = sys.argv[1] if len(sys.argv) > 1 else "https://127.0.0.1:5000"
VIEWPORTS = [(360, 640), (768, 1024), (1366, 768), (1920, 1080)]
PAGES = ["/dashboard", "/expenses/", "/expenses/add", "/shared/", "/shared/1", "/shared/new",
         "/budgets/", "/notifications/", "/analytics/", "/trends/"]
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "screenshots")


def main():
    os.makedirs(OUT, exist_ok=True)
    rows, failures = [], 0
    with sync_playwright() as p:
        browser = p.chromium.launch()
        for width, height in VIEWPORTS:
            page = browser.new_context(ignore_https_errors=True,
                                       viewport={"width": width, "height": height}).new_page()
            page.goto(f"{BASE}/auth/login")
            page.fill("#email", "mohammed@finpact.com")
            page.fill("#password", "FinPactDemo1")
            page.click("#submit")
            for path in PAGES:
                response = page.goto(BASE + path)
                overflow = page.evaluate("document.documentElement.scrollWidth - window.innerWidth")
                nav_ok = page.is_visible(".navbar-toggler") if width < 992 else page.is_visible("#nav")
                ok = response.status == 200 and overflow <= 0 and nav_ok
                failures += not ok
                rows.append((f"{width}x{height}", path, response.status, overflow, nav_ok, "PASS" if ok else "FAIL"))
                if path in ("/dashboard", "/expenses/", "/shared/1", "/analytics/"):
                    name = path.strip("/").replace("/", "_") or "root"
                    page.screenshot(path=os.path.join(OUT, f"{width}x{height}_{name}.png"), full_page=True)
        browser.close()
    print(f"{'viewport':10} {'page':16} {'status':6} {'overflow px':11} {'navbar':6} result")
    for r in rows:
        print(f"{r[0]:10} {r[1]:16} {r[2]:6} {r[3]:11} {str(r[4]):6} {r[5]}")
    print(f"\n{len(rows) - failures}/{len(rows)} checks passed")
    return failures


if __name__ == "__main__":
    sys.exit(1 if main() else 0)
