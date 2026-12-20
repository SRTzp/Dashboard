# Flow mockup mapping

Source is Trading-V4.9.html and engine map 03. The latest owner decision supersedes the earlier layout exceptions.

| Tag | Element | Source or handler | Decision |
| --- | --- | --- | --- |
| A | Market summary, RRG, Weekly Impact, Industry focus and tools | renderFundflow, bdFlowTopRender, rrgSetTf, rs2Sheet | Keep the real market regime, RRG point, scheduled events and filters. |
| B | Fixed sample signals and dates | No production source for sample rows | Use actual dates and unavailable state. |
| C | Context ribbon, inline tools and repeated mobile calendar/quarter rows | nt1FlowRender, lr4CalTab, lr4CalSheet | Park repeated UI. Retain handlers and keep mockup tools reachable. |
| D | RRG point and symbol are demo-authored | rrgCompute, rs2Load | Render real point/sector boundaries and current watch records. |
