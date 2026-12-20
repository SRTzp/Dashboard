# Parked features

Restore with `v491Parking.set("flag", true)` in the browser console. Set it to `false` to park it again. Change tabs or refresh to redraw alternate layouts after toggling their flags. Flags are local to the browser. Job 7 reinstated Market and To do permanently (former rows 6–7).

| # | Page | Feature | What it did | Where it was | Flag to restore | Risk if hidden | Bring back |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Today Daily | Order deadline | Showed order timing guidance | Do now row disclosure | today.orderDeadline | Timing guidance is no longer visible here. |  |
| 2 | Today Daily | Family pending count | Showed the separate account pending count | Top account switch | nav.pendingCount | Switch account to view its active orders. |  |
| 3 | Today Daily | Heading context | Showed date, open risk and goal | Today details | today.headingContext | Use the original account and risk views. |  |
| 4 | Today Daily | Position details | Showed timestamp, account, target and proximity | Position details disclosure | today.positionDetails | Position management still opens from the row. |  |
| 5 | Today Daily | Strategy context | Showed notes, risk room and strategy metadata | Strategy heading disclosure | today.strategyContext | Edit still opens the existing strategy sheet. |  |
| 8 | Today Daily | Heading notices | Showed review, regime and limit shortcuts | Below Today heading | today.notices | Blocked Place must still explain its reason. |  |
| 9 | Today Weekend | Weekly progress bar | Showed visual weekly completion progress | Weekend hero | weekend.progress | The completion count is still displayed. |  |
| 10 | Today Weekend | To do shortcut | Opened the existing to-do sheet | Weekend hero | weekend.todo | Direct task checklist remains available. |  |
| 11 | Today Weekend | Next step | Opened the next unfinished step | Under checklist | weekend.nextStep | Open a step directly in the checklist. |  |
| 12 | Today Weekend | Risk counters | Showed Momentum usage and caps | Under checklist | weekend.risk | Active pause and Lev-lock signals stay visible. |  |
| 13 | Today Weekend | Strategy panel shortcut | Opened the original strategy editor inline | Under checklist | weekend.strategyShortcut | Use Strategy in the hero. |  |
| 14 | Today Weekend | Market context | Showed the market and macro context | Under checklist | weekend.market | Open Flow to see the market context. |  |
| 15 | Plan | Legacy position panels | Showed secondary account, portfolio and position views | Below the board | plan.legacyPanels | Use the board and original drawers. |  |
| 16 | Plan | Risk strip | Showed the full risk/account breakdown | Below the board | plan.riskDetails | Mockup counters and action-time guards remain. |  |
| 17 | Flow | Inline tools drawer | Exposed import, source and update tools | Below the RRG | flow.inlineTools | Use the header tools action. |  |
| 18 | Flow | Calendar/quarter utility rows | Repeated the calendar and macro access on mobile | After the Flow board | flow.calendarRows | Weekly Impact and Playbook stay accessible from their mockup slots. |  |
| 19 | Flow | Context ribbon | Summarized candidate and idea context | Above the Flow board | flow.contextRibbon | Use the underlying research and macro views. |  |
| 20 | Watch | Inline legend | Explained status and watch tags | Above the list | watch.legend | Tags lose their inline key. |  |
| 21 | Watch | Splitter handle | Resized list and details | Between list and details | watch.splitter | Layout follows the viewport defaults. |  |
| 22 | Journal | Legacy details drawer | Displayed account summaries and advanced panels | Below the journal | journal.legacyDetails | Advanced summary and past logging controls are off the default view. |  |
| 23 | Port | More drawer | Exposed legacy charts, pools and risk detail | Below holdings | port.legacyDetails | Use the mockup holdings and risk actions. |  |
| 24 | Today Daily | Half-risk notice | Showed a ½-risk pill | Momentum strip | today.halfRisk | The authorized sizing reason remains in Place. |  |
| 25 | All | Tab counters | Showed additional shortcut badges | Shared navigation | today.navBadges | Open the tab to see actual items. |  |
| 26 | Plan | Card context | Showed proximity, portfolio tags, edit/cancel commands and extra risk figures | Top and middle of plan cards | plan.cardContext | Use the real card drawer to inspect or edit. |  |
| 27 | Plan | Card size reduction | Reported the reduced quantity reason inline | Plan card | plan.cardSizeReason | The existing Place sheet still shows the reason. |  |
| 28 | Flow | Rotation details | Showed speed and sector breakdown | Below RRG | flow.rotationDetails | The chart still exposes its underlying markers. |  |
| 29 | Watch | Keyboard hint | Showed left/right shortcut glyphs | Ideas list header | watch.keyboardHint | The shortcut remains available. |  |
| 30 | Journal | Extra filters and history action | Offered strategy filter and history tools | Journal header | journal.extraFilters | Restore for specialized filtering. |  |
| 31 | Journal | Inline Not taken shortcut | Repeated Not taken entry and list | Under the journal table | journal.inlineNotTaken | Use the mockup tab. |  |
| 32 | Journal | Inline trade review | Showed the expanded editor at the side | Right column | journal.inlineReview | Open the trade row to review it. |  |
| 33 | Port | Account note | Explained read-only combined scope | Port header and footer | port.accountNote | Combined scope remains read-only. |  |
| 34 | Port | Futures leverage card | Displayed futures-specific detail | Below or beside holdings | port.futures | Restore to inspect leverage details. |  |
| 35 | Today Weekend | Checklist tools | Showed per-task notes and import shortcuts | Weekend rows | weekend.rowTools | Open the original Weekly Impact or news destination for import. |  |
| 36 | Today Weekend | Checklist tick column | Manually completed available steps | Weekend rows | weekend.taskTicks | Manual ticks can be restored. Automatic progress still uses the engine. |  |
| 37 | Flow | Shared caption | Showed an account scope hint | Flow header | flow.sharedCaption | Market content remains shared. |  |
| 38 | Flow | Calendar header controls | Displayed inline calendar/quarter tabs | Weekly Impact card | flow.calendarHeader | Use ICT and Playbook in the approved layout. |  |
| 39 | Flow | Inline calendar grid | Displayed the Monday–Friday grid | Weekly Impact card | flow.inlineCalendar | Open ICT to see the complete calendar. |  |
| 40 | Flow | Detailed glance cards | Displayed extra market and upcoming-event summaries | Market tape | flow.legacyGlance | The live tape and agenda still show current data. |  |
| 41 | Flow | Asset tiles | Displayed expanded reasoning by asset | Below chart and agenda | flow.assetTiles | Restore for the full per-asset panels. |  |
| 42 | Journal | Trade table | Displayed tabular close details | Closed trades | journal.tradeTable | Select the trade row to open its review. |  |
| 43 | Port | Holdings table | Displayed the account-level tabular holdings breakdown | Holdings | port.holdingsTable | Restore to inspect individual book columns. |  |
| 44 | Watch | Original My ideas rows | Showed thumbnails and scenario and status lines | My ideas list | watch.ideaRowDetails | The snapshot link remains in the idea detail. |  |
| 45 | Journal | Detailed KPI cards | Showed additional review and history counts | Execution sidebar | journal.kpis | Net results and execution overview remain visible. |  |
| 46 | Port | At-cost value total | Showed accounts’ at-cost totals | First summary tile | port.totalValue | Confirmed week equity appears instead. |  |
| 47 | Flow | Mobile macro tape shortcut | Provided direct macro navigation from the tape | Mobile Flow tape | flow.mobileMacro | Macro still opens from Flow tools. |  |
| 48 | Journal and Port | Extra account scope shortcut | Showed both individual accounts in the local scope switch | Journal and Port header | nav.extraScope | Switch the global account or restore the local shortcut. |  |
| 49 | Watch | My ideas search | Searched titles and notes | Ideas filter row | watch.ideaSearch | Restore to search saved ideas. |  |
| 50 | Watch | Empty scenario label | Showed No scenario yet | My ideas scenario panel | watch.emptyScenario | Ideas with no scenarios still show their review actions. |  |
| 51 | Watch | Add scenario shortcut | Opened the existing scenario editor directly | My ideas scenario panel | watch.addScenario | Open Edit to add a scenario. |  |
| 52 | Watch | Inline idea chart layout | Showed the snapshot preview with its zoom controls and the original detail header | My ideas detail | watch.inlineIdeaChart | The snapshot link and Edit menu remain in the default detail. |  |
| 53 | Watch | Invalidate title badge | Showed the pending invalidate review badge beside the idea bias | My ideas detail header | watch.ideaReviewBadge | The checklist and its review actions remain visible. |  |
| 54 | Flow | Mobile rotation summary | Listed the leading, improving, and lagging groups beneath the chart | Flow RRG footer | flow.mobileRotation | The chart and all-groups action remain visible. |  |
| 55 | Flow | RRG data provenance caption | Displayed the most recent close and price-job source | Flow RRG header | flow.rrgProvenance | Unavailability and loading warnings stay visible. |  |
| 56 | Watch | Core keyboard hint | Showed the arrow and Enter shortcuts | Core list footer | watch.coreKeyboardHint | Keyboard navigation and Enter to open Homework remain active. |  |
| 57 | Watch | Scrollable Core toolbar | Put strategy tabs and stock actions in one sideways scroller | Core phone header | watch.coreToolbarScroll | Strategy tabs and stock actions are visible on separate lines. |  |
| 58 | Watch | Inline Watch toolbar | Put the strategy tabs beside the title and action controls | Momentum Stock, Core and Screen header | watch.inlineToolbar | The strategy tabs sit under the title row by default. |  |
| 59 | Watch | AI research workbench | Showed theme and trade filters, evidence status, research tabs, value chain, editing and action menus | AI generated list and selected idea | watch.aiWorkbench | Homework still opens the workbench from the mockup card. |  |
| 60 | Watch | Wide stock table and original research panes | Showed sortable status, entry, RS, earnings, Homework and next-check columns with the original compact details, Clean up, legends and archive controls | Momentum Stock and Core | watch.stockTable | The mockup list, research card and existing Homework, archive and Plan actions are available. |  |
| 61 | Watch | Screen workbench | Showed industry mode, advanced filters, bulk selection and actions, expanded metrics and old detail controls | Screen toolbar, table and detail | watch.screenWorkbench | Presets, sortable metric headers, live Screen results, search and adding to Watch remain available. |  |
| 62 | Watch | Built on row | Showed the linked source idea in a standalone disclosure | My ideas detail below review actions | watch.ideaBuiltOnRow | The existing Edit menu retains Built on. |  |
| 63 | Watch | Idea zoom and plan trail | Showed image zoom and linked plan history in an extra disclosure | My ideas detail below review actions | watch.ideaExtraDetails | The chart link and scenario safety actions remain visible. |  |
| 64 | Watch | Previous phone idea sheet | Used the custom Watch bottom sheet and backdrop before the mockup dialog | My ideas phone detail | watch.myIdeaSheet | The reference dialog uses the same idea record and actions. |  |
| 65 | Watch | TradingView alert setup controls | Showed copy invalidation, alert setup and Undo actions | My ideas Scenarios panel | watch.ideaTradingViewTools | Individual scenario links remain available. |  |
| 66 | Watch | Manual scenario marks | Allowed marking a scenario reached or marking the idea wrong by hand | My ideas Scenarios panel | watch.ideaManualMark | Automatic status signals and the review date gate remain active. |  |
| 67 | Plan | Setup card context | Shows waiting group title, strategy badge, account, age and setup tags | Setup lane | plan.setupContext | Restore for full alert context; Zone, direction and alert/edit/more actions stay available. |  |
| 68 | Today Daily | Original compact layout | Restores the original folded cards, short rows, risk strip, headline and Do now presentation | Today Daily | today.compactLayout | Default mockup cards and daily actions remain available; Focus is in the default view. |  |
| 69 | Today Weekend | Original port panels | Restores the per-port weekend panels and risk header for review | Below checklist | weekend.portLayout | Strategy pill and checklist keep the existing destinations available. |  |
| 70 | Journal | Native phone period picker | Switches the Journal period using the original select | Phone Journal header | journal.nativePeriod | Default period menu retains all four periods. | Enable the flag and reopen Journal. |
| 71 | Today Daily | Startup nudge | Repeated due actions at startup and resume | Overlay | today.nudge | Review Do now for pending actions. | Enable the flag and reopen Today. |
| 72 | Today and Plan | Original order controls | Alert hit and decide flow for legacy setups | Momentum plans and order sheets | orders.legacy | Manual Zone and Signal or Pivot replace the alert action. | Enable the flag and reload for compatibility checks. |
