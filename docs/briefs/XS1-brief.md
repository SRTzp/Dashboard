# XS1 · Execution stats in Journal (data that already exists) (LOCKED, small)

SRTp 11 Dec 2026. Branch per chain. One compact block in Journal, no new tab. Uses EX2 `alertLog[]`, plans, Not taken (Missed/Drop), trades.

## Block "Execution" (Journal, folded line by default like the existing `▸ Execution · goal …` line; tap ▸ to open)
- Line (folded): `Execution · placed 7/9 plans · alerts 12 → entered 5 · skips 6` (this month; amber when placed < 80 %).
- Open (period chips This week / This month / 3 months):
  - Plans: made · placed · dropped (reasons) · median days plan → placed.
  - Sat alerts: fired (alertLog hit, manual + TVA1) · entered · `Skip · not a valid setup` count · not acted (expired).
  - Stocks: entry hit → placed within 1 day %.
  - Orders: average days Ordered → Filled; cancelled count.
  - Holdings: `Near stop` / `Exit 50%` actions taken on time vs late (from EX2/NG1 actions if logged; else hide).
- Plain numbers + one small bar per row; colours only with meaning (amber below goal, green ≥ goal). No charts library.

## Tests — `phaseXS1`
- Fixtures with alerts (hit/skip), plans (placed/dropped/expired), orders → every number correct per period; folded line text; 390 + 1440 no overflow, no "…"; Journal layout otherwise unchanged.

When the FULL regression + hooks are green, push and give me the PR link. If anything fails or needs a decision, stop and ask me. Run suites one at a time.
