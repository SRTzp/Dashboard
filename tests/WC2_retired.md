# WC2 — expectation changes (old suites keep running; only what the brief changes was updated)

| Suite | Old expectation | New (WC2) | Why |
|---|---|---|---|
| wc1 | Compounder headers `STOCK · STATUS · VS 40-WK · HIGH · SECTOR · BUY ZONE · HOMEWORK` | `STOCK · STATUS · 40-WK ⓘ · HIGH · SECTOR · MY POSITION · BUY ZONE · HOMEWORK` | WC2 A |
| wc1 | one cell `−6% · −33%`; zone `— set ›`; homework `0 of 3` / `3 of 3`; per-row `Homework ›` button | two cells (40-WK, HIGH); `not set · Set ›`; pill `0 / 3 ›` / `✓`; no per-row button (4 pills instead) | WC2 A |
| wc1 | list-width probes at 700 / 775 px | removed — the list now fills its card at 1440 (checked by `phaseWC2`); narrower desktops scroll inside the card | WC2 A |
| wc1 | panel: `use 40-wk ±3%`; Fall line `stock −33% vs sector −10% from high → mostly the stock · check thesis`; `Not written yet · 0 of 3` + `AI thesis: none · …`; separate NEXT CHECK block | `Use 40-wk ±3% ›`; Fall folded into the Sector line (`… · mostly the stock` / `fell with the sector`, numbers in the tooltip); `Not written · 0 of 3` pill + `AI thesis none · …`; one `MY THESIS · NEXT CHECK` section | WC2 B (mockup B) |
| wc1 | phone line 2 `−6% · −33% · Tech ↘ · buy zone — · 0 of 3`, button `Homework ›`, sheet with section headings | 2 lines (`−6% 40-wk · −33% high · Tech ↘` / `#10 · … · buy zone Set ›`), pill `HW 0/3 ›`, merged-row sheet (Held · Stop · Price · Buy zone · Sector · My thesis · Next check) | WC2 D |
| cp1 | header `VS 40-WK · HIGH`; `−1% · −10%` in one cell; `— set`; phone `−1% · −10% · in 880–920` | new header; vs and high split; `not set · Set ›`; phone `−1% 40-wk · −10% high` + `… in 880–920` | WC2 A / D |
| hw1 | row shows `2 of 3` + secondary `Homework ›`; panel headings POSITION / PRICE CONTEXT on the phone sheet; `title` tooltip on every homework cell | pill `2 / 3 ›`, no row button; phone sheet has no section headings; the Compounder pill carries `aria-label="Homework 2 of 3…"` instead of a `title` | WC2 A / D |
| ic1 | Compounder panel stock line `Ideas · … · confirm 0/2 ›` (+ `invalidate n`) | `Idea · <title> · <bias> · <check date> ›` (one row). The confirm / invalidate counts stay on the Momentum panel (the invalidate check now selects a Momentum stock) | WC2 B |
