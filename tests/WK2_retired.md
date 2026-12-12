# WK2 — test expectations changed on purpose
| suite | check | change | why |
|---|---|---|---|
| phase366 | 1 "ONE list of 8 in routine order" | order is now Overview rows (ports, ideas, change_if, Exec) → Compounder (news) → Momentum (cands) → Satellite (impact); `wk_stops` has no `[data-td3-wk]` row | WK2 regroups by port |
| phase366 | 1 group tags / numbers / header | same 7 rows in the new order; header is `Weekend · Thu 1 Oct · review 2/8 · ~35 min left` | WK2 title line |
| phase366 | 6 Raise stops (5 checks) | ticking is per port (`[data-wk2-stoptick]`), done state read from `td3WeekModel` + `weekLog[Mon].portDone` | step covers several ports |
| phase366 | WK1fix / WK1fix2 (390 row text width, tag on same line) | 7 rows instead of 8 | stops rows are the port rows |
| phase366 | `weekend()` helper | opens the three folded phone cards | cards are folded by default on the phone |
No assertion was removed or loosened; the old checks still run on the same rows.
