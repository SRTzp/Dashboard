# QA2 — whole-dashboard bug review, repeat of QA1 (report only, nothing fixed)

Code reviewed: `claude/wk2b` tip (`fd3331a`: HF12 → QF1 → VS2a → WK2b on top of `main`), 2026-12-13. Same 7 items as QA1, same method (existing suites + one throw-away crawl, not committed), viewports **1440 + 390 + the new 1280**.
Totals: **0 blocker · 0 open bug · 6 polish still open or new · 2 coverage gaps still open** · 8 of QA1's 13 rows fixed or confirmed none. Two real defects were found *during this batch* by the FULL run and fixed before the push (rows N1, N2 — listed for the record).

## What was run
| item | how | result |
|---|---|---|
| 1 console / runtime | crawl of 46 views (all tabs, sub-tabs, forced-open sheets/overlays, the Watch fixture views) at **1440, 390 and 1280** = 138 views, full Main + FAM fixture; listening for pageerror, console.error, unhandledrejection, "Not saved" bar | **0 errors, 0 unhandled rejections, 0 "Not saved"** at all three sizes (QA1: 72 views, 0) |
| 2 dead / wrong buttons | `run_tests_e2e1` (crawl clicks every button once, 1440 + 390) inside the FULL run | **241/241** (same as QA1) |
| 3 numbers agree | suites that compare surfaces: lr5a/b/c, rk1 156, rk2 49, td6a–d 32/79/85/78, re1b/c/d 19/203/336, phaseIN1 45, phase57 … | all green in the FULL run |
| 4 flows | e2e1, jd1 38, tva1 69, ex2 111, ex2b 84, ng1 127, xs1 22 | all green |
| 5 layout | full `iph1_audit.audit()` at 390 / 375 / **1280 / 1440** (QF1 added the desktop sizes; desktop runs checks 1–3 only) + `run_tests_phaseIPH1` 25/0 | counts per size in rows 4–6 and N3–N4 |
| 6 data safety | au2 93, clean1 14, cl2 49, hf*, td6 old-data checks, aw1, **new `run_tests_olddata` (10: oldest backup → walk every tab)** | green |
| 7 slow spots | `performance.now()` around every view switch / sheet open (138 views) | slowest **43 ms** (Watch · Screen 390); Today · Daily 34 ms; **no action > 300 ms** (QA1 slowest 56 ms) |

FULL regression on this tip: **140/140 ok** (`JOBS=1`, 2 h 27 min). Its first attempt had 2 real failures (N1, N2), both fixed and re-run green — see below.

