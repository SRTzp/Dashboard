# SX1 · Satellite in 2 stages — summary

Brief: `docs/briefs/SX1-brief.md` · mockup: `docs/mockups/sx1-mockup.html` · tests: `tests/run_tests_sx1.py` (`phaseSX1`) · screenshots: `docs/screenshots/sx1-{stage1,stage2}-{390,375,1440}.png`

## What changed (index.html)
**Stage 1 — New Sat plan = a bias plan (no prices).** `pb2OpenAsset` / `pb2Pick` (＋ New plan › Satellite › asset, Create plan ›) now open `sx1FormHtml()`:
asset · big **Buy ↑ / Sell ↓** segmented control (≥ 48px, ↑ green / ↓ red, selected side filled; prefilled from the Weekend Port strategy focus `td6Ports().sat.assets[].dir`) · account · Trend HTF EMA50 / Structure · Zone (optional) · Note (optional) · dark `Save · wait for alert`. No Entry / SL / TP.
Opposite to the weekend focus → amber `counter-trend` tag (form hint + the plan row), stored as `sx1_counter`.
Stored on the satIdeas doc: `sx1:true`, `bias`, `pb_acct`, `ema50_ok`, `structure_ok`, `sx1_zone`, `sx1_note`, `sx1_counter`, `entry/sl/tp/tp2 = null`.
A plan **with prices** is never a bias plan (`sx1Bias(i)` = `sx1 && !(entry > 0)`) → edit form, Place order sheet, rows: unchanged.

**Planned row.** `XAU ↑ · waiting for alert` (+ `zone 2,330–2,350 · note` on line 2, amber `counter-trend` tag when set); action `Alert hit ›` (manual) or TVA1 sets the same `alertAt`.
**No EX2 2-day limit for bias plans** (`ex2Decision` returns null for `sx1Bias` unless an alert is set); the 2-day rule applies only to plans that already have prices.

**Stage 2 — price sheet** (`sx1Open` → `sx1Render`, replaces the Sat Decide sheet for bias plans): header `XAUUSD · alert hh:mm`, direction pill (`Buy ↑` green / `Sell ↓` red), grey `MAIN · HTF ✓✓ · zone …`; inputs **Entry** and **SL** only; live **TP1 = 2R (½) and TP2 = 3R (½)** from `R_MARKS.sat`, size from `pb2Calc` (account Sat Risk %, RK2/HF9 base, rounded down), Risk / Reward (½ at 2R + ½ at 3R) tiles; R:R ≥ 1.5 rule, HF5 queue rule, wrong-side and "Trend not set · Edit plan ›" lines (Mark placed is off while any line shows); setup checklist 1–4, **In Zone auto-ticks** when Entry is inside the zone (still editable); footer dark `Mark placed` (EX2b: one tap + 5 s Undo, via `ex2bQuick`) · `Skip · not a valid setup` · `Later ▾`; Drop in ⋯.
Mark placed writes `entry / sl / tp (=TP1) / tp2` + `sx1_ck` and then commits with the existing order path (`pb2PlaceYes`) → Ordered with these prices.
`satV2Tps` returns TP1/TP2 (50 %) for `sx1` plans that have both, so `posView` shows two exit orders (TP1 = ½ rounded down to the lot step, TP2 = the rest), RX1 (`rxSatState`) offers Exit 50 % at TP1 (stop to entry) and Close rest at TP2; the Today ticket shows `TP1 … (2R) · TP2 … (3R)`.

## Deviations / decisions to know
- **Half sizes:** the brief says "round each half down to the lot step", the mockup shows 0.31 → `#0.15` + `#0.16`. I followed the mockup: TP1 = ½ rounded down, TP2 = the rest, so the whole position has an exit (two floored halves would leave 0.01 lot with no exit order).

## Tests
- New `phaseSX1` (`tests/run_tests_sx1.py`, in `run_regression.sh`): Stage 1 saves without prices · direction prefill · counter-trend tag · Planned row text · no 2-day decide · Stage 2 TP1/TP2 for Long + Short · size = `pb2Calc`, halves cover the size · risk / reward numbers · R:R rule · wrong side · trend-not-set · In Zone auto-tick + manual override · Mark placed → Ordered with these prices + Undo · Skip / Later as EX2 · old priced plans unchanged · 390 / 375 / 1440 no overflow, buttons ≥ 44 px, one dark button.
- Older suites that built a **new** Sat plan through the price form were adapted: `sd1 · re1d · rk1 · mt1 · rx1 · phase373` flip the new-plan form to the classic priced form (that form is still what editing a priced plan shows); `e2e1` creates the bias plan through the real clicks, then writes the prices the Stage 2 sheet would store.
