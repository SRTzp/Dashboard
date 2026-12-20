# Today controls before the rebuild

Baseline `695d2e5`. Each ID is a user-facing control, action group with its constituent actions, or a conditional warning. App model and exact hook names are listed in the approved mapping. Older renderer paths and shared sheets are part of this inventory when reached from Today.

| ID | Before the rebuild |
|---|---|
| T01 | Trading header, sync indicator, retry sync, six tabs with selected state and badges, phone nav/swipe, and tab keyboard shortcuts |
| T02 | Main/Family selector, account keyboard shortcuts, More menu, New plan/button and T shortcut, Portfolio settings, Industries, Display, System settings |
| T03 | Daily and Weekend controls, date and US market opening time, weekend incomplete badge, mode persistence for the day |
| T04 | Account goal and account details, goal editor, per-account open risk, futures leverage, risk room, DD/Open Risk detail, account scope |
| T05 | Momentum account switch, weekly usage/meter and cap, current/day and weekly entries, Open and Stock/Lev slots |
| T06 | Warning states for unknown/missing exposure, weekly limit, daily limit, no equity snapshot or stale snapshot, emergency/DD, half risk, streak pause, Lev lock, execution skipped/review due, and plan not set |
| T07 | Do now priority, real primary action, follow-up links, time chips, no-task state |
| T08 | Broker reconciliation across Main/Family, check counts, open sheet, check/uncheck each row, fix/fill/cancel, Match rest, close, changed-row recheck, last-checked timestamp and reopen |
| T09 | Placed and execution count, open, mark placed, quick placement and Undo, see already placed/not taken, neutral skip exclusion |
| T10 | Plan review and decisions, order entry levels and stop, account/quantity, Place and account validation, Decide, Place/Skip/Later, edit/reprice/cancel, passed entry/aged plan, reason and execution review via Journal |
| T11 | Fill and waiting orders, level and quantity/price entry, confirm, as-fill safety policy, fill status, real filled/unfilled routes |
| T12 | Holding card, actual price and timestamp/last close, missing/stale quote, stop/target/distance, stop and next action, warning and caps, open position, move stop, partial exit, full close, manage and homework/add-on sizing reason |
| T13 | Stage 1 card and status/direction, EMA50 and setup, optional saved Zone, Edit/Cancel, cancellation confirmation, alert/Alert hit, next stage, no counter-trend |
| T14 | Strategy cards per strategy, stance and risks, room, selected sectors, enabled products and direction, notes, Big Move and idea/timeframe, Edit, collapse or expand, +more, empty states and Add via Plan |
| T15 | Ideas/Watch routes, due count, per-idea task and review, snooze/done/drop and Undo when applicable, Homework and Fact Sheet routes |
| T16 | Existing Focus sources, labels for selected/not checked/no plan, asset chips, edit/check/no-plan controls in legacy daily routine, fit/trim |
| T17 | Daily Market line, SPY/SET, regime, macro/Playbook, general ideas, expand/collapse, TradingView alert link, prices, event and stale/urgent warnings |
| T18 | Daily To do, group expand/collapse, Other, News, broker checked, Mine, add/edit/tick/remove, Exec and task routes, task unavailable |
| T19 | Weekend week/progress and incomplete/done, Next step, To do and close, checklist review and manual ticks for eligible items |
| T20 | Weekend Weekly Impact open/import/copy, Stock news open/reading progress/import/copy, Watch review and homework pick |
| T21 | Weekend strategy open and fold for Core, Stock and Lev, saved/default stances, select/add/remove sectors and assets, direction, Not trading, linked idea, timeframe, Big Move add/remove, notes, save/update, validation and write errors |
| T22 | Weekend idea count and route, stop review by port with toggles and missing-stop warning, change_if manual tick and link, execution goal and Journal |
| T23 | Weekend Overview and per-strategy stats, holds/room, snapshot Update, Journal and lesson count, Momentum selector and warnings |
| T24 | NG1 nudge, reopen/close/auto-dismiss, unfinished and skills reminders including Copy, evening digest using existing model |
| T25 | Backup Settings Download and automatic download, success/incomplete/failure UI, preserve incomplete/failure warnings and drop redundant automatic success banner per C12 |
| T26 | Legacy Today details, goals and routine controls through existing legacy entry points; old Today and Plan sheet hooks and action validation remain reachable |

## Rebuild review

The checks below distinguish a user-facing entry point verified in the local browser from a path retained by code inspection. The visual approval gate precedes the Today suites and the execution-level verification.

