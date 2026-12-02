# TD6c · Today matches the TD6 mockup (fix-up)

Branch `claude/td6c` (from origin/main 90fcd53) · brief `docs/briefs/TD6c-brief.md` · mockup `docs/mockups/td6-mockup.html` · tests `tests/run_tests_td6c.py` (+ `tests/td6c_common.py` = SRTp's screenshot fixture) · screenshots `docs/screenshots/td6c-{today-1440,today-390}.png`.

## What changed (Daily Today only — Weekend view, Plan / Watch / Flow untouched)
| Brief # | Done |
|---|---|
| 1 | The **Act row is gone**. Its numbers moved into the **title line**: `Open risk M … · F … / 3% · Placed n/m · goal …` + Goal + Daily / Weekend. Normal shows nothing; anything else = one amber chip `⚠ Weekly limit · Fix ›` (`Snapshot due`, `Half size`, `Sat reduced`, `Stopped · DD 20%` use the same chip; `Fix ›` opens Flow › Regime details as the old state button did). The red `n not taken` chip stays in the title line. |
| 2 | **Do now = one row, 3 equal columns** (CSS grid, never a 2nd row at 1440 / 1280; stacked on phone): time chip · port-colour bar · ticker · ≤ 4 words · action. Only item 1 has the dark button (`Place · F`); items 2–3 are plain text links. Picks in the order Holding actions → stale Ordered → unplaced Planned → idea check overdue → homework. |
| 3 | **Deleted below the cards:** Ideas card, To do card, Risk room card, `▸ Details`. Port ideas (stock / Sat asset) → the port card's **Ideas** section; general ideas → **Market** line (`theme US 30 [25 d late] ›`, max 2, `+n ›`). To do → **one To do line** (`Comp homework n › · living-thesis n › · Other n › · News n · Mine n ›` + `Exec x/y ✓`). Risk room = the `room …` in each card header (amber when full). |
| 4 | Section order **Holding → Ordered → Planned → Ideas** in all three cards; row actions per the brief's table (see below); per-port focus sort + one key number; the boxed *COMPOUNDER FIRST* block and the Compounder summary line are removed (SCC is a normal Ideas row `Near 40-wk · −3% · no zone · homework 0/3 · Plan ›`). |
| 5 | Row anatomy: line 1 = ticker · account dot (only with 2+ accounts) · small pill · key number · **one short text link** (right, ≤ 12 chars, nowrap); line 2 = one detail line (wraps, never `…`). No outlined buttons, no COMP tag, no `Long` on Compounder rows. |
| 6 | Stance = **filled pill**: `Buy first` blue · `Selective` amber · `Swing` grey · `Bullish` / `Add-on / Run` green. |
| 7 | Market line: SPY · SET · Credit / Equity · **macro XAU ▲ · BTC – · US ▼** (from the active Macro Playbook stance) · general ideas · `▸` and `Playbook ›` right after the text. The ⚠ news warning is only in the Satellite card title (as the mockup). |
| 8 | Momentum Ideas: max 3 rows + `+n ›`; action `Homework ›` as a plain link. |
| 9 | 1440×900 shows the whole page without scroll with SRTp's screenshot data. |

### Row actions (all open something that already exists)
| Section | Link | Opens |
|---|---|---|
| Holding · price within 0.5R of stop | amber `Near stop ›` | Manage sheet (the plan drawer, `bdOpen`) |
| Holding · TP1 hit (Sat) | amber `Exit 50% ›` | RX1 exit sheet |
| Holding · TP2 hit (Sat) | amber `Close rest ›` | RX1 close-rest sheet (existing, not in the brief's table) |
| Holding · 3R / 5R hit (Mom) | amber `Sell ⅓ ›` (`Move stop ›` when too few shares to split) | MT1 sheet |
| Holding · stop should move | amber `Move stop ›` | Move stop sheet (Core `coreStopOpen` / Sat HF5 `re1SatStopOpen`) |
| Holding · Comp add-on locked by homework | amber `Homework ›` | Homework page |
| Holding · add-on allowed / tripwire | amber `Add-on ›` / `Review ›` | Add-on sheet / the stock's Screen (both existing) |
| Holding · nothing due | grey `Manage ›` | Manage sheet |
| Ordered | `Filled? ›` (amber from 1 day) | CL2 record-fill sheet (Cancel stays in the Manage sheet reached by tapping the row) |
| Planned · ready | amber `Place ›` | Place order sheet |
| Planned · passed entry / wrong side / needs fixing | amber `Missed? ›` / `Fix ›` / `Complete ›` | the existing Not taken / flip-side / complete flows |
| Planned · blocked or not near entry | grey `Open ›` | plan drawer |
| Ideas | grey `Plan ›` (Comp, Sat) / `Homework ›` (Mom, homework open) | New plan prefilled with the ticker / homework page |
| Ideas · check date passed | amber `Check ›` | the idea page |

## Deviations from the mockup (every difference, with the rule)
See the table in the PR / report — kept in `docs/TD6c-deviations.md`.
