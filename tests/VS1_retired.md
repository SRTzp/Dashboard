# VS1 — expectations changed in older suites

| Suite | Old expectation | New (VS1) |
|---|---|---|
| run_tests_ts1b | port colours #6741b8 / #2f5bd3 / #0f766e; chip text ≥ 4.5:1 on tinted fill | #7b4fc4 / #2a5bbf / #1f8a78 (brief); tags are coloured text on white, ≥ 4.0:1 (COMP = 4.2:1) |
| run_tests_phase374 | homework text "size 70%" / "Done" in Momentum rows; row action `[data-wl1-act]` | homework pill "Not started · 0/3 ›" / "✓ n/n" (`[data-vs1-hw]`); Holding row shows "#n · ±% · ±R" |
| run_tests_lr5a, run_tests_mv1, run_tests_wc1, run_tests_ux3 | per-row action button (Homework › / Open plan › / Make plan ›), `[data-wl1-act]` hook; phone "Make plan ›" dark in list | button removed from Momentum rows (pill is the tap target; row/panel opens the plan); header gains TO ENTRY, RS legend behind ⓘ; panel main action is dark |
| run_tests_wl2 | header "RS · from high"; phone line 2 ≤ 72px | "RS · high ⓘ"; phone line 2 ≤ 96px (to-entry text added) |
| run_tests_rs2a, run_tests_rs2d | note "Emerging = 3M ≥ 90 … 12M under 85" + custom tag inline | "3M ≥ 90 and 1M ≥ 90 · 12M < 85 ⓘ · Edit rules ›"; liquidity rule + custom tag in the ⓘ popover |
| run_tests_lr5a (phone rows) | ≤ 120px / line 2 ≤ 72px | ≤ 140px / ≤ 96px |
