# QF1 — QA1 follow-up: test hygiene

No app change (the one CSS fix found on the way is HF12, a separate PR before this one).

## 1. Stale suites (QA1 row 1)
| suite | result | reason |
|---|---|---|
| `hw2` | **updated** → `REST` (206/0) | Today rows moved to TD6 (`.td6b-it` carries `data-re2-row`); phone folds the Today cards, so the test opens them (`td6bOpen`). No check loosened. |
| `rm1` | **updated** → `REST` (66/0) | RM1 Flow strip deleted in AU3: same facts now in the LN3 hero (`[data-ff-cap=hero]`) and the Regime card row (opened with `bdOpenRow('regime')`). CP1 (intended): Today label "Mixed" → "Pullback", Compounder red/red 60 % → 75 %. The 390 px cut-off it found was a real bug, fixed in HF12. |
| `light` | **updated** → `REST` (9/0) | The LR4 phone "mood / next news" band no longer exists at 390 (TD6 Today has a Market line instead), so that one check is removed; the 9 colour / screenshot-identity checks are unchanged. |
| `up1` | passes → `REST` (66/0) | — |
| `id1` | **retired** | Ideas detail rebuilt by NT1 (#93) + LG2: no tabs row / sticky header / "n of 4 ready"; Not taken chip → EX2 sheet. |
| `pv1b` | **retired** | Plan card redesigned by PC2 (#94) / RX1 (#113): no on-card leg chips / one-line money line; legs live in the LR3 ticket (run_tests_lr3). |
| `phase51` | no change | Already retired by RK1 in `tests/_retired/README.md` (file stays: `lib_phase54/100/106` import it). |

## 2. Layout audit at desktop sizes (QA1 row 12)
`iph1_audit.VIEWPORTS` += (1280, 800), (1440, 900). Desktop viewports run checks 1–3 only (cut text, past the edge, overlap) and no notch band; 4–8 are phone checks. 54 new findings → `tests/iph1_proposed.json` as *proposed* (1440: 25 overlap · 1280: 19 cut text, 9 overlap · 1 tap target at 375). `run_tests_phaseIPH1` 25/0.

## 3. Old-data walk (QA1 row 13)
`tests/run_tests_olddata.py` (in `REST`): no pre-RE1/IN1 backup exists in `tests/`, so the fixture is built from the oldest shape the migrations handle (no shared / snapshots / cashFlows / re1 / psRisk / heatV2 …, trades without posGroup / sl0, cards without plan.ps1). Walks 36 views (every tab, sub-tab, sheet) at 1440 and 390; fails on pageerror, console.error, unhandled rejection, "Not saved" bar, NaN / undefined / [object Object]. 10/0.
