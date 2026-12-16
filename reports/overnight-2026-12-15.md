# Overnight 2026-12-15 — progress log
- [x] SX2 committed on claude/sx2 (ca8a3eb) and pushed (branch only, no PR). phaseSX2 64/64.
- [ ] BL1 baseline repair (claude/bl1 from origin/main 17f305a) — see reports/BL1-baseline.md
- [ ] rebase SX2 on BL1, phaseSX2 + related, full regression, push
## Notes
- First finding (cause a): the "loose Momentum limits" fixtures lack `version:2` + `levRisk`; since MP2 (35965db) `mp1Cfg` ignores a stored mp1 without version 2, so the default 3-open / 2-a-day limits apply. Fixtures patched (re1c_common.doc_c, phase373/374, MP3, hf9, rk1, rk2).
06:35 batch1 committed: lrf clean1 lr3 lr5c fixed, lr2 1 check -> owner decision (Today 390 height 1398 vs 1218), lr5a -> owner decision (Find on phone); earlier: pv1 phase373 phase374 hf9 rk1 rk2 fixtures
07:21 batch2 committed: re1c re1d rk1 hf5_risk e2e1 rx1 nt1b green; owner decisions: re1c 'frees 1 idea', re1c2 STOCK locked chip, ts1b Archived(0) hidden
08:19 batch3 committed; all suites re-run individually; owner decisions listed in BL1-baseline.md; next: FULL regression
09:23 BL1 FULL: 133/143; remaining = owner-decision suites + ng1 flake + ux3 (fixed). Pushed claude/bl1. Next: rebase sx2
09:24 sx2 rebased on bl1 tip ab2536d; phaseSX2 64/0; FULL started
10:03 SX2 FULL on bl1: 136/144; only the 8 owner-decision suites fail (same as BL1). Pushed claude/sx2
