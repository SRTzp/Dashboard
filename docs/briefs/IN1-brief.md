# IN1 · One place per number (Settings) (LOCKED)

SRTp approved mockup 11 Dec 2026 (`mockups/in1-mockup.html`). Branch `claude/in1`. Apply `uiux-concept.md` (rule 11: iPhone 390).

Rule: **every number is typed in exactly one place.** Everywhere else it is a grey read-only line with a link to that place.

## Changes
1. **Equity is typed only in the weekly Equity snapshot sheet (HF9).**
   - The sheet keeps Total ฿ per account (FAM, MAIN) and adds an optional split per account: Core ฿ · Sat ฿ · Cash ฿ (folded behind ✎).
   - If a split is filled, it must add up to Total (±฿1). Otherwise show an amber line "Split = ฿x, Total = ฿y" and disable Confirm.
   - `hf9Budget()` and all risk numbers keep using Total only (no change in risk maths).
2. **Settings › Accounts & Capital**
   - Remove the input boxes Core Port ฿, Sat $, Strategic Cash ฿.
   - Add a read-only row: `Equity · week-start  M ฿5.0M · F ฿15.0M · Mon 8 Dec  Update ›` (Update opens the snapshot sheet). Under it, if a split exists: `F: Core ฿10.0M · Sat ฿2.0M · Cash ฿3.0M`.
   - USD/THB stays (input + Fetch, auto on open).
   - Rename "Pools %" to **"Allocation caps %"** with helper text "max per port, not risk". Same stored values; the sum must be 100. Remove the ฿ pool hint.
3. **Sat rules**
   - Sat risk per trade becomes read-only `M 0.25% · F 0.40%` plus the link "set in Risk per idea ›" (RK2 is the only input).
   - Remove the tactical risk box and the old loss-limit boxes.
4. **Sat loss limits are automatic:** day 2× · week 4× · month 16× of each account's Sat risk %. Show them read-only under Portfolio & Risk (e.g. `M week 1.0% · F week 1.6%`). Every place that reads loss limits uses this one function.

## Data / migration
- **Do not delete stored values** (`coreCap`, `satCapUsd`, `cashReserve`, tactical, old limits). Stop reading them and leave them in place for rollback.
- **Before coding:** grep every reader of the removed fields and list them in the PR description with their replacements: snapshot Total, the snapshot split, or the auto limits.
  - If a reader has no clear replacement, stop and ask.
  - Allocation-cap "room" uses cap % × that account's snapshot Total.
- If no snapshot exists yet, show "No snapshot yet · Set ›" in place of the numbers. Never fall back to the old boxes.

## Layout
- Desktop matches the mockup.
- iPhone 390: rows stack (label above value). No horizontal scroll; tap targets ≥ 40 px.

## Tests: `phaseIN1`
- Removed inputs are absent; the read-only rows show the snapshot values; Update › opens the sheet.
- A split that does not add up → Confirm disabled; a valid split → saved, and Settings shows it.
- Risk numbers are identical before and after for the fixtures (same Total).
- Loss limits = 2/4/16× for M and F; a changed RK2 Sat % updates the limits.
- Grep test: no code reads `satCapUsd`, the tactical value or the old limits for any calculation.
- iPhone 390 screenshot: no overflow.

When the FULL regression + hooks are green, push and give me the PR link. If anything fails or needs a decision, stop and ask me. Run suites one at a time.
