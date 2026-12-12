# LG2 — cleanup of low-risk legacy items (from LG1)

Source: `docs/reports/LG1-legacy.md`. Branch `claude/lg2` (from `claude/xs1`). No visible change.

## Removed

### Functions with no caller (13)
| function | lines | LG1 row |
|---|---|---|
| `ideaDetailHtmlLegacy` | 36 | 7 |
| `ideaRenderLegacy` | 22 | 16 |
| `ln4GoalLine` | 14 | 27 |
| `hw1PopHtml` | 9 | 36 |
| `cp1WatchCells` | 7 | 39 |
| `ideaCycleFilter` | 4 | 48 |
| `lrfSizeNote` | 4 | 53 |
| `wl5Note` | 4 | 55 |
| `md1DotTip` | 1 | 59 |
| `wl1TrkToggle` | 1 | 68 |
| `wc2Sgn` | 1 | 69 |
| `wc1Money` | 1 | 70 |
| `nt1bSnoozeMy` | 1 | 71 |

### CSS (classes never seen on any element in a full browser run)
Method: a class collector (MutationObserver injected into every page of one FULL regression, JOBS=1) logged every class matching the candidate prefixes. A class is removed only if it is defined in CSS, appears nowhere else in `index.html` (markup / JS strings) or in tests, AND was never seen on an element. Selectors that mention a removed class are dropped; rules that also match other classes keep their remaining selectors. Rules containing a `[data-…]` attribute selector are kept (the hooks superset check counts them).

| group | LG1 row | classes removed |
|---|---|---|
| `.pf*` | 8 | 19 |
| `.ln1*` | 11 | 21 |
| `.lf*` | 12 | 31 |
| `.sum*` | 15 | 15 |
| `.rs*` | 17 | 10 |
| `.ps1*` | 22 | 18 |
| `.td*` | 23 | 10 |
| `.ln2*` | 34 | 12 |
| `.wi*` | 38 | 8 |
| `.s7*` | 40 | 37 |

Total: 181 classes · 350 rules removed, 14 trimmed.

**Kept although they looked unused:** `.wi-HIGH`, `.wi-LOW`, `.wi-MED`, `.wi-NA` — the collector saw them on real elements (classes built by string concatenation). Rules with `[data-pf-row]` / `[data-seg]` selectors are kept for the hooks check.

## Kept (and why)
- **Rows 56, 57** `exitedQty`, `ideaStatusOf` — generated into `index.html` from `risk-engine.js` (`sync_re1`), not dead code.
- **Rows 14, 33, 44, 47** `lr2GlanceHtml`, `pvDrawerHtml`, `bdThesisHtml`, `pvLegChip` — no caller, but they hold hooks listed in `tests/hooks_baseline.json` (`data-lr2-move`, `data-lr2-card=…`, `pvLastIn`, `pvSetLast`, `data-pv-done`, `bdAddThesis`). Kept by decision (no test weakened).
- **Row 6** `td3-other` + dev hooks: phase106/108/lib_phase39 expectations would have to change.
- **Row 26** Settings `data-rk1-hidden` sections: inputs are read by save code and asserted by `run_tests_rk1`; needs null-guards + a test change.
- **Row 30** `ln4More` — visible block (suggestion was merge/remove).
- **Rows 72–76** settings fields `l2Cap tierA tierB capTotalA capTotalB` — need a runtime read check first.
- All medium / high rows: untouched per the brief (old Sat screens, legacy Today branch, `.cc*` `.bd*` `.ui*` `.wl*` CSS, weekly-picks mirror, functions with test references).

## Before / after
- Screenshots: Today, Plan, Watch (list, ideas, screen, ports all/core/sat), Journal, Port, Settings × 1440 + 390 = 22. 21/22 byte-identical. `watchport_all_390` differs between two runs of the OLD code itself (unstable); the second old run is byte-identical to the new code → zero pixel diff.
- `index.html`: 3534565 → 3497719 bytes (37750 → 37321 lines).
- Regression time: before 8125 s (XS1 full run). After: 8182 s on the full run at the IN1 tip (LG2+IN1; the added IN1 suite and jd1/xs1 included) — no measurable speed-up; the browser suites dominate.
