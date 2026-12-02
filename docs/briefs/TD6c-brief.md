# TD6c · Make Today match the TD6 mockup (fix-up, LOCKED)

SRTp 2 Dec 2026, from screenshots of the built Today vs `docs/mockups/td6-mockup.html` (the mockup wins). Branch `claude/td6c` from fresh origin/main (after TD6a/b). Desktop 1440 + iPhone 390. No new features.

## Principle (SRTp 2 Dec)
- **Follow the mockup as closely as possible**, together with every later decision in `docs/briefs/TD6-brief.md` (latest version): stance table (Buy first / Add-on / Run · Selective / Bullish · Swing), line 1 fixed default and **never wraps** (short form on narrow), line 2 data (`40wk · …` plain %, `10wk · …`, weekend sectors or top-3 hot, `leaders · …`), optional **note line** (grey italic, no label, hidden if empty), Sat `Swing · Focus · XAU ↑ · BTC ↓ · TP 2–3R` + `No big move` / `Big move · XAU ↑ · Day · run trend ›`, news warning in the Sat card title, Do now max 3, Market = general line, ports fixed order Comp → Mom → Sat.
- **Where the mockup has no answer** (real data or states it does not show — e.g. 6 Momentum ideas, empty Sat, limit reached, no weekend plan, long Thai text): decide by `claude/uiux-concept.md` and **fit it into the existing TD6 layout** (inside a card section, the Market line, the title line or the To do line) — never add a new block or card. Examples: overflow → `+n ›`; empty section → hidden; empty card → one grey line; warning → amber chip in the existing line with `Fix ›`.
- **Report every deviation** from the mockup in a table: `where · mockup · built · why (rule #)`. Zero unexplained differences.

