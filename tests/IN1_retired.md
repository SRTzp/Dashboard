# IN1 — test expectations changed because the brief removes the behaviour

| test | was | now | why |
|---|---|---|---|
| `run_tests_re1c.py` D · "first run" | no snapshot → Provisional basis from entered capital | no snapshot → no basis (`NO_SNAPSHOT`) | IN1: "Never fall back to the old capital fields" |
| `run_tests_ts1.py` KEEP list | Settings still has `sCore`, `sSatB` | those two ids are gone | IN1 removes the Core ฿ / Sat $ boxes |
| `hooks_baseline.json` | ids `sCore`, `sSatB`, `sStrategicCash` | removed from the baseline | same (the 3 removed boxes) |
| `lib_phase39.launch` | fixtures with capital only | a shared fixture adds one confirmed snapshot (Total = old capital → same risk numbers) when the book has no `equitySnapshots` key | the entered-capital proxy is gone, so fixtures need a snapshot (`in1_auto_snap`) |
| `run_tests_phase57.py` (GL2) | compared the entered portfolio value with Settings capital; link opened Settings | compares with the snapshot Total, text "Equity snapshot", link opens the snapshot sheet | the capital boxes are gone (equity is typed only in the snapshot sheet) |
