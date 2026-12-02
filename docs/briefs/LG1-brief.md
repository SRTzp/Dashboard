# LG1 · Report: old / folded / unused features (REPORT ONLY — no code change)

SRTp 1 Dec 2026 (item 7). Branch none needed (read-only; run on fresh origin/main after TD6). Goal: list what can be removed so the app is lighter; SRTp decides what goes.

## Find
- Folded or hidden UI: `<details>` / collapsed sections (e.g. Today `Details · risk · sectors · accounts`), old views kept behind flags (LR5a 4-tab full thesis, legacy Sat v1/v2 screens, old weekly-picks remains after TD6), settings rows that no screen reads, buttons that the E2E1 crawl never reaches, functions with no caller (static grep + coverage run of the full regression), CSS blocks with no matching element, Firestore fields written but never read (and read but never written).
- For each: where (selector / function / line), what it shows/does, last job that touched it, used by (callers / tests), risk if removed (low / med / high), suggestion (remove / merge into X / keep).

## Output
`docs/reports/LG1-legacy.md`: one table, worst clutter first, max 80 rows + totals (lines of code / CSS that would go). No edits to index.html or tests. Commit only the report on branch `claude/lg1-report`, push, give me the PR link.
