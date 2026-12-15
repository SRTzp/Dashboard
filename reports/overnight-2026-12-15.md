# Overnight 2026-12-15 — progress log
- [x] SX2 committed on claude/sx2 (ca8a3eb) and pushed (branch only, no PR). phaseSX2 64/64.
- [ ] BL1 baseline repair (claude/bl1 from origin/main 17f305a) — see reports/BL1-baseline.md
- [ ] rebase SX2 on BL1, phaseSX2 + related, full regression, push
## Notes
- First finding (cause a): the "loose Momentum limits" fixtures lack `version:2` + `levRisk`; since MP2 (35965db) `mp1Cfg` ignores a stored mp1 without version 2, so the default 3-open / 2-a-day limits apply. Fixtures patched (re1c_common.doc_c, phase373/374, MP3, hf9, rk1, rk2).
