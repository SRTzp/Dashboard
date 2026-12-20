# V4.9.1 handoff

## Order Focus V2 · 20 Dec 2026 · codex/order-focus-v2

Based on 2783432, isolated from v491. Owner approved Trading-Order-Focus-V2.html and requested one full run after integration. This supersedes the earlier approval wait for this branch only. No push or merge.

- Today shows broker, protection, pending Fill and action rows without the launch/resume nudge. Focus is manually pinned in local storage by user and account. S/P operates on a pinned setup after zone confirmation. Dense portfolios can scroll.
- Stage 1 records manual sx1_in_zone on the setup document. Missing values on older plans mean waiting. A TradingView alert never confirms the zone. Stage 2 adds sx1_method, sx1_order_type and sx1_ck on the same record. Drafts are in memory. Existing risk, homework, account and fill checks apply. Ready is optional. Placed is a broker acknowledgement, not an API submission. Only a manual fill creates an open holding.
- Offline Focus journeys run within SX1 plus the existing compatibility checks. Restore flags documented in parked.md. Chromium focused checks include phone and desktop Signal, Pivot, Ready, Fill, Port, Skip, Undo and account isolation. WebKit could not start in the managed environment during preflight. Record final results separately against the frozen revision.

## Job 8 · 20 Dec 2026 · focused repairs complete

All 53 historical failures have passing focused evidence across revisions. E2E1 subsequently passed together (241/241 at 00bac0f, mock Firebase, single-process Chromium). Regression runner safeguards passed 7/7 isolated tests. See [Flow refresh evidence](flow-refresh-evidence.md) and [triage](regression-triage.md). The remaining release gate is owner approval for the frozen 150-suite run. Keep the existing Port risk footnote visible pending visual review. No push or merge.

This chat coordinates focused regression repairs on v491. Use the [triage record](regression-triage.md) and current Git status before resuming. Keep concurrent workers on separate tests and isolated mock data. Stagger Chromium runs on the Mac. Review locally and retain each original behavioral check. Stop for owner decisions on changed behavior, workflow or design. Reserve full regression for an approved frozen revision. No push or merge.

