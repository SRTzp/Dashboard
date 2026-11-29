# MT1 — Momentum exits by R (no TP field): sell 1/3 at 3R and 5R + raise stop, rest trails · Sat TP prefilled 2R

Branch from fresh origin/main (after CP1 merge): `cd ~/Dashboard-rg2b && git fetch origin && git worktree add ../Dashboard-mt1 -b claude/mt1 origin/main`. First commit = this brief + `mt1-mockup.html`. UI rules: `~/Documents/Dashboard/briefs/uiux-concept.md`. Locked brief. Keep e2e1 green.

## SRTp decision 26 Nov
Momentum trades exit by a trailing stop; a TP field is not needed. Use the R marks (RX1 `R_MARKS.mmt = [3, 5]`): at each mark **sell 1/3 and raise the stop**; the last 1/3 trails (existing Move stop). Price = the daily close the job already writes for US and Thai stocks — nothing to type. Sat keeps its required TP (rules: R:R ≥ 1.5, TP1 50% exit) but an empty TP is prefilled with 2R.

## A · Momentum plan form
- Remove the Target 1 field + "Sell at T1 %" from the default form. One grey line instead: `Exit: sell 1/3 at 3R 75 · 1/3 at 5R 85 · rest trails your stop · + add a fixed target` (values from R_MARKS; updates as entry/stop change).
- `+ add a fixed target` opens the old field (kept, optional) for a stock with a hard target. Existing plans with a target keep it and keep showing it.
- Constants with R_MARKS: `MMT_SCALE_OUT = { part:1/3, stopTo:['entry', '3R'] }` — at the 1st mark raise the stop to entry, at the 2nd to the 1st mark's price (3R). One place, commented.

## B · Today › Manage (Momentum holdings, US + TH, from the daily close)
- When the latest close passes the next mark (Long ≥ / Short ≤) and that mark's sale is not recorded: amber row, pill `3R reached`, line `⚠ 3R 75 reached · sell 1/3 (#12) and raise the stop to entry 60`, button `Sell 1/3 ›` (white). Same for 5R: `sell 1/3 (#12) and raise the stop to 3R 75`.
- After saving: green Holding row `#24 left · 1/3 sold at 75.4 (+$185) · stop 60 (no risk) · next: 5R 85`; after the 5R sale: `… · rest trails · Move stop ›`.
- Close older than 3 trading days → show its date in amber, no reminder from stale data. The existing +1.5R "move the stop to breakeven" reminder stays as is.
- **Sell 1/3 sheet** (in-app, Enter = Save): Shares to sell = round(1/3 × held) (US whole shares; Thai rounded down to the 100-share board lot), Price = latest close (editable), ☑ `Raise the stop on the rest to <level> (…)`, summary `Locks in +$185 · Risk on the rest: $0 (was $180)`. Save = partial exit through the existing partial path (Journal, R on the original stop) + stop move through the existing Core Move stop path + the amber `Move the stop to <level> at your broker · Done ›` reminder (as RX1).
- Lot too small to split (e.g. #2) → line `Too few shares to sell 1/3 — raise the stop only ›`.

## C · Sat TP prefill
- Sat plan form: when TP is empty and entry + stop exist, prefill TP = 2R (from `R_MARKS.sat[0]`) with hint `prefilled = 2R · edit to your chart level`. Still required; R:R check unchanged. Don't overwrite a TP the user typed.

## Tests (`tests/run_tests_mt1.py` + an e2e1 journey J10, real clicks, 1440 + 390)
Form shows the exit line (no target field) and "+ add a fixed target" restores it; old plans with a target unchanged. Close past 3R → amber + Sell 1/3 → Save → Journal partial, stop = entry, risk 0, row green, next 5R; 5R → second 1/3 + stop to 3R; rest Move stop. Short side. Thai board-lot rounding. Stale close → no reminder. Sat empty TP → 2R prefilled; typed TP kept. No browser dialogs.

## Screenshots (only `mt1-*.png`)
`mt1-form` (1440 + 390), `mt1-manage-3r` (1440 + 390), `mt1-sell-third` (390), `mt1-sat-tp` (390).

## Rules
Full `JOBS=2 bash tests/run_regression.sh` + hooks on the FINAL commit · revert tracked screenshot rewrites · new suite in REST= · no push until I review — report tests, judgment calls, PNG list.
