# WK2 · Weekend review as port cards

Mockup `wk2-mockup.html` + the two additions (Next step button, `x/y ports`). The same 8 weekend steps regrouped by port — no step added or removed, `n/8` unchanged.

## Before coding — the 8 step ids and where each goes
The brief's "expected" list named `snapshot` and `lessons` as steps; the code has no such steps. The 8 real ids (`td3WeekModel`) are below. Pre-approved rule applied: follow the mockup and the brief's intent, pick the closest option, note it.

| step id | in the code | goes to |
|---|---|---|
| `wk_impact` Weekly Impact | auto (data pasted) | **Satellite** › Review |
| `wk_ports` Port strategy | auto (plan saved) | **Next week** block of each card (same fields `weekPlan[wk].ports`) + a status row in Overview (Edit › scrolls to it) |
| `wk_news` Read stock news | auto (edition read) | **Compounder** › Review |
| `wk_cands` Review Watch → pick deep-dives | manual tick | **Momentum** › Review (the mockup shows "Watchlist RS check" there) |
| `wk_ideas` New ideas n/2 | auto / manual | **Overview** (not in the brief's list; its tag in the code is OVERVIEW) |
| `wk_stops` Raise stops | auto when none / manual | **split**: one row in each port that has positions: `Raise stops · n positions · x/y ports` |
| `wk_chg` change_if | manual tick | **Overview** |
| `wk_exec` Execution goal met | auto | **Overview** (+ `Exec ✓` in the Overview line) |
| *Equity snapshot*, *Journal lessons* | **not steps** | Overview line only: `Equity snapshot · Update ›` (opens the snapshot sheet) and `Journal · lessons n · Open ›` (n hidden when 0) |

No step needed a different meaning of "done". Per-port stops: `weekLog[Mon].portDone.wk_stops.{comp,mom,sat}` (brief said `done.ports.*`; `done` is an array of step ids, so the sub-flags sit beside it). The step is in `done` exactly when every port with open positions that need a stop raised is ✓; an old whole-step tick counts as all ports ✓.

## Decisions logged (no stop needed)
- Equity snapshot / Journal lessons are Overview items, not steps (see above).
- Port of a position: Core trade on a Compounder-track card → Compounder; other Core → Momentum; everything else → Satellite (same split the app uses elsewhere).
- "~N min left" = `45 × undone/8` rounded to 5 (the old header said a fixed "~45 min"); hidden when everything is done.
- Last week = the Mon–Sun week of today, from data the app already keeps: closed-trade R and count per port (same R rule as the Journal), Compounder add-ons (`pyr_parent` trades opened this week) and homework done/total, Momentum "skipped" (not-taken plans), Satellite alerts hit → entered (`alertLog`). A part with no data is left out; a card with nothing shows "no data this week" — never 0 / NaN.
- The `n to do` badge on the phone counts the undone Review rows of that card (Port strategy is one step shown in Overview, not counted three times).
- Old group tags (SAT / CORE / OVERVIEW) stay on the rows so the existing WK1 layout checks still hold.

## Tests
`phaseWK2` (54 checks, 1440 + 390): mapping, `n/8` moves by one, per-port stops (2/3 → not done, 3/3 → done, port without items hidden, untick), Next step button (first undone → moves on → `✓ Weekend done`), Next-week edits → `weekPlan` → Today card heads, Last week numbers and the no-data case, 1440 three columns, 390 folded cards / badges / ≥ 40 px taps.
Changed on purpose (see `tests/WK2_retired.md`): `phase366` (order, tags, header text, per-port stops), `td6a` unchanged after the editor kept `[data-td6-ed]`.
Also fixed: `ex2` check [375] flake (settled reads) — separate commit.


## Regression
Batch 2 (WK2 → TG1) FULL run on the TG1 tip, JOBS=1: **132/132 ok · 0 failing** (8282 s), hooks superset PASS, sync_re1 ok, aw1 113/0. Includes `phaseWK2`; the ex2 [375] flake fix is the first commit of this branch.