The owner approved [Trading-Do-Now-Focus.html](https://chatgpt.com/library?file_id=libfile_2c45f8bfa0008191bd6a5c1ca50b21e1&account_id=personal) as the next workflow reference for phone and Mac. Keep this work separate from V4.9.1. Manual focus moves the selected item to the top of Do now. No automatic priority or duplicate ticker strip. Stage 2 offers Signal or Pivot after manual zone entry. Ready remains optional. Placed waits for manual fill before a Port position exists. Keep existing risk calculations. Defer automated zone detection and broker fills.

- Branch `v491` in `/tmp/dashboard-v491`. The local page sequence builds on the all-page WIP `da16b83`.
- [Overnight triage](regression-triage.md) covers all 53 failed suites at `ee637a9` and selected reruns at `187213c`. Verify Plan safety actions and Journal trade details. Current Today tap-target patterns verified in Job 7 (see TODAY below).
- Job 7 Today Daily + Weekend final parity complete; see TODAY below. Remaining overnight triage and owner visual approval are pending; no full regression until approved.
- Watch compares the mockup and Dashboard using the same mock-Firebase fixture. Side-by-side and pixel-diff PNGs are in `/tmp/v491-watch-tests-review`. The requested `~/Documents/Dashboard/v491-review` destination is outside the writable workspace.
- Watch phone detail at 390×844 improved from 68.42% to 50.06% unmatched pixels. It uses the My ideas label, round close control, compact Edit row, and the mockup result-button styling. Results stay disabled before the effective check date and tapping shows the date. The Edit sheet contains the actions menu. Pixel parity remains open.
- Follow-up Watch suites: 11/12 passed, with Phase 363 skipped after WebKit aborted at launch. Test journeys and assertions were retained. HF10 compares the selected desktop headers pixel-for-pixel against the V4.9.1 Watch page before the phone changes.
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

- [x] Implemented — All pages use Today’s max-width and side padding. See the Flow gutter decision below.
- [ ] Open — Verify the Momentum strip’s week progress bar in the page-level checks.

### Shared UI parity · Job 1

Baseline `add7247`. Port, Watch and Flow were captured in Chromium with the same mock-Firebase fixture at 1440×900 and 390×844. The mockup capture for each case was byte-identical across runs. The review PDF pairs the mockup, before and after views with exact RGB pixel maps. Shared changes cover the navigation, header controls, page gutters, base typography, and page-header buttons. No engine or data changes.

| View | 1440×900 before → after | 390×844 before → after |
| --- | ---: | ---: |
| Watch | 21.35% → 17.77% | 35.44% → 21.80% |
| Flow | 26.86% → 22.67% | 49.78% → 48.40% |
| Port | 17.37% → 9.34% | 39.89% → 28.76% |

Owner decision pending. Flow's mockup has a wider desktop container and narrower phone gutters than Today. This job keeps Today's shared container per the all-pages handoff. It also keeps the working More menu behind the mockup-shaped icon. Page-specific chart, list and card layout differences remain visible in the report.

- Passed LR4, LR5a, LR5c, Phase IN1, HF10 and SW2 (437 checks). Inline script syntax passed. No test assertions changed.
- Shared smoke checked six tabs, both account switches, More menu, shared gutters and no horizontal overflow at 1440, 390, 360 and 320 pixels. Today fits 900 px with Market and To do in the same fixture.
- LR1, CL2, TD6c and IPH1 remain blocked on failures reproduced at `add7247`. LR1 expects the old header New plan button. CL2 hits stale or hidden controls and a malformed regex. TD6c references an absent legacy title element. IPH1 fails on the missing Journal phone period label.
- Logs and the local copy of the review PDF are in `/tmp/v491-shared-job`. Full regression remains pending.


## TODAY DAILY

- [x] Mockup chevron, subtitle separators, live action details, Core context/stop loss, Momentum homework count, Lev empty state and week progress meter. Focus is conditional on real eligible data.
- [x] Market and To do reinstated; default matched fixture at 1440×900 has document height 900, Market bottom 798 and To do bottom 838. No content hidden to fit. 390×844 and 375×667 have no horizontal overflow.
- [x] Restorable compact view for prior folded-card and desktop detail checks; see parked.md. All action, account and sizing sources unchanged.
- Review PDF: [V4.9.1-Today-Visual-Parity.pdf](https://chatgpt.com/library?file_id=libfile_57cd0f273068819181e2d1236e359e15&account_id=personal) (Library); captures /tmp/v491-job7/verified. Red circles distinguish actual data/action differences and remaining layout differences. See today-workflow-mismatches.md for workflow issues, not changed.

- Focused regression: 12/12 suites, 854/854 checks, VS2a 9/9. See regression-triage.md (Job 7). No full regression, push or merge.

## WEEKEND

- [x] Mockup hero, real ICT week picker, Strategy pill, progress count, green completion, checklist section order and existing Stop review destination. Historical week mapping and persistence retained. The 375px hero date wraps slightly more than the mockup.
- [x] Restorable original strategy panels for prior task and risk checks. Default layout verified on desktop and both phone sizes.

## PLAN

- [x] Compact card header, mockup status/footer labels, Main / Risk row, holding Manage disclosure, three desktop lanes and four sticky phone status tabs. Momentum strip uses full width and retains progress bar.
- New plan visible button opens the existing type selection rather than merely navigating to Plan. Blocked reason opens on demand with amber text and full engine tooltip; fix actions remain accessible.
- Stage 1 uses real alert/zone data and retains edit/cancel. Extra setup context is reversible via `plan.setupContext`. No risk engine, persistence, calculation or account-selection changes.
- Matched mock-Firebase fixture: 1440×900 exact RGB mismatch 11.47% → 8.53%; 390×844 38.49% → 23.81%. Remaining differences include original holding sort/real action text, expander and minor vertical spacing. PDF: V4.9.1-Plan-Visual-Parity.pdf (Library). Captures: /tmp/v491-plan-final.
- Workflow mismatch: Stage 1 currently also requires trend + structure action; Stage 2 does not enforce a distinct reversal/pivot confirmation. Stock and Lev have different existing final action paths. See plan-mapping.md. No order behavior changed. Owner decision needed before workflow changes.
- Focused suite results: SD1 69/69; HF5 73/73; LR3 246/246; RX1 110/110; PC2 206/206; PhaseSX2 66/66; EF1B 132/132. All 7 focused suites passed (902 checks). Logs: /tmp/v491-plan-job6-final. No full regression, push or merge.
- Other overnight Plan/cross-page failures (PHASE373, TS1B, VS1, SX1, MT1, E2E1, CL2, etc.) remain pending verification; not treated as passed.

## FLOW

- [x] Implemented — RRG labels use the mockup font, larger bold type, and quadrant colours.
- [x] Implemented — Tails with dots and arrowheads as mockup.
- [x] Implemented — Axis labels (“RS-Momentum ↑”, “RS-Ratio · แข็งกว่า SPY →”) and footer “แตะชื่อกลุ่มเพื่อดูทิศทาง … ทุกกลุ่ม ›”. Remove the extra “as of…” caption.
- [x] Implemented — “ขยาย” text on the expand button.
- [x] Implemented — Weekly Impact dates short (“30 · 21:30 ICT”).
- [x] Implemented — Industry focus rows use name / sub-line (e.g. “XLI · Leading”) / action link as mockup.
- [x] Implemented — Header subtitle format as mockup.
- [x] Implemented — Strip cells with suffixes (“60% ของปกติ”).

- Flow suites: **6/6 passed**. Existing checks were retained. UX3 passed its full journey and its Clean up section passed again with the splitter restored.
- Flow compares the mockup and Dashboard with mock Firebase. Side-by-side and pixel-diff PNGs are in `/tmp/v491-flow-final`. The requested review folder is outside the writable workspace.
- Pixel parity remains open. The desktop capture changed from 29.00% to 28.18% unmatched pixels. The phone capture changed from 73.44% to 51.17%. The captures include differences in the live week subtitle, industry rows, and chart and card spacing.
- The Flow container uses Today’s max-width and horizontal padding. The page keeps the selected real week range, current risk inputs, current RRG rows, and Weekly Impact events.
- Fixture smoke passed at 1440×900 and 390×844 for agenda dates, RRG label color and keyboard access, industry action, calendar sheet, and Flow tools.

| Suite | Classification | Checks |
| --- | --- | --- |
| HF3 | Existing checks | Error, progress, fallback and job storage checks passed. |
| HF6 | Existing checks | Flat and legacy RRG tails and Firestore-save checks passed. |
| LR4 | Restore flags, selector and copy updates, app fixes | Restored the shared caption, glance cards, asset tiles, rotation details and calendar controls. Used the new chart subtitle, timeframe control, all-groups action and Thai labels. Restored the default-open sector detail and kept the legacy glance visible without overlapping the tape. |
| Phase 367 | Existing checks | Skills cadence and Today keyboard checks passed, including navigation into Flow. |
| RM1 | Expected copy | The same 80% case now checks the exact current Today mood label, Mixed. |
| UX3 | Restore flags, selector update, app fix | Restored Watch, Homework and Screen splitters and RRG source captions. Fixed the shared Watch toolbar overflow at 1099px, the 1280px list width, and phone summary clipping. |

Suite logs: `/tmp/v491-watch-suites.G41SKR` (initial), `/tmp/v491-watch-suites.oAtLiy` (LR4), `/tmp/v491-watch-suites.x5vSga` (RM1), `/tmp/v491-watch-suites.6evdLJ` (UX3), `/tmp/v491-watch-suites.ZFIZMZ` (UX3 Clean up with the restored splitter). The Chromium runs used the local single-process launcher. Full regression and push remain pending.

### Flow follow-ups

- [x] Desktop — Thai week range in the subtitle, mockup strip value sizes and colours, and the date after “SMA 20/50”.
- [x] Desktop — RRG caption “จุดเก่า → ลูกศรล่าสุด · 5 วัน” and the “ทุกกลุ่ม ›” pill.
- [x] Desktop — Industry links on the title row and blue text actions.
- [x] Phone — Three strip cells above the SMA/Equity/Credit line, Flow tools at the top right, and the subtitle below the title.
- [x] Phone — Plot fills the card with mockup label sizes, parked sector summary, and the full “vs SPY” subtitle.
- [x] All pages — Remove the M/F badges from the phone header.

The week picker and SMA labels use the selected week and the actual oldest signal-input date. The weekly chart still captions its five points as “5 สัปดาห์”. The phone sector summary is available through `flow.mobileRotation`. The shared account header keeps the account names visible on all tabs.

Fixture smoke passed at 1440×900, 390×844, 360×780, and 320×740. Verified both the phone title and tools placement and the account header across Today, Plan, Flow, Watch, Journal, and Port.

Flow follow-up regression passed **6/6 suites** (520 checks) using mock Firebase. LR4 uses the exact Thai week-picker and SMA date labels. Logs are in `/tmp/v491-flow-verified-suites.U5B8ly`. Full regression remains pending.

## WATCH

- [x] Implemented — One row per idea = chip + title + “ติดตามแนวคิด” + date · bias. Remove thumbnail, “No scenario yet”, “Draft”, and “check …” lines.
- [x] Implemented — Filter chips on one row, no extra search button, and no counts on tabs (“Momentum Stock”, “Core”, “AI generated”).
- [x] Implemented — Detail chip + title + bias badge + Edit.
- [x] Implemented — Lavender “TradingView snapshot ↗” box and green Scenarios box (“Check · date”, Snooze 3d, Done) side by side.
- [x] Implemented — Technical / Sentiment box.
- [x] Implemented — “What happened?” input + Right / Partly / Wrong buttons.
- [x] Implemented — Move “Built on…” into the expander. No tall empty chart box.

### Watch visual parity · Job 2

Baseline `609c4a1`. Captured all five Watch views and the My ideas phone detail in Chromium against the master mockup using matched mock-Firebase records. The PDF includes both Dashboard builds, the reference, and exact RGB difference maps. [V4.9.1-Watch-Visual-Parity.pdf](https://chatgpt.com/library?file_id=libfile_3c89f382d0288191b356626ed89fc4e7&account_id=personal)

| View | 1440×900 before → after | 390×844 before → after |
| --- | ---: | ---: |
| My ideas | 17.77% → 11.72% | 21.80% → 13.63% |
| My ideas detail sheet | Included in My ideas | 61.13% → 51.70% |
| AI generated | 39.49% → 39.48% | 31.99% → 31.68% |
| Momentum Stock | 29.04% → 25.09% | 53.90% → 48.22% |
| Core | 53.92% → 47.09% | 25.91% → 24.51% |
| Screen | 26.18% → 24.07% | 38.85% → 33.39% |

My ideas now uses reference row spacing and natural desktop list height. The phone list and sheet use reference typography, panels, and button shapes. Verified that Right, Partly and Wrong remain disabled before the effective check date and tapping reveals the date. Strategy tabs use the mockup underline. The Core footer hint, sideways Core toolbar and inline stock and Screen toolbar are restorable via the flags in the parked list.

**Job 2 review, superseded by Job 2B below.** AI generated had live evidence and research controls in the default layout. Momentum Stock and Core retain their live status, sizing context and Homework columns. Screen retains presets, industry mode and bulk actions. The mockup uses reduced controls and different card proportions. Confirm where those controls should move before replacing the live layouts. The phone idea sheet still differs in vertical placement and backdrop, and the Built on disclosure adds a row.

Watch verification covered the 24 suites in engine map 04. **23 passed.** Phase 363 passed 26/26 in Chromium and is blocked in WebKit by a browser-launch abort (exit 134, before app load). NT1, WC2 and WL2 passed their reruns after restoring the 44 px Ideas action and verifying the parked layouts with the original assertions. Inline JavaScript syntax passed. Logs are in `/tmp/v491-watch-suites.Clv6mx` and `/tmp/v491-watch-job`. Full regression remains pending.

### Watch visual parity completion · Job 2B

Baseline `445615b`. The default AI generated, Momentum Stock, Core, and Screen views now use the master mockup templates with live records and existing action handlers. My ideas uses the mockup list spacing and native phone dialog. The Built on detail row is parked. Screen uses RS, Near high and Avg $vol sorting with its existing calculations, presets and filters. The parked register lists the restore flags for the original workbenches and individual idea controls.

The matched mock-Firebase review includes all five tabs at 1440×900 and 390×844, plus the My ideas phone detail. [V4.9.1-Watch-Visual-Parity-Completion.pdf](https://chatgpt.com/library?file_id=libfile_b5be4622ca7c8191917f5d22c1c0e85b&account_id=personal)

| View | 1440×900 before → after | 390×844 before → after |
| --- | ---: | ---: |
| My ideas | 11.72% → 7.11% | 13.63% → 12.76% |
| My ideas detail sheet | Included in My ideas | 51.70% → 19.24% |
| AI generated | 39.02% → 4.42% | 35.59% → 2.94% |
| Momentum Stock | 26.37% → 2.38% | 48.74% → 2.31% |
| Core | 45.89% → 2.01% | 24.51% → 1.38% |
| Screen | 25.13% → 1.86% | 33.39% → 1.69% |

Exact RGB equality remains open. The remaining visible differences include live idea and stock state, row wrapping and small details of the phone sheet and its blurred background. Shared headers and account chrome were retained. Verified the future-date review gate and hint, phone Edit, stock search, and Screen sorting in the default views. Default interactions also passed at 320×740.

All 24 Watch suites were attempted. **23 passed.** Phase 363 passed 26/26 in Chromium. WebKit aborted during launch with exit 134 before loading the app. Every original assertion was preserved. Watch-suite logs are in `/tmp/v491-watch-suites.GiGovl`, with successful reruns in `/tmp/v491-watch-completion/reruns`.

## JOURNAL

- [x] Implemented — Only “Review ›” on the title row.
- [x] Implemented — Main/Both toggle and “ช่วงเวลา · เดือนนี้ ›” on tabs row (Week/Month/Quarter/All in the link’s menu).
- [x] Implemented — Chart subtitle “ผลสะสม · เรียงตามไม้ที่ปิด”, end-point dots, and mockup width.
- [x] Implemented — P&L card in USD (฿ in expander) and mockup Avg R / Win rate sizes.
- [x] Implemented — Execution rows with sub-line (“จากการทบทวน”).
- [x] Implemented — Trade row label “AAPL · Main”.

### Job 5 · Journal review
Based on `edfabde`. [Desktop and phone comparisons](https://chatgpt.com/library?file_id=libfile_84bee2f9f8c08191ba5eb54d3d230ec7&account_id=personal) use the same five mock trades with a sample initial stop for PTT.BK so the demo curve can render. Verified separately that missing R stays unavailable in the app. Desktop chart including caption 875 × 191 px, phone Closed trades 362 × 497 px in both builds. The Dashboard keeps the baht disclosure and extra bottom room for the back-to-top control.
- The lesson counter displays nonblank written lessons. Existing plan status, review records, account scope, realized P&L and R calculations remain intact. Main and Both use the existing switch. The phone Filter now exposes the same strategy choices as desktop. No new parking flags.
- Owner decision open. V4.9 Reviews lists trades without notes. Live Reviews still opens reviewed Watch ideas and uses their count. Individual trade reviews remain available from Closed trades. No change to either review workflow.
- Smoke checks passed at 1440, 390 and 320 including all four periods, Main/Both, baht, strategy filters, trade sheet, Setup and all three tabs. Logs in `/tmp/j5-491`. Overnight diagnostic on `ee637a9` excludes Port and Journal. A final combined regression remains pending.

- Journal engine-map 05 suites only. AU2 93/93 and NT2c 44/44 on the initial layout before final CSS refinements. NT1b restored parked rows, trail and navigation badges without changing assertions. 259/261 plus all 120 checks in the affected section rerun across 390, 360 and 1440 passed. IPH1 Journal 18/18. Overall IPH1 23/25 after fixing closed disclosure clipping. Two checks remain for cross-page triage (Watch COST Homework fact-chip overlap and Flow agenda tap target). No exceptions added.

## PORT

- [x] Implemented — Summary strip sub-labels (“สถานะเปิด”, “ต้นทุน / notional”) and mockup desktop column widths. Port follows Today’s container width and side padding.
- [x] Implemented — Holdings “มูลค่าสถานะ · ไม่รวมเงินสด” with one allocation bar and legend. Allocation uses available position quotes, with cost as the fallback. Holding rows and Exposure use the existing cost and notional calculations.
- [x] Implemented — Account badges after symbols and Cash in regular weight. Main/Family views retain their account currency.
- [x] Implemented — Momentum risk shows week usage, cap and remaining room for each selected account. The risk action opens for the selected account. Both is read-only. The card includes the shared-cap info box, progress bar and explanation.
- Port uses the same mock-Firebase fixture as the comparison screenshots. Side-by-side and pixel-diff PNGs are in `/tmp/v491-port-final`. Pixel parity remains open at **16.75%** unmatched pixels on 1440×900 and **37.93%** on 390×844. Remaining differences include mobile top-bar spacing, the summary and card heights, and typography.
- Inline JavaScript syntax and Port fixture smoke passed at both sizes. Smoke covered quoted allocation, unchanged cost exposure, scope switching, the selected-account risk sheet, and viewport width.

| Suite | Classification | Result |
| --- | --- | --- |
| LR5c | Restore flags, selector and copy updates, app fix | 65/65 checks passed. Restored the extra scope shortcut, at-cost total, detailed holdings, futures, read-only account note and More drawer. Restored account badges with their scope shortcut. Compared risk and futures with Today’s open heading details and checked the exact approved Thai labels. |
| Phase IN1 | Existing checks | 47/47 checks passed, including Port snapshot split and estimate semantics. |

Suite logs: `/tmp/v491-port-lr5c-final.log` and `/tmp/v491-port-phaseIN1-initial.log`. Visual review and full regression remain pending. Branch remains local.

### Job 3 · Flow final visual parity
Shared gutters retained. Checked 1440×900 and 390×844. Weekly Impact heading clears phone navigation by 21 px. XLY is readable and keyboard accessible. [Flow review](https://chatgpt.com/library?file_id=libfile_e389e0637f5c81919d911a3bcf5ba6d8&account_id=personal) rendered and checked. Live ICT dates, industry ranking, and mobile shortcuts differ from the demo.
Six focused suites passed across runs (520 checks). HF6 legacy tail failed once then passed 20/20 on retry. Recovered interrupted runs in /tmp/flow3-recovery.J2nZIw. UX3 ran in parts A–G with restored Screen and Watch controls, assertions unchanged. Fixed 1280 px summary clipping in the restored inline toolbar and reran the four narrow-layout checks (narrow.log). Full regression remains pending. Port verification is recorded below.

### Job 4 · Port final visual parity (verified, visual approval pending)
Base `ee637a9`. Port only: reused mockup strip label/value hierarchy, row alignment and typography, holding/card headings, allocation legend and risk note/progress-bar spacing. Shared gutters retained. All live data expressions and handlers unchanged; no new parked controls (existing Port restore flags retained). Mockup typography uses exact 640 / 1.25 / −0.9px values where shared tokens lack an equivalent.
- Inline JavaScript syntax: 8/8 scripts passed; `git diff --check` passed.
- Verified an isolated archive of `5a89892` after the initial browser launch failure. Single-process Chromium, mocked Firebase. Both 1440×900 and 390×844 passed interaction and overflow checks. LR5c 65/65 and Phase IN1 47/47 passed sequentially without test changes. Logs in `/tmp/port4-verify.8dZ0zx`.
- [Annotated comparison](https://chatgpt.com/library?file_id=libfile_c430b7741ed481918813d6b8a9121a01&account_id=personal). Desktop 5.21% and phone 34.02% exact RGB mismatch. Phone Holdings starts 7 px higher. Momentum risk title partly shows above navigation at initial load. Full card accessible on scroll with 90 px more bottom space than reference.
- Overnight diagnostic at `ee637a9` is separate. Review RE1c legacy risk-block checks during triage. Journal implementation is recorded above.

### IPH1 follow-up after Journal
- Resolved both outstanding checks from Job 5. The phone Flow ICT link now has a 44×44 hit area clear of the S50 filter. Nine hit points passed on each of 390×844 and 375×667. Visible layout unchanged.
- Watch COST Homework at 1280×800 had two fact chips below the scrollport. Both clicked successfully after scrolling. The audit now requires a real centre hit after revealing a clipped control and restores scroll position. Visible, still-obscured and non-scrollable overlap fixtures still failed as expected. No new exceptions or assertion changes.
- IPH1 25/25 and LR4 80/80 passed in isolated Chromium runs. Overnight diagnostics remain on ee637a9. Include Port, Journal and this fix in the next combined regression.