## Fix list
1. **Remove the `Act` row** (Main + Family · Normal · Open risk · Placed). Its numbers move to the **title line**: `Open risk M 0.15% · F 0% / 3% · placed 2/3 · Goal 0%` + Daily/Weekend (as mockup). The `Normal`/limit state shows only when not normal, as an amber chip in the title line (`⚠ Weekly limit · Fix ›`).
2. **Do now = one row, 3 equal columns** (grid, never wraps to a 2nd row at 1440): each item = time chip (`now` / `before 21:30` / `today`) · port-colour bar · ticker · ≤ 4 words detail · action. **Only item 1 has the dark button**; items 2–3 are plain text links (`Homework ›`), no outlined buttons, no long labels like "Homework → unlocks adds". Phone: stacked, same rules.
3. **Delete the old blocks below the cards:** Ideas card, To do card, Risk room card, `▸ Details`. Where their content goes:
   - port ideas (stock / Sat asset) → that port card's **Ideas** section; general ideas (theme, macro, no port) → **Market** line (`theme US 30 25 d late ›`, late = amber pill), max 2, rest `+n ›`.
   - To do → one **To do** line under the cards (`Comp homework 4 › · living-thesis 6 › · News 0 ›` + `Exec 2/2 ✓`), as mockup.
   - Risk room → already in each card header (`room M … · F …`) — remove the duplicate.
   - Details fold → removed (LG1 decides what's left).
4. **Card section order = SRTp priority (2 Dec), top → bottom: Holding → Ordered → Planned → Ideas** (all 3 cards; overrides the mockup order). Each section carries its own nudge in the row action (no extra lines):
   **Row actions must do something real** (each opens an existing sheet/page; no decorative labels). Action = short text link on line 1, right side, **≤ 12 characters, nowrap**; the reason goes on line 2 (wraps if needed, never "…"). Amber = action due now, grey = routine.
   | Section | Condition (data) | Line 1 action → opens | Line 2 shows |
   |---|---|---|---|
   | Holding | price within 0.5R of stop | amber `Near stop ›` → Manage sheet | `stop 110 · 0.3R away · −$528` |
   | Holding | TP1 reached (Sat) / 3R or 5R reached (Mom, MT1) | amber `Exit 50% ›` / `Sell ⅓ ›` → RX1/MT1 exit sheet | `TP1 2,340 hit` / `3R 176 hit` |
   | Holding | stop should move (after partial exit / trail rule) | amber `Move stop ›` → Move stop sheet (HF5) | `new stop 2,380` |
   | Holding | Comp add-on locked by homework | amber `Homework ›` → Homework page | `#11 · stop 110 · adds locked` |
   | Holding | nothing due | grey `Manage ›` → Manage sheet | `#11 · stop 110 · −$528` |
   | Ordered | order at broker | `Filled? ›` (amber from ≥ 1 trading day) → CL2 fill sheet; Cancel stays in ⋯ | `limit 59,350 · waiting 2 d` |
   | Planned | saved, not placed | amber `Place ›` → Place order sheet (same as Do now) | `buy #14,000 @ 78.75 · −฿52.5k` |
   | Ideas | idea, no plan | grey `Plan ›` → New plan prefilled from the idea | key number + `homework 0/3` |
   | Ideas | check date passed | amber `Check ›` → idea page | `3 d late` |
   - The same action may be in Do now (dark button) and in the card (text link). **No `in Do now ↑` label, no `not placed` word** (the section title says it).
   - Test: every row action opens its sheet/page (E2E click per row type); labels ≤ 12 chars; line 1 single line at 1440 / 1280 / 390 / 375 in all three cards (narrowest Mom 352px); nothing past the card edge.
   Do now picks from the same order (Holding actions first, then stale Ordered, then unplaced Planned, then ideas).
   **Compounder card body = these sections only.**
   **Per-port focus (SRTp 2 Dec) decides the sort inside Ideas / Planned and the one key number on each row:**
   - **Compounder** = quality at a fair price, close to the mean → sort by |% vs 40-wk avg| (closest first; homework-done first on ties) · row number `−3%` (vs 40-wk, plain).
   - **Momentum** = strongest RS while participation is broad → sort by RS (highest first; hot-sector names first on ties) · row number `RS 97`.
   - **Satellite** = clear trend, trade with it in small swings → sort by trend clarity (clearest first) · row number `↑ D` / `↓ 4H` (direction + timeframe).
   Holding keeps its own order (risk first). Remove the old boxed "COMPOUNDER FIRST · market pullback" block (bordered sub-card + Homework button); SCC becomes a normal row in Ideas (`SCC  Near 40-wk` · `no zone · homework 0/3` · `Plan ›`).
5. **Row anatomy (all cards):** line 1 ticker + account dot + small pill, action as short text link on the right (per the action table in point 4); line 2 one detail line (`#11 · stop 110 · −$528 · next buy #7 @ 140`). No outlined buttons in rows, no COMP tag inside the Comp card (the card already says it), no "Long" for Compounder rows.
6. **Stance = filled pill** (`Buy first` blue, `Selective` amber, `Swing` grey, `Bullish` green, `Add-on / Run` green) — currently plain bold text.
7. **Market line** includes macro arrows (XAU / BTC / US) + general ideas (point 3). ▸ and Playbook › at the end, not floating.
8. **Momentum Ideas:** max 3 rows + `+n ›` (ok as built); row action `Homework ›` as plain link (not blue button style).
9. Page must fit 1440×900 without page scroll with the real data shown in SRTp's screenshot (3 Do now, 1 idea, 1 planned, 2 holding / 6 Mom ideas / Sat empty).

## Tests (update `phaseTD6` / add `phaseTD6c`)
- No `Act` row; no Ideas/To do/Risk room/Details blocks on Daily Today.
- Do now: single row at 1440 (all items same top), exactly 1 dark button on the page under the top bar (+ New plan excluded).
- No outlined buttons inside port cards; stance is a filled pill.
- 1440×900 no document scroll with the screenshot fixture; 390/375 no overflow, no "…".
- Screenshots `docs/screenshots/td6c-{today-1440,today-390}.png` side by side with the mockup in the report.

When the FULL regression + hooks are green, push and give me the PR link. If anything fails or needs a decision, stop and ask me. Run suites one at a time.
