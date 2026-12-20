# V4.9.1 overnight regression triage · 20 Dec 2026

The isolated run on `ee637a9` completed 150 suites in 7,864 seconds. 97 passed and 53 failed. Exit 1. Source logs are in `~/Desktop/Dashboard-V491-Overnight.FBESvp/logs`. The run predates Port, Journal and the IPH1 fixes on `187213c`. Do not use its totals as the current branch score.

## Repair queue

Each suite appears once under its first investigation. The groups describe symptoms and next checks. A suite can have multiple causes. Keep all assertions and test the default page before restoring parked controls in the fixture.

| Area | Suites | First verification |
|---|---|---|
| Account isolation | RE1C RK2 | Check active account first. Open Port via mix, restore port.legacyDetails, expand More and explicitly select Both for two-block checks. Verify each amount and overflow. |
| Blocked orders | SD1 HF5 LR3 | Press ดูเหตุผล and verify the exact reason, available fix and disabled confirmation. Check order state after correction. Compare risk counters in their current view. |
| Orders and exits | EF1B RX1 SX1 EX2 MT1 | Trace sizing, targets, trigger status, aging, manual exit and a live fixture before interpreting missing labels. MT1 has a null sx1 target. |
| Cross-page journeys | E2E1 CL2 | Fix the broken Thai regex in test code. Locate visible New plan and inputs. Recheck actual saved data and every click after the first crash. |
| Stored Flow data | HF6 | Old tail conversion returned null. Repeat against the same legacy input and inspect the migrated value before and after reload. Prior retry passed once. |
| Shared controls | HOOKS AW1 LR1 PC2 PH1 | Check missing onchange:lr5Set against the current Journal period buttons. Verify header hit areas, cancellation, swipes and sticky tabs independently of renamed labels. |
| Plan rendering | PHASE373 TS1B VS1 | Resolve two matching pills by action. Check archived disclosure, Momentum rows and restored controls. |
| Watch lists and research | PHASE374 RS2A RS2A2 RS2A3 RS2B HW1 HW1B HW1C FS2 WL2 MD1 | Verify default narrow list, mobile gestures, detail navigation and clipping. Restore wide table and research tools for original column, menu, ordering and keyboard checks. |
| Watch ideas | PHASE49 NT1B NT1C NT1D | Check evidence tab, fold, detail and missing row selectors. NT1B received fixture changes after the overnight snapshot. Rerun the whole suite. |
| Flow | PHASE375 PV1 | Exercise live RRG tooltip and note action. Restore legacy legend and tiles where those checks target parked controls. |
| Journal | LR5B JD1 XS1 | Check active account, period, trade currency, blended R and plan marks. Verify More and month controls after restoring relevant features. |
| Today daily | TD6B TD6C TD6D EX2B TVA1 PHASEMP1 PHASEMP3 PHASEMP1B | Verify visible geometry, no-scroll fit, market alerts, setup tags, action equivalence and actual Momentum data before updating selectors. |
| Weekend | PHASEWK2 PHASEWK2B | Check visible weekend view, checklist task mapping, progress and persistence before restoring row tools. |
| Phone audit | PHASEIPH1 PHASEVS2A | Verify clipping and hit areas on both phone sizes. No new exceptions. |

## Focused evidence on 187213c

- Port diagnostic at 1440×900 with mocked accounts and restored details showed only ฿12,500 for Main and only ฿60,000 for Family in the tested Satellite budget fields. Both produced two separate visible 645 px blocks. RK2 uses switchTab('port') while the real tab uses switchTab('mix'). RE1C uses mix but assumes both accounts. This probe does not establish mobile overflow or every risk rule.
- IPH1 passed 25/25 after the Journal and tap-area fixes. The hooks check still reports the absent onchange:lr5Set signature.
- RK2 failed 1 of 49 checks on the Family block. The fixture's Place sheets and Today budget checks passed for each account.
- SD1 failed 4 of 69 checks, all expecting an immediate card warning. The wrong-side confirmation stayed disabled before correction. A separate Long probe used the visible Plan lane on phone and desktop. Pressing ดูเหตุผล exposed the correct reason and the fix was available at 390 and 1440.
- HF5 passed 70/73. Two card checks expect a warning prefix. The other expects +$770 on the Plan card. The Manage row displayed +$770 on both sizes. The fixture blocked another setup at 47% risk reduction and allowed it at 50%.
- LR5B recorded 22 failed checks before a phone crash at line 134. It calls max on an empty collection of legacy .lr5-l1/.lr5-l2 elements. The combined seven-trade result passed at both sizes. Verify individual trade currency, original stop, review editing and persistence separately. Inspect journal.tradeTable and journal.inlineReview before changing test selectors. Keep numeric and behavior assertions.
- VS2a passed 6/7. The Flow target disappeared from the failure list. Four Today target patterns remain across Daily and Weekend. IPH1 sets TD6B_LEGACY, so its pass does not cover current Today. Check Market, card actions, stop review and weekend navigation at 390 and 375 px.

## Next run

Verify fixes in focused suites. Retest across all 150 on one frozen commit after Plan and Today are approved. Preserve the overnight logs as the historical baseline. No push or merge from this report.


## Job 6 focused Plan repair

