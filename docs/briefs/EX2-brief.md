# EX2 · Execution helpers: Not placed · Check broker · Decide (LOCKED)

SRTp 3 Dec 2026. Problems: (1) plans are made but not executed, (2) orders / holdings get forgotten. Mockup `~/Documents/Dashboard/mockups/ex2-mockup.html` (copy into `docs/mockups/`). Branch `claude/ex2` from fresh origin/main (after TD6d). **Today layout unchanged** — only row text, one Do now item, and 3 sheets that open on tap (same sheet component as Place order / Filled; phone full-screen with ✕, desktop 480px). No auto pop-ups. Builds on old EX1 (Order working = Ordered, Missed → Journal › Not taken, Exec score).

## 1 · "placed 2/3" (title line) is tappable → sheet **Not placed**
Lists today's plans not placed (ticket line `#n @entry SL x TP/3R/5R x · −risk`) with dark `Mark placed` per row (= moves to Ordered, same as today's mark-placed path); placed ones show `✓ placed 09:12`.

## 2 · Do now item **Check broker** (once per trading day, until done) → sheet
- Grouped by account (MAIN / FAM): every Ordered + Holding row with ticket/position, `Edit` (opens existing edit), Ordered also `Filled?` / `Cancel`, and a **✓ per row** (44px) = matches broker (row turns green).
- Bottom dark button `Match the rest (n) ✓` ticks only unticked rows.
- Account header: `MAIN · 1/2 checked` → when all ✓: `checked 08:10`. Do now item shows `3 of 4 to check` and disappears when every account is fully checked today. Store `brokerCheck.{acct}.{date} = {rowIds, at}`.

## 3 · Plans that need a decision → **Decide** sheet (`decide ›` on the Planned row + Do now item)
Triggers (any one):
- **Stocks** (have daily prices): last close reached entry (long ≥ entry or within 1 %, short mirror) → `entry hit n d · decide ›` from the next day; **or** plan 3 trading days old and not placed.
- **Sat** (XAU / BTC / Brent / S50 — no prices): user taps `Alert hit ›` on the row → Decide opens immediately; **or** plan 2 trading days old and not placed (covers a forgotten Alert hit).
Row line 2 before a trigger: stocks `waiting · 2.1% to entry`, Sat `waiting for alert · plan 1 d`.
Sheet: reason line, ticket, dark `Mark placed`, outline `Review later ▾` (tomorrow / 3 days / next week → hides until then, then re-asks), outline `Drop…` (one reason → Journal › Not taken, same as Missed).

## Tests — `phaseEX2`
- Stock plan: close hits entry → decide next day; plan 3 d old → decide. Sat: Alert hit opens sheet; 2 d old → decide; Review later hides/re-asks; Drop writes Journal.
- Check broker: per-row ✓, Match the rest only unticked, account checked only when all ✓, Do now item count + disappears; next day re-appears.
- placed 2/3 tap → sheet; Mark placed moves the plan.
- Today layout unchanged (TD6d screenshot diff only on changed text); 390/375 no overflow, ✓ and buttons ≥ 44px.
- Screenshots `docs/screenshots/ex2-{notplaced,broker,decide}-{390,1440}.png`.

When the FULL regression + hooks are green, push and give me the PR link. If anything fails or needs a decision, stop and ask me. Run suites one at a time.
