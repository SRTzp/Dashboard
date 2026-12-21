# Watch research

The existing Watch document remains the source of membership. The job polls active symbols hourly, in batches of up to 10, oldest attempt first. Scheduling delays and backlog can extend the wait. A manual run on main uses the same checks. No client-side API keys, broker connection, migration, or new write permission are required by the worker.

## Start safely

1. Run `python3 tests/watch_research_test.py` and `python3 tests/watch_research_browser.py` with the existing Playwright setup. For a public-data preview, install the dependencies listed in the workflow and run `python3 scripts/watch_research.py --preview ANET`. This command never opens Firebase or calls AI.
2. After review and merge, reuse the prices job's FIREBASE_SA and FIREBASE_UID repository secrets. Set SEC_USER_AGENT as a repository **secret** containing an application name and approved owner contact email. Never put contact details in source. Without a contact the worker skips EDGAR. Test that existing Firestore rules permit owner-only edits to watchOpinions and watchRestored before enabling production.
3. To opt in, set the Actions variable WATCH_RESEARCH_ENABLED to 1 and run Watch research on main. Check the counts and a symbol on Watch. An inactive workflow leaves existing data untouched. Clear the variable to pause. A scheduled workflow can have platform delays.
4. AI is optional and billed separately. Only after cost approval, set WATCH_OPENAI_API_KEY as a secret, WATCH_AI_MODEL to a Responses model supporting structured output and WATCH_AI to 1. The worker sends only the symbol, public business description, five public news snippets and three financial periods. It never sends trades, user notes, opinions, or balances. Each changed input may generate a request. Clearing WATCH_AI stops new AI calls. No model is required for financial tables or headlines.

## Data and limits

The service writes only watchResearch using the document update time as a precondition. It skips archived symbols and conflicts. A restored symbol reuses fresh blocks, old Momentum views are available for reference, and current Core opinion survives. One stock remains on one active track at a time. Watch is shared between books. Hard delete is still destructive. A valuation, review, or a tag does not complete homework or change sizing.

Market refresh is daily, volume uses the latest completed session divided by the previous 50. Earnings dates are estimates. Financial checks and news run weekly and more frequently around a known earnings date. Company descriptions refresh every 90 days. Partial failures retain previous blocks with retry timestamps. SEC Company Facts supports matching US-GAAP USD standard tags. Yahoo Finance via yfinance supplies backup, Thai .BK data, business profiles, volume, estimated dates and news. Coverage varies. Period labels are fiscal ends, YoY uses a prior-year match within 350–380 days and a positive base. Derived fourth quarter sales and gross profit use FY less nine months. EPS is never added or subtracted. Corporate actions and restatements can require manual reconciliation. Missing fields remain empty. AI impact is a hypothesis based on a dated snippet, not a verified company announcement. Check the source.

References
- https://www.sec.gov/search-filings/edgar-application-programming-interfaces
- https://developers.openai.com/api/docs/guides/structured-outputs
