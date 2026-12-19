# V4.9.1 handoff

- Branch `v491` in `/tmp/dashboard-v491`. The Watch page commit builds on the all-page WIP `da16b83`.
- Next page: **Flow**. Leave the remaining pages on the checklist. This page job ends at the local commit.
- Watch compares the mockup and Dashboard using the same mock-Firebase fixture. Side-by-side and pixel-diff PNGs are in `/tmp/v491-review`. The requested `~/Documents/Dashboard/v491-review` destination is outside the writable workspace.
- Open visual review: 16.67% unmatched pixels at 1440×900, 35.64% on the 390×844 list and 68.42% on its open-detail comparison. Shared header and account controls, mobile sheet treatment, row metrics and review eligibility account for visible differences. Pixel parity remains open. The per-page checklist below describes the implementation status.
- Watch checks: syntax passed and fixture interaction smoke passed at both sizes. 12/24 engine-map suites passed. Open suites: `hf10`, `ic1`, `lr5a`, `nt1`, `nt2`, `nt2c`, `phase363`, `phase364`, `qa3f1`, `wc1`, `wc2`, `wl2`. The failing logs include prior UI expectations for search, thumbnails, resizable lists, sheet geometry, labels and review indicators. Phase 363 WebKit aborted at launch. The Chromium rerun used single-process mode because the workspace blocked the default launch. Test assertions were left as-is.
- Logs: `/tmp/v491-watch-suites.kic8ph` and `/tmp/v491-watch-suites.KsMu0P` (final idea-suite reruns). Approval and the pinned full regression remain separate from this page job.

## ALL PAGES

- [ ] Not done — Except Today, use the exact same content container max-width and side padding as Today/mockup. Include the mockup’s week progress bar in the Momentum strip.

## TODAY DAILY

- [ ] Not done — Add “Today ⌄” chevron and use “·” in subtitles exactly as mockup.
- [ ] Not done — Add “Core · Main … Stop −$216” under the CCC box.
- [ ] Not done — Add “homework 0/3” sub-line to Momentum Stock rows.
- [ ] Not done — Lev empty state “ยังไม่มีแผน · เพิ่ม ›”.
- [ ] Not done — Add strip progress bar.

## WEEKEND

- [ ] Not done — Add the week picker in the hero (list real weeks, default current) with Strategy pill under it as in mockup.
- [ ] Not done — “Port strategy” in normal text (not grey) with green ✓ เสร็จ.
- [ ] Not done — Remove the sub-line under “ทบทวน Stop ทุกกลยุทธ์”.

## PLAN

- [ ] Not done — Remove the extra “CORE” badge.
- [ ] Not done — CCC card “Main / Risk $216” row and footer “● พร้อมส่ง · แก้ › · ดูคำสั่ง” (not “✓ Ready / Place order”).
- [ ] Not done — Holding cards footer “#15 · Manage ›” style and move “Homework → unlocks adds…” into the expander.
- [ ] Not done — Strip sits right under the columns at full container width.

## FLOW

- [ ] Not done — RRG labels use mockup font, colour per quadrant, bold, larger (not monospace black).
- [ ] Not done — Tails with dots and arrowheads as mockup.
- [ ] Not done — Axis labels (“RS-Momentum ↑”, “RS-Ratio · แข็งกว่า SPY →”) and footer “แตะชื่อกลุ่มเพื่อดูทิศทาง … ทุกกลุ่ม ›”. Remove the extra “as of…” caption.
- [ ] Not done — “ขยาย” text on the expand button.
- [ ] Not done — Weekly Impact dates short (“30 · 21:30 ICT”).
- [ ] Not done — Industry focus rows use name / sub-line (e.g. “XLI · Leading”) / action link as mockup.
- [ ] Not done — Header subtitle format as mockup.
- [ ] Not done — Strip cells with suffixes (“60% ของปกติ”).

## WATCH

- [x] Implemented — One row per idea = chip + title + “ติดตามแนวคิด” + date · bias. Remove thumbnail, “No scenario yet”, “Draft”, and “check …” lines.
- [x] Implemented — Filter chips on one row, no extra search button, and no counts on tabs (“Momentum Stock”, “Core”, “AI generated”).
- [x] Implemented — Detail chip + title + bias badge + Edit.
- [x] Implemented — Lavender “TradingView snapshot ↗” box and green Scenarios box (“Check · date”, Snooze 3d, Done) side by side.
- [x] Implemented — Technical / Sentiment box.
- [x] Implemented — “What happened?” input + Right / Partly / Wrong buttons.
- [x] Implemented — Move “Built on…” into the expander. No tall empty chart box.

## JOURNAL

- [ ] Not done — Only “Review ›” on the title row.
- [ ] Not done — Main/Both toggle and “ช่วงเวลา · เดือนนี้ ›” on tabs row (Week/Month/Quarter/All in the link’s menu).
- [ ] Not done — Chart subtitle “ผลสะสม · เรียงตามไม้ที่ปิด”, end-point dots, and mockup width.
- [ ] Not done — P&L card in USD (฿ in expander) and mockup Avg R / Win rate sizes.
- [ ] Not done — Execution rows with sub-line (“จากการทบทวน”).
- [ ] Not done — Trade row label “AAPL · Main”.

## PORT

- [ ] Not done — Strip cells with sub-labels (“สถานะเปิด”, “ต้นทุน / notional”) and mockup column widths.
- [ ] Not done — Holdings “มูลค่าสถานะ · ไม่รวมเงินสด” (market value if prices exist) + single bar + legend as mockup.
- [ ] Not done — “Main” badge after each symbol and Cash in regular weight.
- [ ] Not done — Momentum risk card “Main / Week · x / 5% / ฿… เหลือ” + bar + info box “Stock และ Lev ใช้เพดานร่วมกันภายในบัญชีเดียว” + note line.
