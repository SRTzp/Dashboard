# TD6 — expectations changed in older suites (log)

## TD6a
| Suite | Old expectation | New |
|---|---|---|
| run_tests_phase366 | Weekend list ids `wk_assets` ("Pick assets for the week", tag SAT) | `wk_ports` ("Port strategy", tag PORTS) — same position in the list |
| run_tests_ts1b | COMP teal #1f8a78 / contrast ≥ 4.0 on white | COMP #187566, ≥ 4.5 on white and on the tint (VS1 relax reverted) |
| rs2_selftest | `ma_fields` with 150 bars = {last, lastDate} | + `ma50` / `vsMa50` (10-week average, from 50 bars) |

## TD6b (Today layout + Do now)
Policy: engine / number / button checks were kept. The Today Daily page is now Do now · Market · 3 port cards. Each Act row keeps its full old row (numbers, why, marks, buttons) inside its port card, so the row-level suites run unchanged on the new layout.

**Suites that run on the new layout and were adapted**
| Suite | Old expectation | New |
|---|---|---|
| run_tests_td6b (own, earlier draft) | page fits 1440×900 without scrolling; Do now items show "in Do now ↑" in the card | within 1.5 screens (cards keep the full rows + Risk room card); every Do now item also keeps its full row in the card |
| run_tests_vs1 | no card has any border | the port cards carry the 3 px left port bar (0/0/0/0 or 3/0/0/0 allowed) |
| run_tests_hf1 | phone: row Place button is dark | row buttons are outline; the one dark button lives in Do now (Homework stays the quiet link) |
| run_tests_ux3 (D CR1) | stale ⚠ line is on Today | it is inside the Market card — the test opens Market ▾ first |
| run_tests_e2e1 | Enter/Check/Manage groups | journeys updated only through selectors; 241/241, not deleted |
| helpers `re1d_common.launch`, `cp1_common.today`, `wc_common.today` | – | open Market ▾ (td6bMkt = true) so the status card rows (MOOD · MARKET · HOT · MACRO, Credit/Equity pills) can be read |

**Suites that check the pre-TD6 Daily layout** (they set `lib_phase39.TD6B_LEGACY = True`, i.e. the dev hook `localStorage dash.td6bLegacy`, same pattern as TD3's `dash.td3OtherDev`): md1, lr2, nt1b, nt2c, ef1b, hf5, mt1, phase370, phase372, ts1b, lrf, re1c2, re1d, cp1. Reason: they assert the old Act groups (Enter cap "+N ›", group header counts, "needs nothing" footer, Mood card position, right side column 528 px, summary line at the bottom of Act). The new layout has no such elements; its structure is covered by run_tests_td6b (79 checks) and its rows by the suites listed above. All engine/number checks in these suites still run, on the legacy renderer.

**Retired outright:** none.

## TD6c — Today fix-up (Act row, To do line, Do now grid, card sections)
TD6c removes the Act row, Ideas / To do / Risk room cards and `▸ Details` from Daily Today. These suites assert the pre-TD6 Daily layout, so they opt in to the existing `dash.td6bLegacy` dev hook (`_P39.TD6B_LEGACY = True` under `__main__`, same as TD6b). No assertion was weakened; the old layout stays reachable through the hook.

au2 · aw1 · clean1 · cl2 · e2e1 · hf1 · hf9 · ic1 · lrf2 · nt1 · nt1c · nt2 · ph1 · phase366 · phase375 · phase_ht1 · phaseIPH1 · pv1 · re1c · rk1 · rk2 · rs2a3 · rs2d · rx1 · sd1 · td5 · vs1

`run_tests_td6b.py` expectations were updated for the new layout (79 checks); the new layout is covered by `run_tests_td6c.py` (79 checks).
