# WK2b — Weekend view clean-up

No step logic change: `n/8`, Next step, the `wk_stops` sub-flags and `weekPlan` are the WK2 ones.

1. **To do card** removed from Weekend mode; a quiet `To do n ›` line under the Weekend title opens the same list in a sheet (`ltOverlay`, re-renders while open). Daily unchanged.
2. **Red banner** `data-td3-incomplete` removed from Weekend. *Brief vs code:* the banner only ever rendered in Weekend mode (Daily never had it); in Daily the reminder is the `Wknd n/8` tab badge, which is unchanged — so Daily got no new banner (that would have changed the approved Daily layout). 
3. **Overview = one line** (`Week ±xR · placed n/m · Exec ✓ · change_if ☐ Flow › · ☐ New ideas 0/2 › · Equity snapshot Update › · Journal ›`): ticks are inline, same `td3WeekTick` handler / `weekLog`; one row at 1440, 2 lines at 390 (375 too). The **Port strategy row is removed** — `wk_ports` is *auto* (done = plan saved), so there is no manual tick to move; it stays in the 8-step model and in the Next step button. Week R / placed only with data.
4. **Satellite · Next week:** the second heading is gone; `Swing` pill · `BTC ↓ ✕` chips · `+ asset ›`; the picker (asset buttons + `Not trading this week`, one option inside it) opens only from `+ asset ›`. Same draft / `weekPlan` fields.
5. Last week with no data → `no trades last week`.

Small ticks / links in the Overview and the To do line are drawn small with a 44 × 44 `::after` hit box (IPH1 / VS2a rule); `phaseIPH1` still 25/0.

## Tests
`run_tests_phaseWK2b` (new, in `REST`): 44 checks, 1440 + 390. Updated to the approved layout (no check loosened except the note below): `phaseWK2` (Overview ids, Sat picker, "no trades last week"), `td6a` (the wk_ports row → the model), `phase366` (Overview inline items instead of 7 rows). **One measurement change:** `phaseWK2` "tap targets ≥ 40 px" now accepts an element's own box *or* its 44 × 44 `::after` hit box (the project's IPH1 rule) — needed because the Overview items are intentionally small to fit 2 lines at 390.
Related, green: `phaseWK2` 54, `td6a` 32, `td6b` 79, `td6c` 85, `td6d` 78, `sx1` 120, `phase366` 118, `ex2b` 84, `au2` 93, `phaseTG1` 48, `phaseIPH1` 25, `phaseVS2a` 7.
Screenshots: `docs/screenshots/wk2b-weekend-1440.png`, `-390.png`.
