# EX2b · Sat arrows in colour + one-tap Mark placed (LOCKED, small)

SRTp 3 Dec 2026. Run after the NG1 → TVA1 chain is merged. Branch `claude/ex2b` from fresh origin/main. No layout change.

1. **Sat direction arrows coloured** on Today (Sat card line 1 `Focus · XAU ↑ · BTC ↓`, Big move line, Sat rows, Weekend Port strategy step, Decide/Not placed sheets): ↑ green (`--grn`), ↓ red (`--red`). Arrow glyph only, not the asset name. (Exception to rule 7 for direction, same as sector arrows ↗/↘ already.)
2. **Fewer steps to mark an order placed:** `Mark placed` in the Decide sheet and the Not placed sheet **commits immediately** — no second Confirm / Place order sheet. The sheet closes, the plan moves to Ordered, and an **Undo toast (5 s)** shows `Marked placed · XAU short #0.5 · Undo`. Undo restores the plan exactly (Planned, alertAt/alertLog unchanged).
   - Flow becomes: alert → `Alert hit ›` (or TVA1/NG1 auto) → `Mark placed` → done (2 taps; 1 tap from the NG1 pop-up / Do now `Decide ›` when the alert is auto).
   - If the plan has missing numbers (no size / SL / TP), `Mark placed` opens the existing Place order sheet instead (to fill them) — only then.
   - Same change for the Today Do now dark `Place` button: commits + Undo toast (no confirm), same missing-number fallback.

3. **Decide / Mark placed shows the full order (SRTp 3 Dec, screenshot of the Place order sheet):** the Decide sheet reuses the existing **Place order sheet body** — `ORDERS TO PLACE` (BUY/SELL `#0.2 @ 4,500` · Limit/Stop · entry, STOP row with Target · sell #), Risk / Reward (R) / Size tiles, `Setup ready on Execution TF?` checklist, `▸ More`. Only the top reason line (`alert 08:15` / `entry hit 2 d` / `plan 2 d old`) is added above it. Footer: dark **`Mark placed`** (= old Confirm; commits immediately + Undo toast, point 2), outline `Skip · not a valid setup`, outline `Later ▾`; `Drop…` moves into the sheet's ⋯ (keeps the footer to 3 buttons; 2 rows on phone, each ≥ 44px). The old separate `Not yet` / `Confirm` pair is replaced by this footer (no second sheet). Not placed sheet rows open this same sheet.

**UX bar (SRTp):** calm, easy to read, nothing missing — follow `claude/uiux-concept.md`: big numbers for size @ entry / SL / target, labels small grey, colour only with meaning (red risk/STOP, green reward/BUY), one dark button, no "…", sheet height = its content (no empty gap between `▸ More` and the footer — 12px max); only when the content is taller than the screen does the sheet scroll inside with a sticky footer (phone + desktop), same sheet for Comp / Mom / Sat with only port-specific rows (Mom `sell ⅓ at 3R · 5R`, Comp `5R · 10R`, Sat `Target · sell #`). Report a 390 + 1440 screenshot of each port's sheet side by side with `docs/mockups/ex2b-mockup.html`.

## Tests — `phaseEX2b`
- Decide sheet shows Orders to place / tiles / checklist identical to the Place order sheet for the same plan; footer = Mark placed · Skip · Later (+ Drop in ⋯); Mark placed commits in one tap.
- Arrow colours on all listed places (computed colour); asset text keeps ink colour.
- Mark placed (Decide, Not placed, Do now): 1 tap → Ordered, toast, no confirm dialog; Undo within 5 s restores Planned exactly; after 5 s no undo; missing numbers → Place order sheet.
- 390 + 1440: toast does not cover Do now/row actions longer than 5 s; no overflow.

When the FULL regression + hooks are green, push and give me the PR link. If anything fails or needs a decision, stop and ask me. Run suites one at a time.
