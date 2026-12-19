# V4.9.1 handoff

- Branch `v491` in `/tmp/dashboard-v491`. Current commit `632bc78`. The visual work is uncommitted.
- Pages with implementation and captured comparisons: Today Daily and Weekend, Plan, Flow, Watch, Journal, Port. Approved and committed pages: none.
- Latest 1440×900 and 390×844 review images and report are in `/tmp/v491-v49-visual-review`.
- The exact visual gate is open. The review identifies residual card, row and responsive layout differences, especially Flow and Watch on mobile.
- Forty-eight features are recorded in `parked.md` and `parked.csv`. Restore flags are local to the browser.
- CL2 now allows the approved Thai/English copy and checks exact labels on the existing journeys. Suites are pending.
- Open questions: none. No new owner decisions are needed to continue closing visual gaps.
- Next: finish the visible layout gaps from the review, recapture, and obtain one approval. Run only page suites, fix failures without dropping checks, and commit each page after green.
- After owner approval, store both viewport screenshots for each page as fixture-based baselines. Add a visual regression suite with a small explicit tolerance. Baseline updates require owner approval.
- At the final gate, provide one pinned `caffeinate` command for the full 150-suite regression. Wait for 150/150 and exit 0 before pushing the feature branch. No push to main or merge.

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

- [ ] Not done — One row per idea = chip + title + “ติดตามแนวคิด” + date · bias. Remove thumbnail, “No scenario yet”, “Draft”, and “check …” lines.
- [ ] Not done — Filter chips on one row, no extra search button, and no counts on tabs (“Momentum Stock”, “Core”, “AI generated”).
- [ ] Not done — Detail chip + title + bias badge + Edit.
- [ ] Not done — Lavender “TradingView snapshot ↗” box and green Scenarios box (“Check · date”, Snooze 3d, Done) side by side.
- [ ] Not done — Technical / Sentiment box.
- [ ] Not done — “What happened?” input + Right / Partly / Wrong buttons.
- [ ] Not done — Move “Built on…” into the expander. No tall empty chart box.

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
