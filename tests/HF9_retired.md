# HF9 — retired / updated checks

None. No existing suite needed a change for the single risk base: RE1, CP1, MT1, RX1, HF5, E2E1 and the rest pass unmodified (full regression 112/112, 0 failing).
The one removed display fragment — "(= x% of Sat)" on the Sat size line, a second pool-based % — was not asserted by any suite.
New suite: `tests/run_tests_hf9.py` (phaseHF9, 20 checks), added to `tests/run_regression.sh`.
