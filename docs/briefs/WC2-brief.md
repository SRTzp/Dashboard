# WC2 · Watch › Compounder layout clean-up + earnings warning (LOCKED)

Approved by SRTp 30 Nov 2026. Mockup: `~/Documents/Dashboard/mockups/wc2-mockup.html` + `wc2-original.png` (copy both into `docs/mockups/` and this brief into `docs/briefs/`) (B desktop 1440, C iPhone 390, E earnings rules, D Original vs Proposed); the mockup wins over this text. Branch `claude/wc2` from fresh origin/main (after HF8 if it is merged; else from main). Code: WC1 block (`~32211`, list grid `~6228` `.cp1c`, panel `wc1PanelHtml` `~35170`). Compounder tab only; Momentum unchanged.

## A · List (desktop)
- Columns: STOCK · STATUS · 40-WK ⓘ · HIGH · SECTOR · **MY POSITION** · BUY ZONE · HOMEWORK. Grid fills the card width (no empty strip right of the last column); headers one line (`nowrap`), cells `nowrap`.
- MY POSITION: holdings `#n · ±% · ±$` (loss = red, gain = green, from the same numbers the panel uses); watching `not held` (grey).
- BUY ZONE not set → `not set · Set ›` (amber link, opens the existing buy-zone edit). Set → unchanged.
- HOMEWORK: one filled pill, whole pill = tap to Homework (same handler as the old button). Remove the per-row `Homework ›` buttons. Not done `0 / 3 ›` amber; done `✓` green.
- Legend lines (−6/−21/−42% and ▲ ▼ ?) move into the ⓘ popover on 40-WK. Footer = `Archived (n) ›` left, `↑↓ move · Enter = homework` right.
- List card and right panel: same top, same height (fill to viewport, no page scroll at 1440×900); Archived pinned at the card bottom; the list scrolls inside if long.

## B · Right panel
- Line 1 ticker + status pill + ⋯; line 2 `Compounder · hold 6 m – 3 y` (own line).
- One idea row: `Idea · <title> · <bias> · <check date> ›` + `+ Idea` (outline). No ticker repeat. 2+ ideas → first one + `+n`. Replaces both current idea rows.
- POSITION: Room shows the room text only (drop the repeated status words, e.g. "add-on planned"). Money losses red (`−$83`, `if stopped −$528`).
- MY THESIS · NEXT CHECK = one section: Thesis = filled amber pill `Not written · 0 of 3` (green when done), Sources line, `Next check  no date · Set ›` (amber link, existing date picker).
- One dark `Do homework ›` at the bottom (unchanged).

## C · Earnings warning (new)
- `EARN_WARN_DAYS = 14`. Date = existing `hw2EarnOf(it, hw2ScreenRow(it))`. Show when 0 ≤ days ≤ 14; no date / past date → nothing.
- List: inside the Homework pill: `0 / 3 · earnings 9 d ›` (amber) · homework done → `✓ · earnings 9 d` (blue) · day 0 → `earnings today`.
- Panel + phone sheet: one strip under the hold line. Homework not done: amber `⚠ Earnings 9 d · Tue 9 Dec · homework first`. Done: blue `Earnings 9 d · Tue 9 Dec · re-check after`. No new button. Must stay one line at 1440 in a 370px panel (wrap allowed on phone, never "…").

## D · Phone 390
- Row card: line 1 ticker + status pill + `HW 0/3 ›` (earnings: `HW 0/3 · earn 9 d ›`) at the right; line 2 `−26% 40-wk · −37% high · Semis ↘`; line 3 `#11 · −4.8% · −$83 · buy zone Set ›`. Chips row scrolls horizontally with icon actions at its end. Tap row → full-screen sheet with ✕ (content as mockup C right), sticky dark `Do homework ›`. Tap targets ≥ 44px, no "…".

## Tests — new suite `phaseWC2`
- 1440×900: no document scroll; list card and panel tops equal (±1px) and heights equal; no cell `scrollWidth > clientWidth`; exactly 1 dark button on the page area under the top bar; no `Homework ›` buttons in rows.
- Earnings fixture: 9 d (homework 0/3 → amber pill + amber strip), 9 d with homework done (blue), 0 d (`today`), 18 d (nothing), no date (nothing), past date (nothing).
- Idea row: 0, 1, 2 ideas. Position column: holding gain/loss, watching.
- 390×844: no horizontal overflow, no "…", tap targets ≥ 44, sheet opens/closes, page does not jump.
- WC1, IC1, CP1, HW2 and E2E1 suites still green (update only expectations this brief changes, log in `tests/WC2_retired.md`).
- Screenshots `tests/screenshots/wc2-{list-1440,panel-earn-1440,list-390,sheet-390}.png`.

When the FULL regression + hooks are green, push and give me the PR link. If anything fails or needs a decision, stop and ask me.
