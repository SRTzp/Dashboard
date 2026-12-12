# QA1 — whole-dashboard bug review (report only, nothing fixed)

Code reviewed: `claude/in1` tip (LG2 + IN1 on top of JD1/XS1), 2026-12-12. Method: the existing tools + one new throw-away crawl (not committed: "commit only the report").
Totals: **0 blocker · 3 bug (all test-suite hygiene; 2 already fixed) · 5 polish · 3 coverage gaps** = 11 findings (rows 7 and 9 are "no finding" notes).

## What was run
| item | how | result |
|---|---|---|
| 1 console/runtime | crawl of all 36 tabs / sub-tabs / sheets / forced-open overlays at 1440 and 390 (72 views) with the full Main+FAM fixture; listening for pageerror, console.error, unhandledrejection, "Not saved" bar | **0 errors, 0 unhandled rejections, 0 "Not saved"** |
| 2 dead / wrong buttons | `run_tests_e2e1` (crawl clicks every button once, 1440 + 390; fails on no-effect, wrong sheet, console error) | **241/241** |
| 3 numbers agree | regression suites that compare surfaces: lr5a/b/c, rk1, rk2, td6a–d, re1b/c/d, cg1, phaseIN1 (same Total → same risk numbers), phase57 (GL2) | all green in the batch-1 FULL run (129/130, the one failure was the ex2 flake) |
| 4 flows | e2e1 (Sat plan → Place → Filled → Manage → Close → Journal, 1440 + 390), jd1 (delete/Undo), tva1 (alert mock), ex2/ex2b (stock hit → Decide → placed, Check broker), ng1 (pop-up) | all green |
| 5 layout | `run_tests_phaseIPH1` (checks 1–8, 390 + 375; 1280/1440 covered by VS1/phase suites) | 25/0; remaining findings are all in `tests/iph1_proposed.json` (see rows 4–6) |
| 6 data safety | persistence/migration suites in the regression (au2, clean1, cl2, ef1b, hf*, td6 old-data checks, aw1, re1c "no snapshot") | green. Not independently re-tested: reload persistence in a real Firestore (the mock db lives in the page) — see row 12 |
| 7 slow spots | `performance.now()` around every view switch / sheet open; harness first load | slowest view switch **56 ms** (Watch · Screen 390), Today · Daily 32 ms; **no action > 300 ms**. Harness first load ≈ 4.0 s bare page / ≈ 8 s with the full fixture (dominated by mock Firebase + fixed waits, not a real-network figure) |

## Findings (worst first)
| # | area | what | how to reproduce | severity | suggested fix |
|---|---|---|---|---|---|
| 1 | tests | **7 suites are not in `run_regression.sh`** and 5 of them fail/crash today, so a green FULL run says nothing about them: `hw2`, `id1` (crash: `[data-re2-btn=hw]` is no longer inside `.re2-row` after TD6), `rm1` (crash: null element, also crashes on main), `phase51` (timeout waiting for an input), `pv1b` (11 FAIL, 15 on main — pv drawer chips/legs), `light` (1 FAIL: "Today 390: mood and next-news on separate lines"; same on main). `up1` passes (66/0). | `python3 tests/run_tests_<name>.py` | bug (test hygiene) | per suite: update to the TD6 layout, or retire into `tests/_retired` with a reason; add the survivors to the regression list. `hw2`/`id1` exist only on the unmerged branch chain, not on main |
| 2 | tests | ex2 [375] "close reached entry on a past day" failed once in the 2 h run (fixed sleep). | FULL run, load | bug (flaky test) | **already fixed** on `claude/wk2` (settled reads; 3 green + 1 under CPU load) |
| 3 | tests | JD1 and XS1 suites were missing from the regression list until IN1 added them. | — | bug (fixed in IN1) | none |
| 4 | layout (IPH1) | 69 "tap target < 44" findings kept as *proposed* (Flow 8, Homework 11, Journal 4, drawers 7 …). | `run_tests_phaseIPH1` → `tests/iph1_proposed.json`, check 4 | polish | VS1 layout pass: enlarge the hit area (padding) without changing the look |
| 5 | layout (IPH1) | 25 "two controls share the same pixels" (Settings · System ×12 incl. the System sheet, Watch list/Homework/Ideas). | same file, check 3 | polish | layout decision per row (VS1) |
| 6 | layout (IPH1) | check 6: 17 screens with more than one dark primary button (reported, not asserted). | IPH1 test output "checks 6-8 … 17 / 0 / 0" | polish | keep one dark button per screen, the rest outlined |
| 7 | layout | checks 7 and 8 (label column on phone, lone control on a wrapped row): 0 findings. | — | — | none |
| 8 | perf | First load in the harness 4–8 s. Not a real measure (mock Firebase, fixed waits), but the 3.5 MB single file is the floor on a phone. | `qa1_crawl` seed time | polish | measure on a real phone/network before acting; LG2 only cut 37 KB (1 %) |
| 9 | perf | No view or sheet takes > 56 ms; none > 300 ms. | — | — | none |
| 10 | IN1 follow-up | `≈` estimates appear wherever port money has no split; users with snapshots that predate IN1 will see ≈ until they add a split. By design (owner decision). | Port › pies / Journal Max DD with a snapshot without `split` | polish | optional one-time hint "add a split" on the Equity row (already linked via Update ›) |
| 11 | coverage | Item 6 "reload persistence of every new field" is asserted per field in each job's own suite; there is no single end-to-end reload test with the real Firestore SDK. | — | coverage gap | one smoke test with the Firestore emulator, if available |
| 12 | coverage | Item 5 at 1280: only VS1/phase suites run there; IPH1 audit runs 390 and 375 only. | `iph1_audit.VIEWPORTS` | coverage gap | add (1280, 800) and (1440, 900) to `VIEWPORTS` |
| 13 | coverage | Old-data migration: the pre-TD6 fixtures run inside td6*/cl2/clean1; no suite loads one backup file from before RE1/IN1 and walks every tab. | — | coverage gap | add a "load oldest backup → crawl" run (the QA1 crawl can be reused as is) |

Nothing here blocks the batch-1 PRs. Rows 1–3 are test-suite hygiene, not app behaviour.
