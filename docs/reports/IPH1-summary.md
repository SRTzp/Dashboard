# IPH1 — iPhone audit + mechanical fixes + Journal empty month

Branch `claude/iph1` (stacked on `claude/td6b`). Brief: `docs/briefs/IPH1-brief.md`. Audit report: `docs/reports/IPH1-audit.md` (table, before → after). The rule file `claude/uiux-concept.md` (rule 11) was not found on this machine, so it was not copied.

## A · Audit (permanent tool `tests/iph1_audit.py`)
Opens every tab / sub-tab / sheet / overlay the E2E1 crawl and the THAI journey know (plus the Watch fixture views) at 390×844 and 375×667 with a 47 px simulated top safe area and a long-text fixture (long Thai notes, long tickers, 9 extra Watch items). Checks 1–8 as in the brief.

| check | before | after |
|---|---|---|
| 1 text cut | 6 | 0 |
| 2 past the screen edge | 0 | 0 |
| 3 interactive overlap | 25 | 27 |
| 4 tap target < 44 | 342 | 80 |
| 5 sheet ✕ / safe area | 0 | 0 |
| 6 more than one dark button (proposed only) | 17 | 17 |
| 7 label column on phone | 0 | 0 |
| 8 control alone on a wrapped row | 0 | 0 |

## B · Fixes (mechanical only, phone ≤ 600 px; desktop CSS untouched)
- Text: wrap instead of clip on the six cut texts (`overflow-wrap`, `min-width:0`), text links never narrower than their text.
- Tap targets: a 44×44 touch area drawn by `::before/::after` (no layout change; `iph1Hit()` adds the markers `h44a/h44b/h44r`, skips elements that clip or whose area would cover a neighbour's centre); form controls and segmented buttons get `min-height:44px`.
- Not changed, listed as **proposed** in `tests/iph1_proposed.json` (each with a reason): 80 tap targets with no room for 44 px without moving a neighbour (dense chip rows, the header sync dot), 27 overlaps (e.g. Ideas chip vs Import JSON, Watch star vs homework pill, Settings account rows), 17 "2 dark buttons" cards / sheets. These need a layout decision → VS1.
- Check 3 went 25 → 27: two Settings › System rows (`lrDefR` inputs now 44 px high) touch the next section header. Listed as proposed.

## C · Journal empty month
`No trades in Dec yet · Nov (8) ›` (latest other month with trades, same port / account filter; tap switches to that month; any period button clears it) · no trades at all → `No closed trades yet`. Desktop and phone. (`LR5.ym`, `lr5EmptyHtml`, `lr5MonthJump`.)

## Tests
- New suite `run_tests_phaseIPH1.py` (in the regression): 25 checks — the audit runs, checks 1–5 are 0 or each remaining finding is in `tests/iph1_proposed.json`; Journal empty month on desktop and phone.
- Full regression 118/119 on the branch; the one failure (`run_tests_ic1`, "scenarios panel = nt1bDetailBlock unchanged") compared the live DOM's outerHTML with fresh markup and tripped over the new hit-area class markers → the comparison now ignores `h44a/h44b/h44r` / `data-h44`; ic1 re-run 108/0. No app change after the full run.
- Desktop 1440: no layout change by construction (all new CSS is inside `max-width:600px`; `iph1Hit` returns early on desktop); the existing 1440 suites are green. I did not add a pixel diff of the headers.

## Screenshots
`docs/screenshots/iph1-{today,plan,watch-mom,watch-comp,journal-empty}-390.png`
