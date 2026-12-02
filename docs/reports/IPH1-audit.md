# IPH1 — iPhone audit (390×844 · 375×667, safe area 47 px)

Tool: `python3 tests/iph1_audit.py` (permanent). Checks 1–5 are fixed mechanically; 6–8 and anything needing a layout decision are **proposed** (for VS1). Same finding on both viewports counts once.

| # | check | before | after |
|---|---|---|---|
| 1 | text cut / clipped | 6 | 0 |
| 2 | past the screen edge | 0 | 0 |
| 3 | interactive overlap | 25 | 27 |
| 4 | tap target < 44 | 342 | 80 |
| 5 | sheet ✕ / safe area | 0 | 0 |
| 6 | > 1 dark button | 17 | 17 |
| 7 | label column on phone | 0 | 0 |
| 8 | control alone on a wrapped row | 0 | 0 |

| view | # | element | what | fix applied / proposed |
|---|---|---|---|---|
| Flow | 1 | `span.ffRegLbl ‹ div.ffRegRow` | overflows · "" 49>44 | fixed |
| Flow | 1 | `small ‹ summary` | ellipsis · "" 126>122 | fixed |
| Journal | 1 | `td ‹ tr` | overflows · "" 84>79 | fixed |
| Port | 1 | `b ‹ div.re1-pr` | overflows · "" 80>78 | fixed |
| Port | 1 | `span.m ‹ div.it` | ellipsis · "" 107>105 | fixed |
| Today · Daily | 1 | `span.t ‹ div.td6b-l1` | overflows · "Risk-on 100% — leaders of top sectors" 225>206 | fixed |
| Settings · System | 3 | `select[data-lr-def-market] ‹ div.lrDefR × input.nm[data-en1h` | boxes overlap 78x14 · "US" / "Family" | proposed — no mechanical fix |
| Settings · System | 3 | `input[data-lr-def-port] ‹ label × input.nm[data-en1h] ‹ div.` | boxes overlap 13x13 · "MMT" / "Family" | proposed — no mechanical fix |
| Settings · System | 3 | `input[data-lr-def-port] ‹ label × button.small ‹ div.acctRow` | boxes overlap 13x13 · "COMP" / "Switch" | proposed — no mechanical fix |
| Settings · System | 3 | `input[data-lr-def-brokers] ‹ div.lrDefR × summary ‹ details.` | boxes overlap 212x15 · "IBKR, Webull" / "F Defaults for new plans" | proposed — no mechanical fix |
| Settings · System | 3 | `input[data-lr-def-sat] ‹ div.lrDefR × summary ‹ details.lrDe` | boxes overlap 212x13 · "XAUUSD, BTCUSD, S50, BRENT" / "F Defaults for new plans" | proposed — no mechanical fix |
| Settings · System | 3 | `select[data-lr-def-market] ‹ div.lrDefR × button.small ‹ div` | boxes overlap 10x10 · "US" / "Switch" | proposed — no mechanical fix |
| Watch (fixture) · Ideas | 3 | `button.nt1-chip[data-nt1-aif] ‹ div.nt1-chips × button.btn.i` | boxes overlap 30x44 · "Ready" / "Import JSON" | proposed — no mechanical fix |
| Watch (fixture) · Ideas | 3 | `button.nt1-chip[data-nt1-aif] ‹ div.nt1-chips` | centre covered by button.btn.ic[data-idea-import-top] ‹ span.nt1-lr · "Ready" | proposed — no mechanical fix |
| Watch (fixture) · Ideas | 3 | `button.nt1-chip[data-nt1-aif] ‹ div.nt1-chips` | centre covered by svg ‹ button.btn.ic · "Ready" | proposed — no mechanical fix |
| Watch (fixture) · Momentum list | 3 | `button.lr5-fs[data-wl-focus] ‹ span.l1 × button.vs1-hw[data-` | boxes overlap 24x24 · "☆" / "Not started · 0/3 ›" | proposed — no mechanical fix |
| Watch (fixture) · Momentum list | 3 | `select.wl1-exq[data-wl1-exq] ‹ span.c-stock × button.vs1-hw[` | boxes overlap 16x42 · "Exch? NASDAQ NYSE AMEX ARCA CBOE BATS OT" / "Not started · 0/3 ›" | proposed — no mechanical fix |
| Watch (fixture) · Momentum list | 3 | `button.lr5-fs[data-wl-focus] ‹ span.l1` | centre covered by button.vs1-hw[data-vs1-hw] ‹ span.c-hw.wl1-hwt · "☆" | proposed — no mechanical fix |
| Watch · Homework | 3 | `button.lr5-fs[data-wl-focus] ‹ span.l1 × button.vs1-hw[data-` | boxes overlap 24x24 · "☆" / "Not started · 0/3 ›" | proposed — no mechanical fix |
| Watch · Homework | 3 | `select.wl1-exq[data-wl1-exq] ‹ span.c-stock × button.vs1-hw[` | boxes overlap 16x42 · "Exch? NASDAQ NYSE AMEX ARCA CBOE BATS OT" / "Not started · 0/3 ›" | proposed — no mechanical fix |
| Watch · Homework | 3 | `button.lr5-fs[data-wl-focus] ‹ span.l1` | centre covered by button.vs1-hw[data-vs1-hw] ‹ span.c-hw.wl1-hwt · "☆" | proposed — no mechanical fix |
| Watch · Ideas | 3 | `button.nt1-chip[data-nt1-aif] ‹ div.nt1-chips × button.btn.i` | boxes overlap 30x44 · "Ready" / "Import JSON" | proposed — no mechanical fix |
| Watch · Ideas | 3 | `button.nt1-chip[data-nt1-aif] ‹ div.nt1-chips` | centre covered by button.btn.ic[data-idea-import-top] ‹ span.nt1-lr · "Ready" | proposed — no mechanical fix |
| Watch · Ideas | 3 | `button.nt1-chip[data-nt1-aif] ‹ div.nt1-chips` | centre covered by svg ‹ button.btn.ic · "Ready" | proposed — no mechanical fix |
| Watch · list | 3 | `button.lr5-fs[data-wl-focus] ‹ span.l1 × button.vs1-hw[data-` | boxes overlap 24x24 · "☆" / "Not started · 0/3 ›" | proposed — no mechanical fix |
| Watch · list | 3 | `select.wl1-exq[data-wl1-exq] ‹ span.c-stock × button.vs1-hw[` | boxes overlap 16x42 · "Exch? NASDAQ NYSE AMEX ARCA CBOE BATS OT" / "Not started · 0/3 ›" | proposed — no mechanical fix |
| Watch · list | 3 | `button.lr5-fs[data-wl-focus] ‹ span.l1` | centre covered by button.vs1-hw[data-vs1-hw] ‹ span.c-hw.wl1-hwt · "☆" | proposed — no mechanical fix |
| overlay sysOverlay | 3 | `select[data-lr-def-market] ‹ div.lrDefR × input.nm[data-en1h` | boxes overlap 78x14 · "US" / "Family" | proposed — no mechanical fix |
| overlay sysOverlay | 3 | `input[data-lr-def-port] ‹ label × input.nm[data-en1h] ‹ div.` | boxes overlap 13x13 · "MMT" / "Family" | proposed — no mechanical fix |
| overlay sysOverlay | 3 | `input[data-lr-def-port] ‹ label × button.small ‹ div.acctRow` | boxes overlap 13x13 · "COMP" / "Switch" | proposed — no mechanical fix |
| overlay sysOverlay | 3 | `input[data-lr-def-brokers] ‹ div.lrDefR × summary ‹ details.` | boxes overlap 212x15 · "IBKR, Webull" / "F Defaults for new plans" | proposed — no mechanical fix |
| overlay sysOverlay | 3 | `input[data-lr-def-sat] ‹ div.lrDefR × summary ‹ details.lrDe` | boxes overlap 212x13 · "XAUUSD, BTCUSD, S50, BRENT" / "F Defaults for new plans" | proposed — no mechanical fix |
| overlay sysOverlay | 3 | `select[data-lr-def-market] ‹ div.lrDefR × button.small ‹ div` | boxes overlap 10x10 · "US" / "Switch" | proposed — no mechanical fix |
| Core weekly-close price sheet | 4 | `button.ccBtn ‹ div.ccFoot` | 66x36 · "Cancel" | proposed — no mechanical fix |
| Core weekly-close price sheet | 4 | `button#cpxSave.ccBtn.pri[data-enter-primary] ‹ div.ccFoot` | 56x36 · "Save" | proposed — no mechanical fix |
| Core weekly-close price sheet | 4 | `input#cpxPx[data-en1h] ‹ div.ccF` | 358x36 · "50.5" | fixed |
| Core weekly-close price sheet | 4 | `input#cpxDate ‹ div.ccF` | 358x36 · "2026-10-02" | fixed |
| Core weekly-close price sheet | 4 | `input#cpxEma[data-en1h] ‹ div.ccF` | 358x36 · "" | fixed |
| Flow | 4 | `button#brandSync.brandSync ‹ div.brand` | 15x44 · "Sync: Synced · all devices" | proposed — no mechanical fix |
| Flow | 4 | `div.ln3-fr[data-ff-row] ‹ div.ln3-fhero` | 302x36 · "" | proposed — no mechanical fix |
| Flow | 4 | `summary ‹ details.ln3-sec` | 300x36 · "" | proposed — no mechanical fix |
| Flow | 4 | `div.ffRegWarn[data-ln3-qt-warn] ‹ details.ln3-sec` | 300x34 · "" | proposed — no mechanical fix |
| Flow | 4 | `button.on-cur ‹ span.ffSeg` | 55x36 · "" | proposed — no mechanical fix |
| Flow | 4 | `summary ‹ details#rrLegend.rr-leg` | 300x36 · "" | proposed — no mechanical fix |
| Flow | 4 | `button.small[data-ln3-qt-edit] ‹ div.ln3-qt` | 62x36 · "" | proposed — no mechanical fix |
| Flow | 4 | `button ‹ span.ffSeg` | 53x36 · "" | proposed — no mechanical fix |
| Flow | 4 | `select.lr4-wksel[data-bd-wk] ‹ span.lr4-wkb` | 99x36 · "21–25 Sep 28 Sep – 2 Oct 5–9 Oct" | fixed |
| Flow | 4 | `button.mood[data-lr4-mood] ‹ div.l1` | 198x24 · "Risk-on new entries 100%" | fixed |
| Flow | 4 | `button.lr4-lnk[data-bd-addasset] ‹ div.lr4-sh` | 52x16 · "＋ Asset" | fixed |
| Flow | 4 | `button.bd-star[data-bd-focus] ‹ div.r1` | 20x20 · "★" | fixed |
| Flow | 4 | `button.bd-star[data-bd-focus] ‹ div.r1` | 20x20 · "☆" | fixed |
| Flow | 4 | `button ‹ div.lr4-seg.sm` | 30x36 · "D" | fixed |
| Flow | 4 | `button ‹ div.lr4-seg.sm` | 33x36 · "W" | fixed |
| Flow | 4 | `button.lr4-lnk[data-lr4-allsec] ‹ div.lr4-none` | 96x16 · "All 23 sectors ›" | fixed |
| Flow | 4 | `span.rsChip.ghost ‹ div.ln3-when` | 63x24 · "" | fixed |
| Flow | 4 | `button.rsChip.green[data-rm1-chip] ‹ span.ffRegChips` | 256x36 · "" | fixed |
| Flow | 4 | `button.ln1-link[data-wi-paste] ‹ div.wiHd` | 44x40 · "" | fixed |
| Flow | 4 | `button#ffThemesBtn.wlCollapseBtn ‹ h2` | 18x36 · "" | fixed |
| Flow | 4 | `button.on-cur[data-rr-f] ‹ span.ffSeg` | 39x36 · "" | fixed |
| Flow | 4 | `button[data-rr-f] ‹ span.ffSeg` | 71x36 · "" | fixed |
| … | | | 332 more (see `IPH1-audit-before.json`) | |
