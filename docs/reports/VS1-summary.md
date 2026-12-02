# VS1 — calm style + Momentum list + Screen rule line

**Done**
- A. One CSS block at the end of the stylesheet: cards = shadow only (no borders), radius 16, page bg #F3F4F6; inner boxes plain; tags = coloured text (MMT #2a5bbf · COMP #187566 · SAT #7b4fc4); plan cards get a 3px port bar; one caps-label style (11px, .07em, #7B818C; 12px on phone).
- B. Momentum: new TO ENTRY column (planned "4.2% to entry" blue · holding "#n · ±% · ±R" · else "—"), amber homework pill (green ✓ when done) replaces the row button, RS legend behind ⓘ on "RS · high".
- C. Screen: rule line sits after Reset on the preset row ("3M ≥ 90 … · Edit rules ›"); liquidity rule + custom tag in ⓘ.
- Tests: `tests/run_tests_vs1.py` (100 checks, in run_regression.sh) · old expectations: `tests/VS1_retired.md`.

**Not applied**
- Wholesale "body 14.5 / meta 13" font-size change (too many overrides in the one-file CSS; labels only).
- COMP teal: the brief's #1f8a78 was 4.2:1 on white; TD6a darkened it to #187566 (5.6:1).

**Screenshots**: docs/screenshots/vs1-*.png (before: docs/mockups/vs1-orig-*.png).
