# TD6 — expectations changed in older suites (log)

## TD6a
| Suite | Old expectation | New |
|---|---|---|
| run_tests_phase366 | Weekend list ids `wk_assets` ("Pick assets for the week", tag SAT) | `wk_ports` ("Port strategy", tag PORTS) — same position in the list |
| run_tests_ts1b | COMP teal #1f8a78 / contrast ≥ 4.0 on white | COMP #187566, ≥ 4.5 on white and on the tint (VS1 relax reverted) |
| rs2_selftest | `ma_fields` with 150 bars = {last, lastDate} | + `ma50` / `vsMa50` (10-week average, from 50 bars) |
