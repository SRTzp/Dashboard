# TD6d — test changes (layout fixed first; a test is changed only where the brief changed the behaviour)

## Fixed in the layout (tests untouched)
| Suite | Check | Fix |
|---|---|---|
| lrf2 | 8 title and control share one baseline (±3px) | phone header row uses `align-items:baseline` (title, date and Daily/Wknd on one baseline) |
| lrf2 / lr2 | header height ≤ 64px at 390/360 | status line 26px, no extra top margin (header = 64px) |
| lrf2 | date drops "US …" at ≤ 380px | the forced "US 20:30" is now only for ≥ 381px |
| lr2 | Today height ≤ 106% of old layout | passes (1290 px vs 1291 budget); budget NOT changed |
| td6b | amber "⚠ CPI …" in the Satellite card title | the phone head name is `.td6d-nm` (the desktop `.td6b-nm` stays unique per card) |
| phaseIPH1 | tap target < 44 | hit-area neighbour test ignores controls hidden under a drawer (the Today Wknd button under the Manage drawer blocked the ✕ hit area); `.core-sheet` keeps the old rule (re1d: the extra area added 4px scroll height to the Cancel plan sheet) |
| td6d (own) | head name selector | phone head name is `.td6d-nm` |
| phase363 | webkit console 'preconnect fonts … offline' | network flake in the full run; passes on rerun (52/52) |

## Updated (the brief changed the behaviour)
| Suite | Check | Change |
|---|---|---|
| phase370 | tap targets ≥ 36px (Daily / Wknd / Goal) | looks stay compact; the tap target is the invisible ≥ 44px IPH1 hit area (`::before/::after`) — the scan measures that; `run_tests_td6d` asserts hit area ≥ 44×44 for Daily, Wknd, Goal |
| au2 | phone chip `0/N → N/N`, `N/N ✓` | phone status line reads `placed 0/N` / `placed N/N ✓` (brief line (c)) |
| md1 | goal beside the title with a 40px bar | phone: `Goal 20%` text on the one status line, no bar (brief) |
| td6b | time chips read via `textContent` | `innerText` (the phone short/full label pairs) |
| td6b | phone: a card with an action is open | every card is folded by default; the whole head opens it (brief) |
| td6c | section order, ticket and idea texts | order Planned → Holding → Ordered → Ideas; ticket / idea-title rows |
