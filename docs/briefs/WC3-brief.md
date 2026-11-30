# WC3 · Earnings warning on Watch › Momentum (LOCKED)

SRTp 30 Nov 2026: "yes" to the WC2 earnings warning on Momentum too. Run AFTER WC2 is merged (branch `claude/wc3` from fresh origin/main). Same pattern, same constant and helper as WC2 §C (`EARN_WARN_DAYS = 14`, `hw2EarnOf`), visual = **`~/Documents/Dashboard/mockups/wc3-mockup.html`** (copy into `docs/mockups/`; it wins over this text). No new column, no new button.

## Rules (Momentum = gap risk, not homework)
- Show when 0 ≤ days ≤ 14 and a date is known; otherwise nothing.
- **Holding** (any open lot): amber. List: filled pill `earnings 5 d` at the start of the **NEXT CHECK** cell, the existing next-check date kept after it (`· 12 Dec`). Panel + phone sheet: one strip under the header line `⚠ Earnings 5 d · Fri 5 Dec · check stop`.
- **Not held** (watching / planned / ordered): blue. Same pill place; strip `Earnings 9 d · Tue 9 Dec · gap risk`.
- Header meta adds `· n earnings within 14 d with a position` (amber) only when n > 0.
- Day 0: `earnings today`. Past date: hidden.
- Strip must be one line in the desktop panel (wrap allowed on phone, never "…"). Phone row: the pill sits at the right end of line 1 (where `check <date>` is shown today); status cell untouched.

## Tests — new suite `phaseWC3`
- Fixtures: holding 5 d (amber pill + amber strip), not held 5 d (blue), 0 d, 18 d (nothing), no date, past date.
- 1440 + 390: no overflow, no "…", one dark button per area unchanged, WC2 suite + E2E1 still green.
- Screenshots `tests/screenshots/wc3-{list-1440,panel-1440,list-390,sheet-390}.png`.

When the FULL regression + hooks are green, push and give me the PR link. If anything fails or needs a decision, stop and ask me. Run suites one at a time.
