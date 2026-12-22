# Watch research

The existing Watch document remains the source of membership. The job polls active symbols hourly, in batches of up to 10, oldest attempt first. Scheduling delays and backlog can extend the wait. A manual run on main uses the same checks. No client-side API keys, broker connection, migration, or new write permission are required by the worker.

## Start safely

1. Run `python3 tests/watch_research_test.py` and `python3 tests/watch_research_browser.py` with the existing Playwright setup. For a public-data preview, install the dependencies listed in the workflow and run `python3 scripts/watch_research.py --preview ANET`. This command never opens Firebase or calls AI.
2. After review and merge, reuse the prices job's FIREBASE_SA and FIREBASE_UID repository secrets. Set SEC_USER_AGENT as a repository **secret** containing an application name and approved owner contact email. Never put contact details in source. Without a contact the worker skips EDGAR. Test that existing Firestore rules permit owner-only edits to watchOpinions and watchRestored before enabling production.
3. To opt in, set the Actions variable WATCH_RESEARCH_ENABLED to 1 and run Watch research on main. Check the counts and a symbol on Watch. An inactive workflow leaves existing data untouched. Clear the variable to pause. A scheduled workflow can have platform delays.
4. For optional AI, set WATCH_OPENAI_API_KEY as an Actions secret and WATCH_AI to 1. Clearing WATCH_AI stops new calls. GPT-5.4 mini is fixed so changing a model cannot silently change the price. The business summary uses only the public symbol and profile. The catalyst request adds five public news snippets and three financial periods. Each is cached separately by content. No trade, balance, opinion or note goes to AI.

## Watch AI budget

The worker limits estimated standard token charges to USD 3 per Bangkok calendar month. Firestore stores monthly totals under watchAiBudget/YYYY-MM and an individual requests subcollection with time, task, reserved amount, input and output tokens and charged estimate. Amounts are integer billionths of USD. Keep these documents server-only. The limit is specific to this worker and excludes taxes, other API clients, GitHub and Firebase.

Before each call a transaction reserves a conservative input estimate plus the full output allowance. The worker counts uncached input at USD 0.75 and output at USD 4.50 per million tokens. Verify rates at https://developers.openai.com/api/docs/models/gpt-5.4-mini before enabling and after price changes. A second transaction reconciles reported usage. A missing response retains the reservation. Missing ledger access blocks AI. A request that cannot fit waits until the next month. Data refresh continues. This is an application estimate, not a provider billing guarantee.

## Data and limits

The service writes only watchResearch using the document update time as a precondition. It skips archived symbols and conflicts. A restored symbol reuses fresh blocks, old Momentum views are available for reference, and current Core opinion survives. One stock remains on one active track at a time. Watch is shared between books. Hard delete is still destructive. A valuation, review, or a tag does not complete homework or change sizing.

Market refresh is daily, volume uses the latest completed session divided by the previous 50. Earnings dates are estimates. Financial checks and news run weekly and more frequently around a known earnings date. Company descriptions refresh every 90 days. Partial failures retain previous blocks with retry timestamps. SEC Company Facts supports matching US-GAAP USD standard tags. Yahoo Finance via yfinance supplies backup, Thai .BK data, business profiles, volume, estimated dates and news. Coverage varies. Period labels are fiscal ends, YoY uses a prior-year match within 350–380 days and a positive base. Derived fourth quarter sales and gross profit use FY less nine months. EPS is never added or subtracted. Corporate actions and restatements can require manual reconciliation. Missing fields remain empty. AI impact is a hypothesis based on a dated snippet, not a verified company announcement. Check the source.

References
- https://www.sec.gov/search-filings/edgar-application-programming-interfaces
- https://developers.openai.com/api/docs/guides/structured-outputs

## Core review

Core follows the explicit Watch track and otherwise uses active ladder cards. The job reads ticker, track, strategy and status for this fallback. A separately cached Core draft uses only the public symbol, business profile, currency and up to five annual and eight quarterly periods. It shares the same monthly AI budget. The draft is a hypothesis. Empty sections use research questions. Forward P/E is dated to the profile refresh. Verify assumptions and management claims independently.

The author can insert a draft into an empty thesis or breaker field in Homework. Inserting uses the existing autosave. Evidence and explicit confirmation remain the author's responsibility. The worker cannot mark Homework complete or change position sizing.

## Financial trends

Momentum shows signed quarterly YoY rates and gross margin levels. Core compares the latest annual values to the previous fiscal year, with margin changes in percentage points. Select a metric to inspect every observation. Gaps interrupt charts. Quarter labels follow the annual reporting boundary. A dated period is used when the fiscal label cannot be established.

For SEC issuers the worker checks the latest matching 10-K XBRL instance. It uses a single USD segment or product/service breakdown, rejecting overlapping totals and mismatches beyond 0.1%. Smaller residuals are displayed separately. If no breakdown qualifies, the UI uses existing Fact Sheet streams or explicitly shows missing coverage. The first enabled SEC refresh rechecks older cached financial blocks.
