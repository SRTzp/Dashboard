# TD6 · Today = Do now · Market · 3 port cards (heads from the Weekend plan) (LOCKED)

SRTp 1 Dec 2026. Mockup: `~/Documents/Dashboard/mockups/td6-mockup.html` (desktop 1440 + iPhone 390 + Weekend step) — wins over this text; copy into `docs/mockups/`, brief into `docs/briefs/`. Run AFTER VS1 (uses its calm style + port colours). Branch `claude/td6` from fresh origin/main. Rules: `claude/uiux-concept.md`. Every number shown today stays reachable (nothing lost, only moved).

## Layout (Daily view)
1. Title line: date · US open · Open risk M/F · placed n/3 · Goal · Daily/Weekend.
2. **Do now** (one line): top 3 items across all ports by priority (below) with time chip (`now` / `before 21:30` / `today`); one dark button (first item's action).
3. **Market** (one line, ▸ expands): SPY/SET · Credit/Equity regimes · macro · general ideas (no port) with dates (late = amber pill) · Playbook ›. News warning ≤ 24 h before a key event: amber `⚠ CPI Wed 20:30`.
4. **3 port cards** side by side (phone: stacked, folded to head + 1 line, ▾): Compounder teal · Momentum blue · Satellite purple (3px top bar). Card header = name + risk room for that port (M/F).
5. To do (one line) + Exec.

## Card head (from the Weekend plan, editable mid-week with ✎ → small sheet that edits the same weekend data)
- Line 1 sentence + line 2 are **fixed defaults per stance** (not editable; editable = stance, Mom sectors, Sat assets/Big move, note):
  | Port · stance | Line 1 | Line 2 |
  |---|---|---|
  | Comp · `Buy first` (pullback) | `Pullback 75% — buy quality near 40-wk` | `40wk · SCC −3% · GOOGL −18% …` (closest by % vs 40-wk avg) |
  | Comp · `Add-on / Run` (risk-on) | `Uptrend 100% — add at 10-wk, or hold & run` | `10wk · NVDA +2% · GOOGL −1% …` (holdings closest to 10-wk avg = add zone; the rest just run with their stop). Uses `ema10w` from the prices job. |
  | Mom · `Selective` (risk-off) | `Risk-off 60% — only strongest RS` | sectors picked at the weekend (none → top 3 hot) |
  | Mom · `Bullish` (risk-on) | `Risk-on 100% — leaders of top sectors` | `leaders · Semis NVDA 98 · Software RPD 99 …` (highest-RS stock of each top-3 sector, from Screen data; RS ≥ 90, ≤ 15% from high) |
  | Sat · `Swing` | `Focus · XAU ↑ · BTC ↓ · TP 2–3R` | `No big move` or `Big move · XAU ↑ · Day · run trend ›` |
- Percent shown is plain (no label): vs 40-wk in Buy first, vs 10-wk in Add-on / Run.
- **Line 1 never wraps and is never cut** (line 2 + the note line need the space). Each stance has a full and a short form; the app measures and uses the full form when it fits on one line, else the short form (phone 390/375 and narrow desktop):
  Buy first → `Buy first · near 40-wk` · Add-on / Run → `Add-on / Run · 10-wk` · Selective → `Selective · strongest RS` · Bullish → `Bullish · sector leaders` · Swing → `Swing · XAU ↑ BTC ↓ · TP 2–3R`.
  Measured in the mockup at 1440: full forms fit (Comp card 431px, Mom 352, Sat 361) incl. the ✎ icon. Test: line-1 height = one line at 1440, 1280, 390, 375 for every stance.
- **My note (optional):** last line of the head, grey italic in quotes, no label, max 90 chars (wraps, never "…"). Not written → no line at all. Written in the Weekend step or via ✎.
- **Compounder:** pill `Buy first` (pullback) / `Add-on / Run` (risk-on) — lines per the table above.
- **Momentum:** pill `Selective` (risk-off) / `Bullish` (risk-on) — lines per the table above; rows fill the width, rest `+n`, never overflow. Cooling sectors only in Flow.
- **Satellite:** line 1 `Swing · Focus · XAU ↑ · BTC ↓ · TP 2–3R` (1–2 assets + direction; TP text from `R_MARKS.sat`) · line 2: no Big move → grey `No big move` (TP 2–3R on line 1 applies) · Big move set → `Big move · XAU ↑ · Day · run trend ›` (only that asset may run past 3R). No text repeated between the two lines. News warning (≤ 24 h before a key event) sits in the card title: `Satellite ⚠ CPI Wed 20:30`.
- No weekend plan this week → regime default + amber `Weekend plan not set · Plan ›`. Regime changed since the plan → amber `regime changed · review ›`. Never auto-overwrite SRTp's plan.

## Card body (priority order)
- Comp / Mom: **Ideas** (no plan) → **Planned** (not placed) → **Ordered** (at broker) → **Holding** (filled). Empty sections hidden. Max 3 per section + `+n ›`. Item already in Do now shows `in Do now ↑` (no second button).
- Sat: Ordered → Holding (plans come from alerts/setups as today).
- Sorting: Holding by risk (nearest stop / largest if-stopped first); Planned/Ideas by distance to entry/zone (nearest first); Comp boosted in pullback.
- Priority levels for Do now and order: 1 protect money (near/past stop, TP hit, wrong side, invalidated, stale order) · 2 time (earnings ≤ 3 d held, idea check overdue, price at entry ≤ 3 %) · 3 opportunity (distance) · 4 prep (homework of near names first) · 5 info.

## Weekend: new step "Port strategy" (replaces the old "pick assets for the week" Sat step)
- Comp: stance dropdown + optional note. Mom: stance + sector chips (optional) + optional note. Sat: + optional note. Sat: Swing assets (max 2, each ↑/↓) + optional Big move (asset · ↑/↓ · timeframe · link idea).
- Stored per account owner per week (`weekPlan.<wk>.ports`). Migration: old Sat weekly picks → Swing assets of the current week (once). Remove the old step + its Today/Plan links (list removed code in the report). Weekly Impact stays in Flow as data only.

## Ideas: port + type
- Every idea gets `port` (comp / mom / sat / general) and `type` (view / trade / bigmove). Existing ideas: infer port from market/ticker (stock → comp if on Compounder list, else mom; XAU/BTC/BR/S50 → sat; theme/macro → general), type = trade if linked to a plan else view. Show a one-time "check port" chip on ideas where inference was unsure. New idea form: port + type chosen first (2 dropdowns).
- general ideas → Market line; port view ideas → card head ▸; trade/bigmove → card body / Sat line 2.

## Tests — new suite `phaseTD6`
- Fixtures: pullback week with full weekend plan; no plan; regime changed; Sat with/without Big move; empty ports; 8+ items in a section.
- Do now = correct top 3 by levels; no item has two action buttons on the page; empty sections hidden; `+n` shows.
- Edit via ✎ on Today → Weekend data changed → Weekend view shows it.
- Migration of old Sat picks + idea port/type inference (idempotent).
- 1440×900: no page scroll with fixtures; 390 + 375: IPH1 audit checks 1–5 = 0. E2E1, WC2/WC3, IC1, HF8/HF9, RK2 green (expectation changes in `tests/TD6_retired.md`).
- Screenshots `docs/screenshots/td6-{today-1440,today-390,weekend-1440,weekend-390,noplan-1440}.png`.

When the FULL regression + hooks are green, push and give me the PR link. If anything fails or needs a decision, stop and ask me. Run suites one at a time.
