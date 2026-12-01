# VS1 · Calmer look + Momentum list + Screen rule row (LOCKED)

SRTp 1 Dec 2026 ("as you suggest"). Mockup: `~/Documents/Dashboard/mockups/vs1-mockup.html` + `vs1-orig-*.png` (copy into `docs/mockups/`); sections E (Momentum) and G (Screen) win over this text. **Today layout is NOT in VS1** (TD6 does it) — VS1 only applies the shared style tokens there. Branch `claude/vs1` from fresh origin/main. Function and numbers unchanged everywhere.

## A · Calm style (whole app, light theme)
- Page bg soft grey; cards white, radius 16, no border (very light shadow); gap between cards 20px.
- Inside cards: no boxed sub-cards / inner borders; rows split by one hairline; inner grey boxes (e.g. RS box, "Momentum: 70% until done" box) → plain sections with a small grey caps label.
- Labels: one style (11px caps, letter-spacing .07em, muted grey). Body 14.5, meta 13 sub-grey.
- Pills only for state (status, late/overdue, near-zone, mood). Tags like COMP/MOM/SAT/XAU/THEME/WATCH/NEWS = plain coloured/grey caps text, no box.
- **Port colours kept:** 3px left bar on port rows + coloured tag text — COMP teal #1f8a78 · MOM blue #2a5bbf · SAT purple #7b4fc4 (Today Act rows, Plan cards, anywhere a row belongs to a port).
- Colour meaning (rule 7) unchanged; side "Short" is sub-grey (red = money lost only).

## B · Watch › Momentum list (mockup E)
1. Per-row `Homework ›` button → amber pill in THESIS · HOMEWORK (`Not started · 0/3 ›`, `Homework 1/3 ›`; done `✓ 3/3` green). Tap = homework. One dark button = panel's.
2. New column **TO ENTRY**: planned → blue `4.2% to entry` (price vs plan entry/trigger); holding → `#n · ±% · ±R` (gain green, loss red); else `—`.
3. (holding position shown in TO ENTRY, no extra column)
4. Legend line (−6/−21/−42 %, new high) → ⓘ popover on `RS · high` header.
- Columns: STOCK · STATUS · SECTOR VS SPY · RS · HIGH ⓘ · TO ENTRY · THESIS · HOMEWORK · NEXT CHECK (WC3 earnings pill rules unchanged). Must pass ux3 "G clean" at 1280 + 1440 (no clipped cells) — if it does not fit, shorten labels, do not clip.
- Right panel: calm sections per mockup (no inner boxes); content unchanged.

## C · Watch › Screen (mockup G)
5. Rule line moves onto the preset row after `Reset`: `12M ≥ 85 · 3M ≥ 80 · 1M < 60 · ≤ 25% from high ⓘ · Edit rules ›`; liquidity part (price ≥ $10 · avg $vol ≥ $10M) and `custom` tag into the ⓘ. One row less. < 1280px may wrap (never clip).
- Right panel: calm sections, content unchanged.

## Tests — new suite `phaseVS1`
- No element on Today/Watch/Plan/Journal/Port has a border inside a card except hairline row dividers (selector check list in the report).
- Momentum: no row buttons; TO ENTRY values for planned / holding / none; ⓘ shows legend; ux3 green at 1280 + 1440.
- Screen: rule row is the same row as presets at 1440; ⓘ contains liquidity.
- Port bar colours present on Today Act rows (teal/blue/purple).
- 390: no overflow, no "…". Existing suites green (expectation changes in `tests/VS1_retired.md`).
- Screenshots `docs/screenshots/vs1-{today,mom,screen,plan}-1440.png` + `vs1-mom-390.png`.

When the FULL regression + hooks are green, push and give me the PR link. If anything fails or needs a decision, stop and ask me. Run suites one at a time.