- SD1, HF5, LR3, RX1, PC2, EF1B and PhaseSX2 are green on the final UI: 7/7 suites, 902 checks. See handoff for counts.
- Repairs exercise the visible reason action before checking the warning, restore parked risk/size/context and Journal rows, use mapped labels and actual Plan New/Place actions. PC2 checks the blocked confirmation and that the order remains planned, not just that a card appears disabled.
- All seven suites use mock Firebase and the Chromium single-process workaround. Previous overnight score is unchanged; other repair-queue entries have not been cleared.

## Job 7 focused Today repair

- Default Daily/Weekend matched fixture: 1440×900, 390×844, 375×667. Daily desktop document height 900 px, Market bottom 798, To do bottom 838; no horizontal overflow on phones. All six captures had no page errors.
- Market and To do are no longer parked. Original compact Daily presentation and Weekend port panels restore through local flags; no engine or storage fork. Older tests exercise restored controls. Selector updates retain exact ticket values, state colours, account-specific block reasons and action destinations. EX2 fixture synchronizes its mock Firestore card update as well as the live list.
- TD6B 79/79; TD6C 97/97 (12 new default-layout checks); TD6D 78/78; EX2 111/111; EX2B 84/84; TVA1 69/69; MP1 93/93; MP3 80/80; MP1B 56/56; WK2 54/54; WK2B 44/44.
- Default tap-target probe: four patterns (Market, row CTA, Stop review, Weekend action) at each phone size, 30 controls, all ≥44px with no neighbour clash or uncovered edge after scroll into view. Final CSS hit-area change produced zero different pixels in four captures and six antialias pixels around the market indicator in each phone Daily capture. VS2a final rerun 9/9, including both new default-view checks. All 12 targeted suites passed (854 checks).
- Report: V4.9.1-Today-Visual-Parity.pdf in Library. Remaining real workflow differences are separately recorded in today-workflow-mismatches.md; no workflow change attempted. Focused logs /tmp/v491-job7/{logs,rerun,third,final-suites}. Historical overnight totals stay unchanged. No full regression, push or merge.

## Job 8 · focused reruns, 20 Dec 2026

- HOOKS passed after restoring the native Journal selector under journal.nativePeriod (#70, 6d30ecd). Smoke-tested all four periods in the default and restored phone layouts.
- Journal at 6d30ecd with e7fdaa2 test changes passed LR5B 128/128, JD1 42/42 and XS1 24/24.
- Port at 0d3c638 with bd5765d test changes passed RK2 52/52 and RE1C 216/216. Covered Main and Family isolation, combined risk and unlock.
- HF6 initially reproduced 19/20. Seeding and inspecting the legacy fixture within one browser task prevents refresh between writes and reads. Verify all three complete daily/weekly arrays and retain the separate save checks. Passed 20/20. Production migration unchanged.

These are isolated focused results using mock Firebase, not a full regression on one revision.

### Job 8 continued

- HF6 expanded to 29/29 with fresh browser loads. [Separate Flow evidence](flow-refresh-evidence.md) covers the no-key cache loss, the fix in a17446e, and successful market data replacement.
- AW1 122, LR1 155, PH1 30, WL2 88 and PHASE375 131 passed with 59dab91 test changes. PV1 153 passed with 74284f5.
- Watch research and Homework passed all 1,315 checks across HW1, HW1B, HW1C, FS2, MD1, RS2A, RS2A2, RS2A3 and RS2B with 6649f72. MD1 checks the approved shared gutters at 1440 and the previous narrow geometry at 1280.
- PHASE374 260, TS1B 62 and VS1 100 passed with 3d7ada8. The Watch migration export requires the restored stock table. On phone, the list gutter accepts segment swipes while stock buttons handle taps. No default interaction redesign in this repair.
- Watch Ideas PHASE49 96, NT1B 264, NT1C 45 and NT1D 8 passed. 95800c9 restores 44px phone chip heights only under watch.ideaSearch. Default chips remain 31px.
- SX1 120/120 and PHASE373 448/448 passed. One 1280 reload returned defaults on the first pass. Three reload diagnostics and the complete retry passed. No reproducible reset found.
- MT1 84/84 and CL2 56/56 passed. Kept the existing Port weekly risk footnote allowed by LR5c although it is extra copy relative to the mockup. The shared helper retains effect checks and avoids navigation waits for known in-app controls.
- E2E1 verified in parts on one isolated snapshot (23c723f plus the four final test files). Trade journeys 197/197, THAI/BAR/RRG 25/25, desktop and phone crawls 10/10 each with empty dead-button lists (151 and 171 actions). Reset Risk and Watch archive state between examples. The split runs repeat the global check. Do not treat their sum as a single run. Logs in /tmp/j8-end.kvWADU.
- All 53 historical failures have passing focused evidence across revisions. Final all-suite regression remains pending approval on a frozen revision. No push or merge.

### Preflight · 20 Dec 2026

- E2E1 combined on a clean archive of 00bac0f, unfiltered, 1440 and 390, mock Firebase. 241/241, exit 0 in 581s under the 900s limit. Desktop 149 and phone 185 crawl actions, none dead. Default Chromium failed to launch in this environment. A temporary launcher supplied single-process Chromium and no extra suite arguments. Log /tmp/v491-final.hnwJw5/verified.log.
- Regression runner clears focused filters, rejects missing or mismatched worker results and worker errors, and checks the summary count. Standalone python3 tests/test_regression_runner.py passed 7/7 using miniature suites. Original 150-suite list and application unchanged. Full run still awaits approval.
