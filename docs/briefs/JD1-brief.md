# JD1 · Delete a Journal entry (e.g. test trades) (LOCKED, small)

SRTp 11 Dec 2026: "I want to delete Journal entries whose reason is testing." Branch `claude/jd1` from fresh origin/main. No layout change.

## 1 · One entry
- Journal right panel (trade detail) → existing `⋯` (add one if the panel has none, top-right, 44px) → `Delete entry…` (red text).
- Confirm sheet (in-app sheet, not a browser pop-up): `Delete BTCUSD SAT · 29 Nov · −1.2R · −$138?` + `This removes it from Journal, stats and R totals.` Buttons: outline `Cancel` · red `Delete`.
- After delete: row disappears, toast `Deleted · Undo` (uses the Display pop-up time, ≥ 5 s); Undo restores the trade exactly (same id, fields, links to its plan/idea).
- Linked plan/idea: unlink (plan keeps its history but no trade); no other data deleted.

## 2 · All test entries at once
- Journal filter row: when ≥ 1 closed trade has reason/lesson text matching `test` / `testing` / `ทดสอบ` (case-insensitive) or the reason chip `Testing`, show a small grey link `n test entries · Delete…` at the end of the row.
- Opens the same confirm sheet listing them (ticker · date · R, max 10 + `+n`), `Delete n` red; one Undo restores all.

## Data
- Remove from the account book (`getBook(acc).trades`) + `saveBook(acc)`; keep a soft copy `deletedTrades[{trade, at}]` for 7 days (Undo + safety), then purge on load.
- Stats, R totals, Exec score, risk room recompute after delete/undo.

## Tests — `phaseJD1`
- Delete one → gone from Journal + stats; Undo → identical; after 7 days purged.
- Bulk: only matching entries listed; Delete n removes exactly those; Undo restores all.
- Open trades cannot be deleted from Journal (menu item hidden) — only closed.
- 390 + 1440: sheet fits, buttons ≥ 44px, no overflow.

When the FULL regression + hooks are green, push and give me the PR link. If anything fails or needs a decision, stop and ask me. Run suites one at a time.