| ID | Rebuilt entry point | Verification before suites |
|---|---|---|
| T01 | Shared header and tab strip | Present in viewport captures. Tab switching, keyboard and retry still require regression. |
| T02 | Shared account switch and More menu, with New plan inside More on Today | ✓ Opened More and found New plan. Existing keyboard and Settings handlers retained. |
| T03 | Heading, Daily/Weekend selector, eligible badges and date inside Today details | ✓ Switched Daily → Weekend → Daily and saw both views. |
| T04 | Today details and the Momentum Risk link | ✓ Opened date/goal and DD/Open Risk with its original table. |
| T05 | Per-account Momentum strip | ✓ Switched Momentum account while the global account selection stayed the same. |
| T06 | Heading notice, Momentum pills, existing card warnings and guard reasons | ✓ Saw both active week-limit surfaces in the fixture. Other trigger combinations retained in the original readers. |
| T07 | Mockup action grid with engine ordering and original action hooks | Present. Broker first and current ordered rows visible. Other routing and empty fixture paths require regression. |
| T08 | Combined Check broker and original reconciliation sheet | ✓ Opened broker sheet and found bulk match. Persistent reconciliation/recheck requires regression. |
| T09 | Placed in Do now and original Ready outcome sheet | ✓ Opened Placed, found Mark placed. Placement and Undo require regression. |
| T10 | Existing Plan, Decide, placement and Journal review sheets | Present by wiring; mutations require regression. |
| T11 | Existing Fill and order routes from real row state | Present by wiring; order mutations require regression. |
| T12 | Existing position-view ticket and action routing | Present on holding rows; stop and exit mutations require regression. |
| T13 | Setup rows with Edit/Cancel routing, real Zone and In Zone — | Present by wiring; needs the Stage 1 and alert fixtures after approval. |
| T14 | Three strategy cards and strategy editor | ✓ Opened the Core strategy editor and found Save. Fold, expansion and all strategy mutation paths require regression. |
| T15 | Existing Ideas source and real card actions | Present by wiring; due and actionable fixture scenarios require regression. |
| T16 | Existing `tdFocusHtml` output from leveraged assets in the Focus slot, omitted when empty | Empty state verified by fixture capture. Populated Focus and edit paths require regression. |
| T17 | Compact Market below cards | ✓ Opened Market details. Event and TradingView states retained by the original renderers. |
| T18 | Compact To do below Market | ✓ Opened a To do group. Mine/Add and individual completion require regression. |
| T19 | Weekend hero, eight steps, Next step and To do | ✓ Opened Weekend and its To do sheet. |
| T20 | Weekly Impact and news import tools, and Watch routes | ✓ Opened tools and found Copy and Paste controls. Real per-item reads/imports require regression. |
| T21 | Strategy button opens the existing editable cards in the lower panel | ✓ Opened editor and found Save. Editing and writes require regression. |
| T22 | Review checklist, per-port stop review, change_if and Journal links | ✓ Expanded stops and found the per-port controls. Stored ticks and Journal route require regression. |
| T23 | Weekly overview next to its strategy editor | ✓ Found the Equity snapshot Update shortcut. Snapshot submission and Journal routing require regression. |
| T24 | Existing nudge, reminders and digest | Unedited routing and decision logic retained. Conditional activation requires regression. |
| T25 | Backup | Automatic success banner removed. Export and incomplete/failure paths retained by inspection. |
| T26 | Existing legacy branch and sheet entry points | Present by wiring. Legacy suites remain pending. |

## Approved deviations visible in the comparison

| Mapping decision | Visible in the rebuild |
|---|---|
| B01, D16 | The hero shows one Monday–Sunday ICT period with no week picker. The saved strategy still uses its existing internal key. |
| B02, B03, B04 | Focus uses real leveraged Focus data and disappears when empty. A Setup row can show In Zone —. Only real order options are displayed. |
| C01, C02, D01 | Account and context details, More, live nav badges, cross-account Daily content and the independent Momentum account switch. |
| C03, D05, D12 | Real risk, readiness, exposure and execution warning treatments can add visible content. |
| C04, C05, D02–D04 | Reconciled broker items, true Placed count, capped/ordered Do now, Decide and the existing timestamps and outcomes. |
| C06, D06–D11 | Production Stage 1 and alert handling, fill and position flows, real prices/stops/sizing, and the established compact Core/direction presentation. |
| C07–C09 | Market and To do below cards, expandable data/strategy details, real Ideas rows, and compact mobile cards. |
| C10, C11, D14, D15 | Real completed/unchecked states, per-strategy stop review, weekly task data and tools, To do, Next step, snapshot and weekly overview. |
| C12, D13, D17 | Real backup behaviour, no demo footer/scenario controls, and one dark primary action. |
| English copy | Production labels remain English under the owner's prior Today instruction. |

The comparison is seeded from the same local Firestore fixture and account/risk snapshot on both sides. The reference uses its original templates. Sample-only content is replaced where an equivalent fixture value exists. Its sample-only week selector, action mechanics and status formatting remain visible as reference differences. The baseline fixture shows an active week limit, Core and Stock activities, and an empty Lev order list. A second visual walkthrough used the extended fixture with additional rows. No regression suites have run.

At 1440×900, Plan, Flow, Watch, Journal and Port produced pixel-identical screenshots against `695d2e5` using the same local fixture. The Daily page measured 900 px total at that viewport, with Market ending at 794 px and To do at 842 px. Weekend also measured 900 px total. No horizontal overflow or page errors were observed in the eight captures.

## Owner refinement before screenshot approval

- The top account controls Daily Do now and Placed. Shared research and homework remain in the strategy cards and To do. Check broker still reconciles both accounts and opens from a text link.
- Momentum warnings appear in the account's risk strip. A reached cap colours the relevant number. Active streak and Lev locks use small labels. Risk opens the reason and the existing risk table. The Weekend incomplete count is grey.
- Row disclosures preserve time guidance, position context, account markers, entry distance, technical/RS context and homework gating. The strategy disclosure preserves routine risk room and strategy notes/context. Market and To do stay as thin separate lines below the cards.
- The standard visual fixture makes both AAPL and GOOGL Core/Compounder holdings with incomplete homework. AAPL has Entry 200, Last 205, SL 195 and initial risk 10. GOOGL has Entry 270, Last 262, SL 250 and initial risk 20. Their distances from the stop are 1.0R and 0.6R, both outside the engine's near-stop range. The production Momentum trim requires a Momentum holding and a reached target. The reference mock can display Sell ⅓ using its fixed list position even when the fixture puts a Core row there.
