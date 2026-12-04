# SX1 · Satellite in 2 stages: bias plan → prices at the alert (LOCKED)

SRTp 4 Dec 2026. Mockup `~/Documents/Dashboard/mockups/sx1-mockup.html` (copy into `docs/mockups/`). Branch `claude/sx1` from fresh origin/main (after UP1c). Sat only; Compounder / Momentum unchanged.

**UX bar (SRTp, before you build):** `claude/uiux-concept.md` — calm, easy to read, effective, nothing missing: one dark button per sheet, labels small grey, big numbers for Entry / SL / TP, colour only with meaning (↑ green ↓ red, risk red, reward green, counter-trend amber), no "…", sheet height = content (no empty gaps), footer always visible, 44px taps, 390 + 1440 checked side by side with the mockup in the report. **No Today layout change** (only row text).

## Stage 1 — New Sat plan (no prices)
- Fields: asset · **Buy ↑ / Sell ↓ as a big segmented control with coloured arrows (↑ green, ↓ red; selected side filled, ≥ 44px)** (prefilled from the Weekend Port strategy focus for that asset) · account MAIN/FAM · Trend HTF EMA50 ✓✕ + Structure ✓✕ · Zone (optional, `low – high`) · Note (optional). **No Entry / SL / TP.**
- Direction opposite to the weekend focus → amber `counter-trend` tag on the plan.
- Button `Save · wait for alert`. Planned row: `XAU ↑ · waiting for alert` (+ zone if set). Valid until end of week (or Drop); **EX2's 2-day limit does not apply to bias plans** (only once prices exist).
- Existing Sat plans that already have prices keep working as today.

## Stage 2 — Alert hit (manual or TVA1) → price sheet (replaces the Sat Decide sheet)
- Header `XAUUSD · alert 08:15`; under it a **direction pill** — `Buy ↑` filled green / `Sell ↓` filled red (14px, the only filled pill in the header) — then grey `MAIN · HTF ✓✓ · zone …`.
- Inputs: **Entry**, **SL** only. Calculated live: **two take-profits, 50 % each — TP1 = 2R, TP2 = 3R** (both shown in normal size: `TP1 2,358 · 2R · ½` and `TP2 2,366 · 3R · ½`); the order ticket = two exit orders of half size each (round each half down to the lot step); size from the account's Sat Risk % (RK2/HF9 base) rounded down; Risk / Reward / R tiles; R:R ≥ 1.5 rule; HF5 queue rule.
- Setup checklist 1–4 (In Zone · Trend Neutral · EMA50 = HVN · Pivot MMT); **In Zone auto-ticks** when Entry is inside the zone (still editable).
- Footer: dark `Mark placed` (EX2b: one tap + 5 s Undo) · `Skip · not a valid setup` · `Later ▾`; Drop in ⋯.
- After fill: TP1 hit → existing RX1 Exit 50% sheet (prefilled TP1) + stop to entry; TP2 = 3R for the rest. Journal R = blended.

## Tests — `phaseSX1`
- Stage 1 saves without prices; direction prefill from weekend focus; counter-trend tag; Planned row text; no 2-day decide for bias plans.
- Stage 2: Entry/SL → TP1 2R + TP2 3R (half size each) correct for long and short; size/risk/R match RK2 base; R:R rule; In Zone auto-tick; Mark placed → Ordered with these prices; Skip/Later as EX2.
- Old Sat plans with prices unchanged. 390/375/1440 no overflow; screenshots `docs/screenshots/sx1-{stage1,stage2}-{390,1440}.png`.

When the FULL regression + hooks are green, push and give me the PR link. If anything fails or needs a decision, stop and ask me. Run suites one at a time.
