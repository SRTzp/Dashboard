# HF9 · One risk base for all strategies (LOCKED)

SRTp 30 Nov 2026. Problem: Sat card shows `0.4% = 0.4% · 206 lot · ฿41.2k` → base ≈ ฿10.3M, but SRTp's total is ≈ ฿12M (Compounder 10M + Sat 2M). Today the code has two bases: the risk engine (RE1, `L.basis.weekEquity`, ~`index.html:8697`, `re1-adapter.js`) uses one account's week-start equity; Core sizing uses pool money (`Calc.coreSize.poolSplit`, ~15733 / ~22677, `core-size.js`); legacy Sat rule RG2b = % of the Sat bucket (`capital.satB`, `satRiskCfg`). Branch `claude/hf9` from fresh origin/main. No UI redesign, no new screens, no rebalance, no separate sleeve accounting.

## 1 · Trace first (report before changing anything)
- Where does ≈ ฿10.3M come from (which accounts / brokers are summed, which snapshot date, FX used)? Is a funded Sat account (XM / IC / Pi) missing, or is the snapshot old?
- If the required snapshot data is missing or incomplete, **stop and report what is missing** before widening scope.

## 2 · One base for Compounder, Momentum and Sat
- Base = **the selected owner's total equity at the start of the week** (Main and FAM strictly separate — each uses only its own accounts), including that owner's funded Sat accounts/brokers.
- All three strategies use this same owner-level week-start snapshot for risk budgets and for sizing new trades: `budget = Risk % (from Settings, unchanged) × base`.
- If ≈ ฿10.3M turns out to be the correct total, keep that value — but still route all three strategies through the one shared calculation.
- Mid-week deposits count from the next weekly snapshot.
- Preserve saved plans (their stored numbers do not change) and existing Risk % settings.
- Position size for a new trade: round **down** to the allowed lot / share step so planned risk ≤ budget.

## 3 · Inputs — report only
- List input fields that are confusing, duplicated or not used in any risk calculation (e.g. Split %, pool amounts, capital, equity, Risk % in Settings / Port / New plan / Sat settings). **No UI change in HF9** (next job, mockup first).
- Report as a table, judged against `claude/uiux-concept.md` (lean · one place per number · plain labels · nothing shown twice):
  `screen · field · what it feeds today (risk / sizing / display only / nothing) · same number entered elsewhere? · suggestion: keep / relabel / move to one place / remove`.
- End with a one-line proposal: **the single place** where SRTp enters each number (equity source, Risk % per strategy, split) and which fields become read-only displays.

## Acceptance
- Fixture: owner week-start snapshot ฿12,000,000, Sat Risk 0.4% → every view that shows the Sat risk budget shows **฿48,000** exactly (Today, Plan card, New plan/Place order, risk room panel, Settings hint). Same math for Compounder and Momentum with their own Risk %.
- A trade sized at that budget: rounded-down lot/qty, actual risk ≤ ฿48,000.
- Main fixture and FAM fixture: each base = its own accounts only.
- Saved plans: stored values unchanged after the update (before/after diff in the test).
- New suite `phaseHF9`; affected suites (RE1, CP1, MT1, RX1, HF5, E2E1) updated only where the base change requires it, logged in `tests/HF9_retired.md`. Run suites one at a time.

## Before pushing — stop and show SRTp (exception to auto-push)
A table from SRTp's real numbers if readable, else the fixture, per owner (Main / FAM) and strategy:
`strategy · old base ฿ · new base ฿ · Risk % · budget ฿ (old → new)` + the §1 trace result in one line (`missing Sat account X` or `deposit after snapshot of <date>` or other) + the §3 input table + confirmation Main/FAM separation and saved plans unchanged.
Wait for SRTp's "push". Then: when the FULL regression + hooks are green, push and give me the PR link. If anything fails or needs a decision, stop and ask me.
