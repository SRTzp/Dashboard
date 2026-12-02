# IPH1 · iPhone audit + mechanical fixes + Journal empty month (LOCKED)

SRTp 1 Dec 2026. Run AFTER VS1 + TD6 are merged (branch `claude/iph1` from fresh origin/main). Rules = `claude/uiux-concept.md` rule 11 (copy it into `docs/` if missing). No redesign, no new features, desktop unchanged (except the Journal empty state, which shows on both).

## A · Automated audit (new tool `tests/iph1_audit.py`, kept permanent)
Open every tab and sub-tab (Today, Plan, Flow, Watch › Ideas/AI/My ideas/Momentum/Compounder/Screen, Journal, Port, Settings sections), every sheet / drawer / ⋯ menu / popover reachable by one tap from them (use the E2E1 dead-button crawl to find them), with the fixtures + one "long text" fixture (long Thai notes, long tickers, 8+ items). Viewports **390×844 and 375×667**, simulated top safe-area 47px. Check per view:
1. Text cut with "…" or `text-overflow:ellipsis` without a visible `more` · `scrollWidth > clientWidth` on any text element.
2. Anything past the screen edge (horizontal page scroll; element right > viewport).
3. Overlap of interactive elements (bounding boxes of buttons/links/inputs intersect; `elementFromPoint` at centre ≠ element).
4. Tap targets < 44×44.
5. Sheets: ✕ visible inside the viewport and below the safe area, also after scrolling the sheet; page behind does not jump.
6. More than one dark (primary) button in one card / sheet.
7. Desktop label column on phone (a label cell with empty space under it while content is squeezed).
8. A control alone on its own row only because it wrapped (filter chips not in one scroll row).
Output `docs/reports/IPH1-audit.md`: one table `view · check # · element · what · fix applied / proposed`, max 80 lines, worst first; plus totals per check.

## B · Fix (mechanical only)
- Fix every finding of checks 1–5 that has a mechanical fix (wrap instead of clip, `overflow-wrap:anywhere`, `min-width:0`, 44px hit area, menu clamping, sticky sheet header from HF10, `+n` for chips that do not fit).
- Checks 6–8 and anything that needs a layout/design decision: **do not change — list as "proposed"** in the report (goes to VS1).
- Re-run the audit after fixes; the report shows before → after counts.

## C · Journal: empty month
When the selected month has no trades (any account filter), the list shows one line instead of an empty table: `No trades in Dec yet · Nov (8) ›` (latest month with trades, its count; tap = switch to that month). No trades at all → `No closed trades yet`. Same on desktop and phone; plain grey text + the link (amber not needed — nothing to do).

## Tests
- New suite `phaseIPH1`: the audit runs and checks 1–5 = 0 findings on fixtures (or each remaining one listed as "proposed" with a reason); Journal empty month (Dec empty, Nov 8 → line + tap switches month; no trades → line).
- Desktop 1440: no layout change (existing suites green; screenshot diff of Today/Plan/Watch headers).
- Screenshots `docs/screenshots/iph1-{today,plan,watch-mom,watch-comp,journal-empty}-390.png`.

When the FULL regression + hooks are green, push and give me the PR link. If anything fails or needs a decision, stop and ask me. Run suites one at a time.
