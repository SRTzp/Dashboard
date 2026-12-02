# LG1 — old / folded / unused features (report only)

Generated from `index.html` on branch `claude/iph1` (after VS1 · TD6a · TD6b · IPH1) by static analysis; **no code or test was changed**. Browser coverage of the full regression was NOT run (too long for the overnight chain) — every "unused" below is a static candidate; classes built by string concatenation can look unused (hence risk `med`).

Totals: 76 rows · ≈ 772 lines of JS / markup (no-caller functions + legacy blocks, rough) · ≈ 547 CSS rules (~47 KB) with classes found nowhere else · 3 323 functions, 3 269 CSS classes scanned · 68 `<details>` blocks (list below).

| # | where | what / what it shows | added in | used by | risk | suggestion | ≈lines |
|---|---|---|---|---|---|---|---|
| 1 | `ln4Html` legacy branch (`localStorage dash.td6bLegacy`) → `ln4ActHtml`, `re2GroupHtml`, `re2EnterCap`, old side column | pre-TD6 Today (Enter · Check · Manage columns + right side) | TD6b | 14 suites (md1 lr2 nt1b nt2c ef1b hf5 mt1 phase370 phase372 ts1b lrf re1c2 re1d cp1) | med | remove together with rewriting those 14 suites for the cards | 232 |
| 2 | CSS `.lr2-act` / `.re2-cols` / `.lr2-side` / `.lr2-main` phone + desktop blocks | styles of the legacy Daily page (some shared with the rich rows inside the port cards: `.re2-row`, `.lr2-act .re2-row`) | LR2 / LR-F / NT2c | same 14 suites | high | keep the row styles; remove only column / side-column rules after the legacy branch goes | 120 |
| 3 | CSS classes `.cc*` (51 classes, e.g. `.ccAcct`) | 87 rules (~6 KB) whose classes appear nowhere in markup, JS strings or tests | various | none found | med | verify with the browser coverage tool, then remove (classes built by string concatenation can look unused) | 87 |
| 4 | CSS classes `.bd*` (36 classes, e.g. `.bd-ai`) | 65 rules (~4 KB) whose classes appear nowhere in markup, JS strings or tests | various | none found | med | verify with the browser coverage tool, then remove (classes built by string concatenation can look unused) | 65 |
| 5 | CSS classes `.ui*` (52 classes, e.g. `.ui-ac-k`) | 62 rules (~5 KB) whose classes appear nowhere in markup, JS strings or tests | various | none found | med | verify with the browser coverage tool, then remove (classes built by string concatenation can look unused) | 62 |
| 6 | `td3-other` (Today `Other ▸`) + `dash.td3Other` / `dash.td3OtherDev` dev hooks | old Today work folded behind Other ▸, only reachable with the dev flag | TD3a / TD4b | phase106 · phase108 · lib_phase39 launchers | low | remove the hooks and the details block; phase106/108 expectations go with it | 60 |
| 7 | `ideaDetailHtmlLegacy` · index.html:20567 | function with no caller in index.html (no onclick / string reference) | Claude/nt1 (#93) | none | low | remove | 36 |
| 8 | CSS classes `.pf*` (18 classes, e.g. `.pf-blk`) | 36 rules (~3 KB) whose classes appear nowhere in markup, JS strings or tests | various | none found | low | verify with the browser coverage tool, then remove (classes built by string concatenation can look unused) | 36 |
| 9 | `matchParseList` · index.html:21663 | function with no caller in index.html (no onclick / string reference) | Add files via upload | tests: 1 mention(s) | med | remove + drop the test reference | 34 |
| 10 | Legacy Sat screens: `satClsLegacy`, `satAc*` (arrow / step / level / pullback editors), `satE2*` | Sat v1/v2 helpers; `satV2Sec` card still in Settings | Sat v2 / v3 | tests mention some `satAc*` | med | confirm Sat v3 is the only flow, then remove | 30 |
| 11 | CSS classes `.ln1*` (20 classes, e.g. `.ln1-an`) | 28 rules (~2 KB) whose classes appear nowhere in markup, JS strings or tests | various | none found | low | verify with the browser coverage tool, then remove (classes built by string concatenation can look unused) | 28 |
| 12 | CSS classes `.lf*` (30 classes, e.g. `.lf-acc`) | 25 rules (~1 KB) whose classes appear nowhere in markup, JS strings or tests | various | none found | low | verify with the browser coverage tool, then remove (classes built by string concatenation can look unused) | 25 |
| 13 | LR5a thesis block (`lr5-th` details, 5 mentions of LR5a) — not verified as the 4-tab view | thesis block folded in a details in the Journal review | LR5a | lr5a suite | med | merge into the Homework view or remove | 25 |
| 14 | `lr2GlanceHtml` · index.html:13379 | function with no caller in index.html (no onclick / string reference) | LR2 A: Market at a glance — 4 equal cards (mood  | none | low | remove | 24 |
| 15 | CSS classes `.sum*` (14 classes, e.g. `.sumBar2`) | 24 rules (~2 KB) whose classes appear nowhere in markup, JS strings or tests | various | none found | low | verify with the browser coverage tool, then remove (classes built by string concatenation can look unused) | 24 |
| 16 | `ideaRenderLegacy` · index.html:20603 | function with no caller in index.html (no onclick / string reference) | Claude/nt1 (#93) | none | low | remove | 22 |
| 17 | CSS classes `.rs*` (10 classes, e.g. `.rsBody`) | 21 rules (~2 KB) whose classes appear nowhere in markup, JS strings or tests | various | none found | low | verify with the browser coverage tool, then remove (classes built by string concatenation can look unused) | 21 |
| 18 | CSS classes `.wl*` (20 classes, e.g. `.wlAddCm`) | 20 rules (~2 KB) whose classes appear nowhere in markup, JS strings or tests | various | none found | med | verify with the browser coverage tool, then remove (classes built by string concatenation can look unused) | 20 |
| 19 | Weekly picks remains after TD6a: `satWeekPick` mirror, `wk_assets` migration code | assets pick is now part of `weekPlan.sat.assets`; the old list is kept in sync | TD6a | phase366 · ts1 · td6a | med | drop the mirror once nothing reads `satWeekPick` | 20 |
| 20 | `td4BackList` · index.html:12208 | function with no caller in index.html (no onclick / string reference) | Add files via upload | tests: 1 mention(s) | med | remove + drop the test reference | 17 |
| 21 | `ln4PortPills` · index.html:13456 | function with no caller in index.html (no onclick / string reference) | LN4: Lean Today (status card, Act, Find, To do), | tests: 1 mention(s) | med | remove + drop the test reference | 17 |
| 22 | CSS classes `.ps1*` (13 classes, e.g. `.ps1Amb`) | 17 rules (~1 KB) whose classes appear nowhere in markup, JS strings or tests | various | none found | low | verify with the browser coverage tool, then remove (classes built by string concatenation can look unused) | 17 |
| 23 | CSS classes `.td*` (10 classes, e.g. `.tdCol`) | 17 rules (~1 KB) whose classes appear nowhere in markup, JS strings or tests | various | none found | low | verify with the browser coverage tool, then remove (classes built by string concatenation can look unused) | 17 |
| 24 | `satAcSetPb` · index.html:25541 | function with no caller in index.html (no onclick / string reference) | Add files via upload | tests: 1 mention(s) | med | remove + drop the test reference | 15 |
| 25 | `bdActRows` · index.html:30736 | function with no caller in index.html (no onclick / string reference) | PB1 §1–4: Plan board (Planned/Ordered/Holding),  | tests: 1 mention(s) | med | remove + drop the test reference | 15 |
| 26 | Settings `<details hidden data-rk1-hidden>` (tact · news · crs sections) | rows that are rendered but hidden — nothing shows them | RK1 | crawl never reaches them | low | remove or wire to a toggle | 15 |
| 27 | `ln4GoalLine` · index.html:13574 | function with no caller in index.html (no onclick / string reference) | LN4: Lean Today (status card, Act, Find, To do), | none | low | remove | 14 |
| 28 | `tv1ImportOpen` · index.html:19612 | function with no caller in index.html (no onclick / string reference) | TV1: Dashboard ⇄ TradingView — export Dash_Momen | tests: 1 mention(s) | med | remove + drop the test reference | 13 |
| 29 | `satAcSetLevel` · index.html:25513 | function with no caller in index.html (no onclick / string reference) | Add files via upload | tests: 1 mention(s) | med | remove + drop the test reference | 13 |
| 30 | `ln4More` (Today › Details ▸) after TD6b | folded block under the cards; most of it also exists elsewhere | TD6b | td6b suite | low | merge into Settings / Port or remove | 12 |
| 31 | `waParkedList` · index.html:25157 | function with no caller in index.html (no onclick / string reference) | Add files via upload | tests: 2 mention(s) | med | remove + drop the test reference | 11 |
| 32 | `satPinToggle` · index.html:24569 | function with no caller in index.html (no onclick / string reference) | Add files via upload | tests: 7 mention(s) | med | remove + drop the test reference | 10 |
| 33 | `pvDrawerHtml` · index.html:30519 | function with no caller in index.html (no onclick / string reference) | PV1 Part A: honest position numbers — posView he | none | low | remove | 10 |
| 34 | CSS classes `.ln2*` (10 classes, e.g. `.ln2-ab`) | 10 rules (~1 KB) whose classes appear nowhere in markup, JS strings or tests | various | none found | low | verify with the browser coverage tool, then remove (classes built by string concatenation can look unused) | 10 |
| 35 | `satAcStep` · index.html:25503 | function with no caller in index.html (no onclick / string reference) | Add files via upload | tests: 5 mention(s) | med | remove + drop the test reference | 9 |
| 36 | `hw1PopHtml` · index.html:35719 | function with no caller in index.html (no onclick / string reference) | HW1: Homework page on Watch (Fact Sheet + your t | none | low | remove | 9 |
| 37 | `td4RiskOpen` · index.html:14599 | function with no caller in index.html (no onclick / string reference) | Add files via upload | tests: 1 mention(s) | med | remove + drop the test reference | 8 |
| 38 | CSS classes `.wi*` (12 classes, e.g. `.wi-HIGH`) | 8 rules (~0 KB) whose classes appear nowhere in markup, JS strings or tests | various | none found | low | verify with the browser coverage tool, then remove (classes built by string concatenation can look unused) | 8 |
| 39 | `cp1WatchCells` · index.html:14247 | function with no caller in index.html (no onclick / string reference) | Claude/cp1 (#114) | none | low | remove | 7 |
| 40 | CSS classes `.s7*` (37 classes, e.g. `.s7Arrow`) | 7 rules (~1 KB) whose classes appear nowhere in markup, JS strings or tests | various | none found | low | verify with the browser coverage tool, then remove (classes built by string concatenation can look unused) | 7 |
| 41 | `ln4CounterAsk` · index.html:14537 | function with no caller in index.html (no onclick / string reference) | LN4: Lean Today (status card, Act, Find, To do), | tests: 4 mention(s) | med | remove + drop the test reference | 6 |
| 42 | `tdHwDone` · index.html:14872 | function with no caller in index.html (no onclick / string reference) | Add files via upload | tests: 3 mention(s) | med | remove + drop the test reference | 6 |
| 43 | `sdChip` · index.html:27303 | function with no caller in index.html (no onclick / string reference) | Add files via upload | tests: 11 mention(s) | med | remove + drop the test reference | 6 |
| 44 | `bdThesisHtml` · index.html:30459 | function with no caller in index.html (no onclick / string reference) | PB1 §1–4: Plan board (Planned/Ordered/Holding),  | none | low | remove | 6 |
| 45 | `portHeatLimit` · index.html:15847 | function with no caller in index.html (no onclick / string reference) | Add files via upload | tests: 5 mention(s) | med | remove + drop the test reference | 5 |
| 46 | `satE2Edit` · index.html:25390 | function with no caller in index.html (no onclick / string reference) | PS1b §7f: Sat Main optional 2nd entry (+ tests p | tests: 1 mention(s) | med | remove + drop the test reference | 5 |
| 47 | `pvLegChip` · index.html:29902 | function with no caller in index.html (no onclick / string reference) | PV1b A: compact Plan cards (who · money · orders | none | low | remove | 5 |
| 48 | `ideaCycleFilter` · index.html:20232 | function with no caller in index.html (no onclick / string reference) | Add files via upload | none | low | remove | 4 |
| 49 | `satwSetSupport` · index.html:25058 | function with no caller in index.html (no onclick / string reference) | Add files via upload | tests: 4 mention(s) | med | remove + drop the test reference | 4 |
| 50 | `satAcNewCond` · index.html:25409 | function with no caller in index.html (no onclick / string reference) | Add files via upload | tests: 1 mention(s) | med | remove + drop the test reference | 4 |
| 51 | `satAcSetDir` · index.html:25526 | function with no caller in index.html (no onclick / string reference) | Add files via upload | tests: 1 mention(s) | med | remove + drop the test reference | 4 |
| 52 | `satAcEditOpen` · index.html:25556 | function with no caller in index.html (no onclick / string reference) | Add files via upload | tests: 1 mention(s) | med | remove + drop the test reference | 4 |
| 53 | `lrfSizeNote` · index.html:29953 | function with no caller in index.html (no onclick / string reference) | LR-F A·B·C: Plan board, confirm sheet and Today  | none | low | remove | 4 |
| 54 | `pb2CounterAsk` · index.html:32089 | function with no caller in index.html (no onclick / string reference) | PB1b rev 3.1: Sat plan popup, Trend rule (MSS),  | tests: 1 mention(s) | med | remove + drop the test reference | 4 |
| 55 | `wl5Note` · index.html:32971 | function with no caller in index.html (no onclick / string reference) | LR5a A: Watch desktop table (Stock · Status · Se | none | low | remove | 4 |
| 56 | `exitedQty` · index.html:7955 | function with no caller in index.html (no onclick / string reference) | RE-B: answers applied to engine + spec; read-onl | none | low | remove | 3 |
| 57 | `ideaStatusOf` · index.html:7982 | function with no caller in index.html (no onclick / string reference) | RE-B: answers applied to engine + spec; read-onl | none | low | remove | 1 |
| 58 | `wlCopyListText` · index.html:12623 | function with no caller in index.html (no onclick / string reference) | Add files via upload | tests: 2 mention(s) | med | remove + drop the test reference | 1 |
| 59 | `md1DotTip` · index.html:14207 | function with no caller in index.html (no onclick / string reference) | Claude/md1 (#117) | none | low | remove | 1 |
| 60 | `sectorHot` · index.html:19319 | function with no caller in index.html (no onclick / string reference) | RG2a: Regime v2 (two EMA pairs, raw closes), Tod | tests: 1 mention(s) | med | remove + drop the test reference | 1 |
| 61 | `ideaCycleView` · index.html:20230 | function with no caller in index.html (no onclick / string reference) | Add files via upload | tests: 1 mention(s) | med | remove + drop the test reference | 1 |
| 62 | `satE2Toggle` · index.html:25389 | function with no caller in index.html (no onclick / string reference) | PS1b §7f: Sat Main optional 2nd entry (+ tests p | tests: 1 mention(s) | med | remove + drop the test reference | 1 |
| 63 | `satAcArrowHtml` · index.html:25447 | function with no caller in index.html (no onclick / string reference) | Add files via upload | tests: 1 mention(s) | med | remove + drop the test reference | 1 |
| 64 | `satClsLegacy` · index.html:25899 | function with no caller in index.html (no onclick / string reference) | PL2 item 6: Sat Classify -> EMA50 Verify + Struc | tests: 1 mention(s) | med | remove + drop the test reference | 1 |
| 65 | `ln3ToggleDraft` · index.html:26114 | function with no caller in index.html (no onclick / string reference) | Add files via upload | tests: 3 mention(s) | med | remove + drop the test reference | 1 |
| 66 | `rrgJobOk` · index.html:26969 | function with no caller in index.html (no onclick / string reference) | UX3: resizable splits, import null fix, RRG inst | tests: 12 mention(s) | med | remove + drop the test reference | 1 |
| 67 | `re4Keep` · index.html:31686 | function with no caller in index.html (no onclick / string reference) | RE-D §6: Cancel plan with a reason (all strategi | tests: 2 mention(s) | med | remove + drop the test reference | 1 |
| 68 | `wl1TrkToggle` · index.html:32784 | function with no caller in index.html (no onclick / string reference) | WL1: Watch × TradingView — split Watch (Momentum | none | low | remove | 1 |
| 69 | `wc2Sgn` · index.html:33213 | function with no caller in index.html (no onclick / string reference) | WC2: Watch › Compounder layout clean-up (8-colum | none | low | remove | 1 |
| 70 | `wc1Money` · index.html:33262 | function with no caller in index.html (no onclick / string reference) | Claude/wc1 (#118) | none | low | remove | 1 |
| 71 | `nt1bSnoozeMy` · index.html:34373 | function with no caller in index.html (no onclick / string reference) | Claude/nt1b (#95) | none | low | remove | 1 |
| 72 | settings field `l2Cap` | assigned in code, no reader found by a rough static scan | — | — | low | check, then remove the write | 1 |
| 73 | settings field `tierA` | assigned in code, no reader found by a rough static scan | — | — | low | check, then remove the write | 1 |
| 74 | settings field `tierB` | assigned in code, no reader found by a rough static scan | — | — | low | check, then remove the write | 1 |
| 75 | settings field `capTotalA` | assigned in code, no reader found by a rough static scan | — | — | low | check, then remove the write | 1 |
| 76 | settings field `capTotalB` | assigned in code, no reader found by a rough static scan | — | — | low | check, then remove the write | 1 |

## Folded sections (`<details>`)
68 `<details>` blocks (index.html lines 6680, 6747, 6776, 6779, 6789, 6792, 6811, 6823 …). The ones that look like clutter rather than progressive disclosure: Settings `setsec` cards marked `hidden`, `td3-other`, `ln4-more`, `td6b-more-det`, `lr5-th`.

## Not covered
- Firestore fields written-but-never-read (and the reverse) need a runtime trace; only a rough static scan of settings keys was done.
- Buttons the E2E1 crawl never reaches: not computed (would need a coverage run of the crawl).
