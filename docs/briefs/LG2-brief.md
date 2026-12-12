# LG2 · Cleanup: remove low-risk legacy items from the LG1 report (LOCKED)

SRTp 11 Dec 2026: "remove every low-risk item". Source: `docs/reports/LG1-legacy.md`. Branch per chain. **No visible change** for SRTp (everything removed is unused).

## Remove
- Every LG1 row with **risk = low** whose suggestion is `remove` (functions with no caller, unused folded blocks, `<details hidden>` rows nothing shows, e.g. `ideaDetailHtmlLegacy`, `ideaRenderLegacy`, `lr2GlanceHtml`, `ln4GoalLine`, Settings `data-rk1-hidden` sections).
- Low-risk CSS groups (`.pf*`, `.ln1*`, `.lf*`, `.sum*`, `.rs*`, `.ps1*`, `.td*` … rows marked low) **only after** a browser coverage run of the full regression confirms each selector is never matched; keep any selector that matches anything.
- Do NOT touch medium/high rows (old Sat screens, legacy Today branch, `.cc*`/`.bd*`/`.ui*`/`.wl*` CSS, weekly-picks mirror, functions with test references) — list them as "kept" in the report.

## Rules
- Before/after: same screenshots for Today / Plan / Watch (all tabs) / Journal / Port / Settings at 1440 + 390 → pixel diff must be zero (or explain each diff).
- No test may be deleted or weakened; if a test referenced removed code only, log it in `tests/LG2_retired.md` with the reason.
- Report `docs/reports/LG2-cleanup.md`: removed (name · lines), kept (name · why), index.html size before → after, regression time before → after.

When the FULL regression + hooks are green, push and give me the PR link. If anything fails or needs a decision, stop and ask me. Run suites one at a time.
