# IN1 · One place per number (Settings)

Rule: every number is typed in exactly one place. Equity is typed only in the weekly **Equity snapshot** sheet; everywhere else it is a read-only line with a link.

## Changes
- **Snapshot sheet** (Today › ⋯ / Settings › Update ›): Total ฿ per account + optional split Core ฿ · Sat ฿ · Cash ฿ behind ✎. A split must add up to Total (±฿1); otherwise an amber line "Split = ฿x, Total = ฿y" shows and Confirm is disabled. Stored on the snapshot as `split:{core,sat,cash}`. Risk maths (`hf9Budget`, engine) still use Total only.
- **Settings › Accounts & Capital**: the Core ฿ / Sat $ / Strategic Cash ฿ boxes are gone; read-only `Equity · week-start  M ฿5.0M · F ฿15.0M · 8 Dec  Update ›` (+ `F: Core · Sat · Cash` when a split exists). USD/THB unchanged. "Pools %" → **Allocation caps %** ("max per port, not risk"), same stored values, ฿ hint removed.
- **Sat rules**: Sat risk per trade is read-only `M 0.25% · F 0.40%` with "set in Risk per idea ›". Portfolio & Risk shows **Sat loss limits (auto)**: day 2× · week 4× · month 16× of each account's Sat risk % (`in1SatLimits`, live while typing in RK2). The tactical risk box and old loss-limit boxes were already gone (RK1); only the hidden TP1/TP2 / routine / news sections remain, untouched.
- **No snapshot** → "No snapshot yet · Set ›", the engine gets no entered-capital proxy, Sat sizing says "No snapshot yet". Never falls back to the old boxes.
- **Port money without a split** = allocation cap % × that account's snapshot Total (Core = Momentum + Compounder cap, Sat = Sat cap); every % built on it shows **≈** with the tooltip "estimated from allocation caps — add a split in the Equity snapshot for exact". With a split the exact numbers are used.

## Data
Nothing is deleted. `capital.core`, `capital.satB`, `strategicCash` (and `pools`) stay stored for rollback; they are simply never read any more (`saveSettings` passes them through unchanged). The brief's names `coreCap` / `satCapUsd` / `cashReserve` do not exist; the real fields are used.

## Before coding — readers of the removed fields and their replacements
| reader | replaced by |
|---|---|
| RE1 adapter proxy (`build`, `live`) | snapshot Total only; `settings` handed to the engine has no `capital` (`in1NoCap`) |
| `portCapTHB(k)` → Journal port stats, Plan Hold/Plan %, holdings %, Port pies, Port cap label | split, else cap % × Total (≈) |
| `totalTHB()` → overall stats, `mixAcctStats`, `mixCombinedHoldings` | snapshot Total |
| `poolsOf(A)` | cap % × snapshot Total |
| `satV2Money`, `sat7dAcctBase` (via `poolsOf`) | cap % × Total |
| `satCantSize` | "No snapshot yet" when there is none |
| `set1CheckItems`, `setGo('cap-*')` | snapshot check; Fix › opens the snapshot sheet |
| GL2 portfolio-value compare (`glCapOf`/`glCapGo`) — not in the brief's list, found while testing | compares with the snapshot Total, link opens the snapshot sheet |
| fill/save/`updTotal`/`poolHintUpd`/port visibility | no capital boxes |
All answered; item "port money without a split" was decided by the owner (cap % × Total, with ≈).

## Tests
`phaseIN1` (45 checks, 1440 + 390): removed inputs absent, read-only rows, Update › opens the sheet, split mismatch / valid split, same risk numbers with same Total, port money split vs ≈, limits 2/4/16× and RK2 change, no-snapshot, no overflow at 390, ≥40 px taps, grep test (no code reads `capital.core/satB/strategicCash`).
Changed on purpose (see `tests/IN1_retired.md`): `re1c` (no snapshot → no basis), `ts1` (sCore/sSatB gone), `phase57` (GL2 compares with the snapshot), `hooks_baseline.json` (3 removed ids), shared launcher adds a fixture snapshot (Total = old capital) for fixtures without one. Also: JD1 and XS1 suites were not in `run_regression.sh` until now — added together with phaseIN1.
## Regression (batch 1 = LG2 → IN1, FULL run on the IN1 tip, JOBS=1)
- First FULL: 128/130. `re1b` and `lr5c` relied on the old entered-capital proxy; fixtures fixed (commit "fixtures for lr5c / re1b"); both re-verified alone.
- Second FULL (8182 s): **129/130**. The one failure is `run_tests_ex2` check `[375] stock: close reached entry on a past day` (page showed "0.7% to entry · Place ›" instead of "entry hit 1 d · not placed"). Looks like a flaky, date/price-dependent check, not caused by LG2 or IN1: `ex2` run alone on the `claude/lg2` tip → 111/0, and on the `claude/in1` tip → 111/0 (2 clean reruns). Not fixed here; made deterministic as the first step of batch 2.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
