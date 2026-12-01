# HF10 · iPhone sheets: header overlap, ⋯ menu off-screen, no ✕ on Compounder sheet (LOCKED)

SRTp 1 Dec 2026, iPhone (390, real device, Safari/PWA). Branch `claude/hf10` from fresh origin/main. Fix + one shared sheet-header rule; no redesign. Desktop unchanged.

## Bugs seen
1. **Idea sheet (My ideas › open an idea)** — header: `✕` sits on top of `Edit` / `⋯` (Edit hidden behind ✕). Unfinished idea (no scenario): `⋯` drops to its own row on the left and its menu opens **off the left edge** (cut), covering the Scenarios card.
2. **Watch › Compounder › tap a stock (sheet from WC2)** — the sheet header (ticker, ✕) scrolls under the iPhone status bar; there is **no reachable ✕ / way out**.

## Fix — one rule for every full-screen sheet on phone (< 600px)
- Header row = sticky top inside the sheet, `padding-top: max(12px, env(safe-area-inset-top))`, white background, never scrolls away.
- Layout: line 1 = title (wraps, never under buttons) + `✕` pinned right (44×44, nothing overlaps it). Line 2 = meta (tag, date, pills) left + actions (`Edit`, `⋯`) right. Buttons never share space with ✕.
- `⋯` menus: anchored to the button, opening **inward** (right-aligned when the button is in the right half, left-aligned otherwise), clamped to 8px from the screen edges; above the content (z-index), close on outside tap / Esc; ≥ 44px items.
- Also allow closing a sheet by swipe-down on the header and by the browser back gesture if the app already supports it elsewhere (reuse, don't invent).
- Apply to: idea sheet (done + unfinished), Compounder sheet, Momentum sheet, Homework sheet, every other sheet found by `grep` for the shared sheet component — list them in the report.

## Tests — new suite `phaseHF10` (390×844 and 375×667, safe-area inset 47px simulated)
- For each sheet: ✕ visible at top, inside viewport, not overlapped (`elementFromPoint` at ✕ centre = ✕), ≥ 44px; after scrolling the sheet 2000px, ✕ still visible.
- Idea sheet done + unfinished: Edit, ⋯, ✕ do not overlap (bounding boxes); ⋯ menu fully inside viewport (left ≥ 8, right ≤ 382) in both cases.
- Compounder sheet: ✕ closes it; page scroll position unchanged after close.
- Desktop 1440 screenshots of the same views unchanged (pixel diff on header area only).
- Screenshots `docs/screenshots/hf10-{idea-open-390,idea-draft-390,idea-menu-390,comp-sheet-390}.png`.

When the FULL regression + hooks are green, push and give me the PR link. If anything fails or needs a decision, stop and ask me. Run suites one at a time.
