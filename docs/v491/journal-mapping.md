# Journal mockup mapping

Source is Trading-V4.9.html and engine map 05. The latest owner decision supersedes the earlier layout exceptions.

| Tag | Element | Source or handler | Decision |
| --- | --- | --- | --- |
| A | Range, scopes, Trades/Reviews/Not taken, curve and KPIs | renderJournal, lr5Render, realizedPeriod | Use source labels and release actions, bind actual results and periods. |
| B | Demo review note and totals | No supported matching sample rows | Show recorded reviews and use real realized data. |
| C | Legacy details and extra summary tables | lr5Det, renderJournalCond, renderJournalSetup | Park legacy duplicate UI. |
| D | Demo R curve and average are computed from static rows | ideaResult, realizedEvents, rMultiple | Keep engine-defined series and account scope. |
