# IN1 — before coding: readers of the removed fields (for the PR description)

Names in the brief (`coreCap`, `satCapUsd`, `cashReserve`) do not exist in the code. The real stored fields are `settings.capital.core` (฿), `settings.capital.satB` ($), `settings.strategicCash` (฿), `settings.pools`. The tactical risk box and the old loss-limit boxes are already gone from the visible Settings (RK1); only hidden `data-rk1-hidden` sections remain (tactical TP1/TP2, routine, news — kept, `run_tests_rk1` asserts them).

| # | reader (index.html) | what it does with the old value | replacement | clear? |
|---|---|---|---|---|
| 1 | RE1 adapter `build` (~8716) and its twin (~8962): `coreV + satV` | "entered-capital PROXY" equity basis when no confirmed snapshot exists | snapshot Total; none → "No snapshot yet · Set ›", no proxy | yes (but fixtures without a snapshot change) |
| 2 | `portCapTHB(k)` (16336) → `statsFor` (Journal % of capital, 16529), `planAcctBundle` Hold/Plan % of port tank (16650), `computePortHoldingsBySymbol` (19323, 19339), `ln3Holdings` (19499), `renderPortfolioMix` pies (19875) | per-PORT money as a denominator (Core ฿ / Sat $×fx) | split Core / Sat if filled; **no answer if no split** | **NO** |
| 3 | `totalTHB()` (16396) → `summarize` overall stats (16528), `mixAcctStats` (19410), `mixCombinedHoldings` (19433) | account total = Core + Sat + Strategic Cash | snapshot Total | yes |
| 4 | `poolsOf(A)` (16900) | pool ฿ per Momentum / Compounder / Sat = pool % × (Core + Sat) | allocation cap % × snapshot Total (brief) | yes |
| 5 | `satV2Money(accId)` (24456) | Sat money for Main / Tactical sizing from Core + pools | cap % × Total (Sat) | mostly (Strategic Cash was excluded before; Total includes cash) |
| 6 | `satCantSize` (25215) | refuses to size a Sat plan when `capital.satB` is empty ("Sat capital not set", link `cap-sat`) | Total from snapshot; none → "No snapshot yet · Set ›" | yes |
| 7 | `set1CheckItems` (19540), `set1AcctSm` summary, `updTotal`/`poolHint` helpers (24065–24083), `saveSettings` (24114), `fillSettings` (23971) | Setup check + the Settings form itself | rewritten for the read-only row | yes |

Open question (item 2): when the snapshot has no split, what is a port's money for percentages? Proposed: cap % × snapshot Total (the Allocation caps, same rule as the brief's "room").