## Findings (worst first) — "vs QA1" = fixed / still open / new
| # | area | what | how to reproduce | severity | vs QA1 | suggested fix |
|---|---|---|---|---|---|---|
| 1 | layout (IPH1 check 4) | **47** "tap target < 44" findings remain proposed (QA1: 69) — Flow 8, Watch Homework fixtures 17, Journal 3, Today 5, drawers/sheets… | `run_tests_phaseIPH1` → `tests/iph1_proposed.json`, check 4 | polish | **still open, 22 fewer** (VS2a fixed 16 rows with invisible hit boxes + 6 more dropped by the audit) | VS2b: the remaining rows are tight (a 44 px box would cover a neighbour's centre) or clipped — needs a layout decision per row |
| 2 | layout (IPH1 check 3) | 25 "two controls share the same pixels" at 390/375 (Settings · System ×13 incl. the System sheet, Watch list/Homework/Ideas) | same file, check 3 | polish | **still open (25 → 25)** | layout decision per row (VS1/VS2b) |
| 3 | layout (IPH1 check 6) | 17 screens with more than one dark primary button (reported, not asserted) | IPH1 output "checks 6-8 … 17 / 0 / 0" | polish | **still open (17 → 17)** | keep one dark button per screen |
| 4 | layout, desktop | **13 overlaps at 1280 and 25 at 1440**, all in the Watch › Homework fixtures (textareas against "Open plan ›" / "Make plan ›" / chips, "Find ticker" label against a textarea) and Settings · System at 1280 | `iph1_audit.audit()` at (1280, 800) / (1440, 900); e.g. ZZ Homework 1280 "Find ticker"/"They raise fees" 120×17 | polish | **new** (QA1 never ran the desktop sizes; QF1 added them) | Homework desktop grid pass: give the footer row its own line or `margin-top` |
| 5 | layout, desktop | **19 clipped / overflowing texts at 1280 only** (check 1): Plan board ticker `NVDA` 43>41 and "1.0% to entry" 75>72 in the card's line 1 (Planned, Ordered, Holding, Stocks ×2, Future), Watch list header "SECTOR VS SPY" 98>92, Watch detail "Momentum" chip 64>42. None at 1440, none at phone sizes. | audit at (1280, 800), check 1 | polish | **new** | let `.pc2-l1` wrap / `min-width:0` + ellipsis at 1000–1300 px; widen the `lr5-th` column |
| 6 | perf | First load in the harness 4–8 s (mock Firebase, fixed waits). The single file is now 3.6 MB; it is the floor on a phone. | seed time of the crawl | polish | **still open** (not re-measured on a real phone) | measure on a real phone / network before acting |
| 7 | IN1 follow-up | `≈` estimates wherever port money has no split — by design | Port › pies / Journal Max DD with a pre-IN1 snapshot | polish | **still open (by design)** | optional "add a split" hint |
| 8 | coverage | No end-to-end reload test with the real Firestore SDK (the mock db lives in the page); per-field persistence is asserted in each job's suite | — | coverage gap | **still open** | one smoke test with the Firestore emulator |
| 9 | tests / hygiene | A regression run rewrites tracked PNGs (`tests/screenshots/*`, `docs/screenshots/hf10-*`, `wc2-*`, `screenshots/`), so every worktree is dirty after a run and a careless `git add -A` commits them. Each job had to `git checkout --` them first. | run any suite, `git status` | polish | **new** | write run output to an untracked dir, or add them to `.gitignore` |
| 10 | tests | 140-suite FULL run takes 2 h 27 min with `JOBS=1` (one-at-a-time was requested for this chain) | `bash tests/run_regression.sh` | polish | **new** | keep `JOBS=4` for normal runs |
| N1 | layout (found by the FULL run, **fixed before push**) | VS2a: the `.ccFoot .ccBtn::after` hit box hung 4 px below a scrolling core sheet → `scrollHeight > clientHeight`, `re1d` failed at 360/390 ("sheet fits one screen"). Hit box now grows upwards only; 92-screen pixel diff still 0. | `run_tests_re1d` on the VS2a tip | bug (CSS only) | **new, fixed** on `claude/vs2a` (`24f03ea`) | — |
| N2 | tests (found by the FULL run, **fixed before push**) | `phase367` expected the To do card on Saturday's Weekend view; WK2b removed it there by design. Test now switches to Daily and opens the card's "Other n ›" chip. No check loosened. | `run_tests_phase367` on the WK2b tip before the fix | stale suite | **new, fixed** on `claude/wk2b` (`fd3331a`) | — |

### QA1 rows, status
| QA1 # | was | now |
|---|---|---|
| 1 | 7 suites missing from the regression list, 5 failing/crashing | **fixed** (QF1: hw2, rm1 updated and added; id1 and pv1b retired with reasons in `tests/_retired/README`; light updated; up1, olddata, phaseVS2a, phaseWK2b, rm1 in REST) |
| 2 | ex2 [375] flake | **fixed** (ex2 111/111 in both FULL runs) |
| 3 | JD1 / XS1 missing | **fixed** (both in the list, green) |
| 4 | 69 tap targets < 44 | **still open** → row 1 (47) |
| 5 | 25 shared pixels | **still open** → row 2 |
| 6 | 17 dark buttons | **still open** → row 3 |
| 7 | checks 7 / 8: 0 | **none** (still 0 / 0) |
| 8 | first load 4–8 s | **still open** → row 6 |
| 9 | no view > 56 ms | **none** (now max 43 ms) |
| 10 | ≈ estimates | **still open (by design)** → row 7 |
| 11 | no Firestore-emulator reload test | **still open** → row 8 |
| 12 | IPH1 audit at 390/375 only | **fixed** (QF1: 1280 and 1440 added; produced rows 4–5) |
| 13 | no old-backup walk | **fixed** (QF1: `run_tests_olddata`) |

## Notes on this batch (not defects)
* Brief vs code, WK2b: the red "incomplete review" banner only ever existed in Weekend mode; Daily's reminder is the `Wknd n/8` tab badge, so "Daily still shows both" was checked as To do card + badge.
* WK2b's one measurement change: `phaseWK2` "tap targets ≥ 40 px" now accepts an element's own box **or** its 44 × 44 `::after` hit box (the IPH1 rule).
* HF12 also fixed a real 390 px overflow on Flow › Regime found by the stale `rm1` suite (CSS only, screenshots in `docs/screenshots/hf12`).
* `gh` is not installed on this machine; branches are pushed, PRs were not opened from here.
