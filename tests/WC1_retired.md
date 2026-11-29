# WC1 — expectation changes (old tests keep running; only the wording of what the design replaces changed)

| Suite | Old expectation | New (WC1) | Why |
|---|---|---|---|
| md1, cp1 | MARKET row = `SPY … · SET …` + two ● dot buttons (tooltips `HYG/IEI red · 20d`, tap shows tooltip) | numbers + two pills `Credit red · 20d` / `Equity red · 20d` (amber = red, green = green); no dots, no tooltip tap | WC1 A |
| md1 | normal market: dots green (rgb 31,157,107) | pills green text (rgb 14,107,76) | WC1 A |
| lr2 | iPhone Today height ≤ old +3 % | ≤ old +6 % | pills may wrap to a 2nd MARKET line on 390 (brief allows it) |
| cp1 | Compounder header `VS 40-WK` · `BUY ZONE`; cells `−1%` / `above 250–265` grey pill; phone `vs 40-wk −1% · in zone` | header `VS 40-WK · HIGH`; cell `−1% · −10%`; outside zone = plain `250–265`; phone line `−1% · −10% · in 880–920 · 3 of 3` | WC1 B2 |
| hw1 | Compounder list homework cell `2 of 3 · <first missing>`; panel with Homework n of m, Why on Watch, I believe, Not proven, size line, `Continue homework ›`, zero dark buttons | cell `2 of 3`; panel = POSITION · PRICE CONTEXT · MY THESIS · NEXT CHECK + one dark `Do homework ›`; Not proven stays on the Homework page | WC1 B2/B3 |
| (job) | `pick_rs_tickers` unchanged; sector ETFs added at the call site (`with_sector_etfs`) so rs1_selftest still holds | — | WC1 B3 Fall line needs sector ETF offHi |
