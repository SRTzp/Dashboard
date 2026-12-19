# Job 7 · Today workflow differences (not changed)

| Area | Mockup | Current live implementation / decision |
| --- | --- | --- |
| Do now | Sample AAPL exit then CCC order | Existing action ordering and risk/trading state determine rows. Fixture yields CCC order and AAPL Homework; no fabricated sell or quantity. Core/Momentum exit checks still precede Homework when triggered. |
| Scope | Sample Main labels | Do now uses the pre-existing active-account model; broker reconciliation remains combined, and shared ideas are excluded from its trade actions. No cross-account change. |
| Focus / Stock | Demo focus, fixed examples | Focus only when existing tdFocusFit returns an eligible row; homework, due ideas and additional rows are current data. No new selection rule. |
| Week | Demo selection | Real ICT Monday–Sunday weeks (internal Sunday key), existing history and read-only past-week behavior retained. Strategy and each of eight checklist actions use existing destinations. |
| Safety | Example static action labels | Blocked reason exposed by existing action, not a false Place. Pauses/Lev locks and real position exits come from existing rules. Risk counters and amounts are not hard-coded to the mockup. |
| Market / To do | Absent in mockup screenshot | Explicit Job 7 requirement supersedes parking: both visible at desktop 1440×900. |

Presentation differences: mobile week meter retained by owner requirement; actual row counts and copy alter vertical spacing; narrow phone heading wraps where the reference does. No trading logic, sizing, account-isolation, schema, sync or persistence changes.
