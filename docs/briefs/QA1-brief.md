# QA1 · Whole-dashboard bug review (REPORT ONLY — no code change)

SRTp 11 Dec 2026. Run after LG2 on the final code (branch `claude/qa1-report` from `claude/lg2`). Commit only the report.

## Check (automated where possible, using existing tools: E2E1 crawl, IPH1 audit, regression fixtures)
1. **Console / runtime:** load every tab + sub-tab + every sheet reachable in one tap (1440, 390) with the full fixture → list every `pageerror`, `console.error`, unhandled promise, failed Firestore write ("Not saved" bar).
2. **Dead or wrong buttons:** E2E1 crawl — buttons that do nothing, open the wrong sheet, or throw.
3. **Numbers agree everywhere:** risk budget, open risk, room, R, P&L, placed n/m, Exec score — same value on Today, Plan, Port, Journal, Settings, sheets (Main + FAM fixtures).
4. **Flows end to end:** Sat bias plan → Alert hit (manual + TVA1 mock) → Stage 2 → Mark placed → Undo → Filled → TP1 exit → close → Journal → delete (JD1) → Undo; stock plan → entry hit → Decide → placed → filled; Check broker; NG1 pop-up on load / resume / tab switch.
5. **Layout:** IPH1 audit checks 1–8 at 390 / 375 / 1280 / 1440 (overflow, "…", overlap, tap < 44, ✕ hidden, >1 dark button).
6. **Data safety:** reload persistence of every new field (alertAt, alertLog, weekPlan, riskPerIdea.byAcct, deletedTrades, brokerCheck, display prefs); old-data migration (load a pre-TD6 backup fixture) without errors.
7. **Slow spots:** first load time, Today render time, any action > 300 ms.

## Output
`docs/reports/QA1-review.md`: one table `# · area · what · how to reproduce · severity (blocker / bug / polish) · suggested fix`, worst first, max 60 rows + totals. Push the report branch and give me the PR link. Do NOT fix anything.
