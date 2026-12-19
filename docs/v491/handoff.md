# V4.9.1 handoff

- Branch `v491` in `/tmp/dashboard-v491`. The Watch page commit builds on the all-page WIP `da16b83`.
- Next page: **Flow**. Leave the remaining pages on the checklist. This page job ends at the local commit.
- Watch compares the mockup and Dashboard using the same mock-Firebase fixture. Side-by-side and pixel-diff PNGs are in `/tmp/v491-watch-tests-review`. The requested `~/Documents/Dashboard/v491-review` destination is outside the writable workspace.
- Watch phone detail at 390×844 improved from 68.42% to 50.06% unmatched pixels. It uses the My ideas label, round close control, compact Edit row, and the mockup result-button styling. Results stay disabled before the effective check date and tapping shows the date. The Edit sheet contains the actions menu. Pixel parity remains open.
- Follow-up Watch suites: 11/12 passed, with Phase 363 skipped after WebKit aborted at launch. Pass. Test journeys and assertions were retained. HF10 compares the selected desktop headers pixel-for-pixel against the V4.9.1 Watch page before the phone changes.
- Chromium required single-process mode in this workspace. Logs: `/tmp/v491-watch-suites.22ZqIL`, `/tmp/v491-watch-suites.B2OL1n`, `/tmp/v491-watch-suites.lMELfm`. Full regression on the Mac remains pending.

| Suite | Classification | Change or result |
| --- | --- | --- |
| hf10 | parked-flag / selector-update | Restored the original mobile detail header for the hit-area and menu checks. Kept the exact desktop pixel comparison with the V4.9.1 desktop selector and baseline. |
| ic1 | parked-flag / selector-update / app-fix | Restored row details and the invalidate title badge. Kept criterion actions and fixed desktop scrolling. |
| lr5a | parked-flag / selector-update / app-fix | Restored the shared legend, asserted mockup labels, and kept archive rows within the phone viewport. |
| nt1 | parked-flag / selector-update / app-fix | Restored search, chart, row details and Flow context. Updated date-gated review and Journal navigation expectations. Fixed overflow and kept tap targets reachable. |
| nt2 | parked-flag / app-fix | Tested the restored chart layout, search, row metadata, splitter and scenario shortcuts. Fixed restored scenario styling and card scrolling. |
| nt2c | parked-flag / app-fix | Restored the AI list splitter and kept its width through redraws. |
| phase363 | WebKit skipped | The original suite remains intact for the full Mac regression. |
| phase364 | app-fix | Restored scroll access to the AI value-chain checkboxes. |
| qa3f1 | app-fix | Aligned Homework footer controls at 1280px. |
| wc1 | selector-update | Preserved the market and regime pill ordering check with the current inline spacing. |
| wc2 | app-fix | Kept the desktop Watch columns within the viewport. |
| wl2 | app-fix | Let the phone row's RS line span both columns and wrap without overlap. |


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
