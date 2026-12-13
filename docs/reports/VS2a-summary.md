# VS2a — tap targets ≥ 44 px, look unchanged

**Fixed (16 of the 70 check-4 rows, 11 selectors):** Core weekly-close sheet `Cancel` / `Save`, Manage + Plan drawer `Checks` · `Edit plan` · `Update` · `Cancel` · `pc2-fold` summaries, New Core plan sheet `Details`, Settings · System `lrDef` summaries, Watch Homework `+ context`, Add-stocks sheet `Cancel`, Ideas import `⋯`. CSS only: a transparent, centred `::after` hit box (`max(100%, 44px)`), `:where(…){position:relative}` (zero specificity), phone only (`max-width:600px`). `tests/iph1_proposed.json`: 70 → 54 check-4 rows.

**Left as proposed (54 rows) — needs a layout decision, VS2b:**
- **brand sync dot (`#brandSync`, 25 rows):** its box is clipped by `overflow:hidden`; opening it changes one row of anti-aliased pixels (≤ 8/255) at the dot's rounded edge — not 0 pixels, so not done. On the Homework page it also sits next to the `‹` back button.
- **Neighbours too close (check 3, shared pixels / the 44 px box would cover another control's centre):** Flow (`ffSeg` buttons, `Edit` QT, QT warning, hero rows, legends), Journal (`jseg` account / scope, `re1-tl` summaries), New Core plan `Place order now` / `Later`, Settings `Sign out`, Watch `Clean up` / `+ Add` / `Restore`, Homework chips `hw2-chip` / `+n`, Today `Playbook ›`.

**Proof**
- Screenshot diff, before (QF1 tip) vs after: **92 screens, 0 differing pixels** — 1440 and 390; Today (Daily, Weekend), Plan (all segments, Stocks, Future, drawers), Flow, Watch (list, detail, Screen, Ideas, Homework — fixture too), Journal, Port, Settings (3 sheets) and every overlay. Two earlier attempts were rejected for that reason (a `transform` centring and `overflow:visible` on the brand dot each changed anti-aliased pixels).
- `run_tests_phaseVS2a` (in `REST`): 56 fixed controls probed on screen at 390 + 375 — each has a ≥ 44×44 box, no other control's centre inside it, free points of the box hit the control (not clipped / covered); check 4 asserts the fixed rows can't come back.
- `run_tests_phaseIPH1` 25/0, `run_tests_e2e1` 241/241, fast checks green.

## Fix found by the FULL regression
`re1d` ("cancel sheet fits one screen" / "review sheet no overflow" at 360 + 390) failed on the VS2a tip: the `.ccFoot .ccBtn::after` hit box hung 4 px below the bottom edge of the scrolling sheet and added scroll height. Fix (CSS only): `[data-core-sheet] .ccFoot .ccBtn::after{top:calc(100% - max(100%,44px))}` — the hit box grows upwards only. `re1d`, `phaseVS2a`, `phaseIPH1` green; the 92-screen pixel diff vs the QF1 tip is still 0 px.
