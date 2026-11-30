# RK2 · Risk per idea — own % per account (LOCKED)

SRTp 30 Nov 2026: "RK2 ok". Mockup: `~/Documents/Dashboard/mockups/rk2-mockup.html` (copy into `docs/mockups/`, brief into `docs/briefs/`); the mockup wins over this text. Branch `claude/rk2` from fresh origin/main (after HF9 + WC2). Desktop 1440 + iPhone 390.

## Today
RK1 stores ONE set in `settings.shared.riskPerIdea = {compTotal, compFirst, mom, sat}` (~`index.html:15884`) and `RiskEngine.applyRisk` writes it into the global `POLICY` (~7605) → both accounts share it. HF9 `hf9Budget(acct)` = POLICY % × that account's `weekEquity`.

## Change
- Store per account: `settings.shared.riskPerIdea = {byAcct: {<acctId>: {compTotal, compFirst, mom, sat}}}`. Migration (read-time, idempotent): old flat set → copied to every account. Then **one-time seed: FAM Sat = 0.40** (SRTp's decision; Main Sat stays 0.25; all other values unchanged). Account ids from `acctList` (Main = `main`, FAM = the family account id).
- Engine: the policy used for account X = defaults + X's set (no shared mutable POLICY between accounts — e.g. `RiskEngine.policyFor(acct)` used by `re1L(acct)`, `hf9Budget`, Sat step/limits, Core sizing, Place order, Plan card, Port risk room, Today chips). Sat weekly / monthly limits = 4× / 16× of that account's Sat % (same rule as today).
- Settings card (mockup B/C): columns MAIN | FAM with `base ฿…` in the header; Compounder = total + first entry boxes per account; Momentum, Sat one box per account; `= ฿…` budget line under every box (live while typing, from `hf9Budget`); Sat shows `· week max x%`. Validation and Reset as RK1, per account (Reset = defaults for both, with the existing confirm sheet).
- Phone: one block per strategy, account inline (`M MAIN` / `F FAM`) — no label column; boxes ≥ 44px; nothing cut.
- Saved plans / holdings keep their stored risk and qty. New plan uses the account it is for.
- Unknown / 3rd account: gets its own column automatically (same pattern).

## Tests — new suite `phaseRK2`
- Migration: flat set → both accounts equal; FAM Sat seeded 0.40 once; second load changes nothing.
- FAM base 15,000,000: Sat 0.40 → ฿60,000 everywhere (Place order, Plan card, Port room, Today tooltip, Settings line); Main base 5,000,000 Sat 0.25 → ฿12,500. Changing FAM % does not move any Main number and vice versa.
- Compounder/Momentum per account same checks; Sat week max FAM 1.6 %, Main 1.0 %.
- Saved plans identical before/after. Sizing rounds down, risk ≤ budget.
- 1440 + 390: no overflow, no "…", tap ≥ 44px. HF9, RE1, CP1, MT1, HF5, E2E1 green (expectation changes logged in `tests/RK2_retired.md`).
- Screenshots `tests/screenshots/rk2-{settings-1440,settings-390}.png`.

When the FULL regression + hooks are green, push and give me the PR link. If anything fails or needs a decision, stop and ask me. Run suites one at a time.
