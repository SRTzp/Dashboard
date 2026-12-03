# EX2 — test changes (a test is changed only where the brief changed the behaviour)

## Updated (the brief changed the behaviour)
| Suite | Check | Change |
|---|---|---|
| au2 | tap on the Today `placed n/m` chip → Journal › Not taken | the chip now opens the Not placed sheet (EX2 §1); the old Journal jump is still covered by calling `au2ExecGo()` |

## Added
`tests/run_tests_ex2.py` (phaseEX2) — also in `run_regression.sh`.

## Decisions (SRTp, 3 Dec 2026)
- Sat Planned row: `Alert hit ›` replaces `Place ›` (tap on the row itself opens Decide without recording an alert). Sat tests that tapped Place on Today are updated below if any failed.
- New plan fields `alertAt`, `alertLog[] {at, action:'hit'|'skip', reason}`; Decide has `Skip · not a valid setup` (one tap, 2-day limit restarts).
- Stock "entry hit" day = first close day seen at/near entry (no daily history stored) · Compounder pullback = close ≤ entry +1 %, Momentum breakout = close ≥ entry −1 %.
- Not placed sheet lists this week's Ready plans (same numbers as the chip).
- Check broker has a guaranteed Do now slot (takes the 3rd) until every account is checked today.
- Planned rows keep the TD6d ticket on line 2; the status is on line 1 next to the ticker (grey `2.1% to entry` / `waiting for alert · 1 d`, amber `entry hit 2 d` / `plan 3 d` / `alert hit` once a trigger fires).

## Updated after the first full run
| Suite | Check | Change |
|---|---|---|
| td6b | nothing to do → 'Nothing to do now' | the test also switches `ex2BrokerItem` off (Check broker always has a Do now slot while Ordered/Holding rows are unchecked) |
| td6c | Do now item ≤ 4 words detail | `Check broker · 3 of 4 to check` is 5 words (brief text) |
| td6c / td6d | fixture `pC` (CCC) close dated 1 Oct | now 2 Oct (today) so CCC is not yet an "entry hit" decide row; the ticket line on Planned rows is unchanged |
| td6b | Do now = top 3 · time chips · text link per card row | the guaranteed Check broker item takes the 3rd slot in that fixture (`ex2:broker`, chip `today`, no card row) |
