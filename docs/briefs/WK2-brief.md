# WK2 · Weekend review as port cards (LOCKED)

SRTp approved mockup 11 Dec 2026, plus 2 additions (Next step button, `x/y ports`) (`mockups/wk2-mockup.html`). Branch `claude/wk2`. Apply `uiux-concept.md` (rule 11: iPhone 390).

**The same 8 weekend steps, regrouped by port. No step is added or removed; progress `n/8` and the time-left logic are unchanged.**

## Layout
1. **Title line:** `Weekend · Sat 13 Dec · review 3/8 · ~25 min left` plus the Daily | Weekend toggle (unchanged).
   - Add **one dark button `Next step: <step name> ›`**, which works the same way as Today's Do now.
   - It opens the first step that is not done yet, in the existing step order.
   - When all steps are done it becomes `✓ Weekend done` (grey, not a button).
   - iPhone: the button sits under the title, full width, ≥ 44 px.
2. **Overview line:** one card for the cross-port steps and numbers.
   - Week R, placed n/m, Exec ✓.
   - change_if (hits + link).
   - Equity snapshot (Update ›).
   - Journal lessons (n ›).
3. **Three port cards:** Compounder teal #187566, Momentum blue, Satellite purple, each with a 3 px top border.
   - **Head:** port name plus room (Comp/Mom: `n held · room x/y%`; Sat: `room M x% · F y%`). Use the existing room functions.
   - **Last week:** one line from existing data only.
     - All ports: R and trades.
     - Comp: add-ons, homework done x/y.
     - Mom: skipped.
     - Sat: alerts hit → entered.
     - If a part has no data source, leave it out. No new tracking.
   - **Review:** that port's steps, each with ☐/✓, text, and `Open ›` (same target as today).
   - **Next week:** the Port strategy step (`weekPlan.<wk>.ports`) edited inline in the card.
     - Stance pill ▾, focus text, note ✎.
     - Sat: direction arrows per asset (↑ green / ↓ red) and the `Big move: none · + set` line.
     - These are the same fields as today, so the Today card heads keep working.

## Step mapping
- **Before coding:** list the 8 step ids and where each goes in the PR description. Expected:
  - `wk_news` → Comp.
  - `wk_impact` → Sat.
  - `wk_ports` → the Next week rows.
  - `wk_chg`, `wk_exec`, snapshot, lessons → Overview.
  - `wk_stops` → split across the port cards.
- **A step that covers several ports** (e.g. stops) shows in each card filtered to that port.
  - Store per-port sub-flags `done.ports.{comp,mom,sat}`.
  - The step counts as done when all ports that have items are done.
  - A port with no items for that step does not show it.
  - In each card the row shows the port progress after the text, e.g. `Raise stops · 1/2 ports`, so it is clear why `n/8` has not moved yet.
- If any step cannot be placed without changing what "done" means, stop and ask.

## iPhone 390
- Overview as one wrapped card.
- Port cards are folded by default and show `Name · badge "n to do" · ▾`, with line 2 `+0.4R · next: Buy first` (Sat: `next: XAU ↑ BTC ↓`).
- Tapping the whole head toggles the card. No horizontal scroll; tap targets ≥ 40 px.

## Tests: `phaseWK2`
- All 8 steps are reachable; ticking a step updates `n/8` exactly as before.
- Per-port stops: done only when all ports with items are ✓; the `x/y ports` text is correct.
- Next step button opens the first undone step; after ticking it, the button moves on to the next undone step; when all 8 are done it shows `✓ Weekend done`.
- Next-week edits write `weekPlan.<wk>.ports`, and the Today card heads show the new stance and focus.
- Last week numbers match the fixtures; missing data → that part is hidden, never `0` or `NaN`.
- Desktop 1440: 3 columns without overflow. iPhone 390: folded cards, badge counts correct, no overflow.

When the FULL regression + hooks are green, push and give me the PR link. If anything fails or needs a decision, stop and ask me. Run suites one at a time.
