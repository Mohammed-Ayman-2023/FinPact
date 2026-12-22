# NFR-05 Browser compatibility and responsive layout

**Requirement (SRS §3.4.5):** all core functions work with no overlapping, clipped or unreachable elements and no horizontal page scroll. This applies to Chrome, Firefox and Edge, at 360×640, 768×1024, 1366×768 and 1920×1080.

## Core tasks
- [x] Log in
- [x] Add / Edit / Delete expense
- [x] Filter expenses
- [x] Create shared expense
- [x] Record settlement
- [x] Set budget
- [x] View analytics

## Automated check (Chromium engine: Chrome and Edge)
`tests/compat/nfr05_responsive_check.py` logs in and opens 10 pages at each of the 4 viewports (40 checks). Each check confirms HTTP 200, no horizontal overflow, and a usable navbar (collapsed menu on narrow screens). Raw output: `tests/compat/nfr05_results.txt`; screenshots: `tests/compat/screenshots/`.

**Problem found and fixed:** at 768×1024 the 7-link navbar was 149 px wider than the screen. The navbar now collapses below 992 px (`navbar-expand-lg`). Re-run: **40/40 PASS**.

## Results matrix
| Viewport | Chrome | Firefox | Edge |
|---|---|---|---|
| 360x640 | PASS (automated) | not recorded yet | PASS (same engine as Chrome) |
| 768x1024 | PASS (automated) | not recorded yet | PASS (same engine as Chrome) |
| 1366x768 | PASS (automated) | not recorded yet | PASS (same engine as Chrome) |
| 1920x1080 | PASS (automated) | not recorded yet | PASS (same engine as Chrome) |

Firefox has not been recorded yet. To check it, use Responsive Design Mode with the same 4 sizes and core tasks, and mark each cell PASS or FAIL.
