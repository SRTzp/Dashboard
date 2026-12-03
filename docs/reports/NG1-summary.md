# NG1 — Nudge pop-up on open (overlay only)
- Overlay only; Today layout unchanged (test: Today HTML identical with overlay closed).
- Rows = Do now candidates: protect money (holding actions) → Planned rows needing a decision (EX2) → Ordered rows waiting ≥ 1 d. Check broker / homework / idea checks never appear.
- Order follows the brief (decide before waiting order); Do now itself ranks waiting orders first.
- Shows on first open of a session or when a new due item appears; ≥ 2 h apart (`dash.nudge` = {lastAt, ids}); never over a sheet, never on Weekend; 5 s auto-close; any key / Esc / tap closes only; action link closes + opens the same handler as the Do now row.
- Automated browsers skip it unless `localStorage dash.nudgeTest = '1'` (same idea as other dash.* dev hooks) so older suites are untouched.
- Suite `tests/run_tests_ng1.py` (109 checks, added to run_regression.sh). Full regression 123/123 green (JOBS=1).
- Limit: Manage / Filled? action mapping and "+n more" tested with mocked rows (real fixtures cover Decide).
