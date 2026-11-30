# RK2 — expectation changes (Risk per idea: one set per account)

Nothing was retired as a feature; these are the old expectations that changed, and why. New suite: `tests/run_tests_rk2.py` (phaseRK2, 49 checks).

| Suite | Old expectation | Now | Why |
|---|---|---|---|
| `run_tests_rk1.py` | Settings inputs `#rkComp / #rkCompFirst / #rkMom / #rkSat` (one set) | `#rk2_<acct>_<key>` — the tests drive the MAIN column (`rk2_main_*`) | one column per account |
| `run_tests_rk1.py` | derived box "Weekly loss limit: Momentum 1.60 % · Sat 0.80 %" | line under each Sat box: "week max x %" (4 x Sat %); derived box keeps "saved plans keep their risk", homework and engine-modifier lines | mockup B/C |
| `run_tests_rk1.py` | Save writes `shared.riskPerIdea = {compTotal, compFirst, mom, sat}` + global `RiskEngine.POLICY` | `shared.riskPerIdea = {byAcct:{main:{…}, fam:{…}}}` + `RiskEngine.policyFor(acct)`; global POLICY is never written | no shared mutable POLICY between accounts |
| `run_tests_rk1.py` | Today SAT line of every account starts with 0.2 % | MAIN 0.2 %, FAM 0.4 % | one-time seed: FAM Sat = 0.40 (SRTp, 30 Nov 2026) |
| `run_tests_rk1.py` | "one line per row" height check | the inputs stay inside the viewport | rows are now a grid with a ฿ line under each box |
| `run_tests_hf9.py` | Settings hint text "Sat ฿48,000 … ฿12,000,000" | `[data-rk2-mon="fam\|sat"]` = "= ฿48,000 · week max 1.6%" and the FAM column base "฿12.0M" | the budget line moved under every box |
| `risk_engine_test.js` | (unchanged) `applyRisk` still tested | + RK2 block: `setRiskSets` / `policyFor` | `applyRisk` stays for the engine's own tests; the app no longer calls it |
