# Plan mockup mapping

Source is Trading-V4.9.html and engine map 02. The latest owner decision supersedes the earlier layout exceptions.

| Tag | Element | Source or handler | Decision |
| --- | --- | --- | --- |
| A | Strategy filter, Setup/Orders/Holding lanes, status controls and New plan | bdRender, bdBoardHtml, bdSetChip, bdSetSeg, goPlanTop | Map source labels, card values and existing actions. |
| B | Demo In Zone and demo full-fill switch | No equivalent; sx2Edit and fill sheets | Use real alert state and existing fill UI. |
| C | Account/portfolio panels and detailed risk shortcuts | lfPlanChrome, mpHeaderHtml | Park the secondary views and keep engine placement guards. |
| D | Order lane combines statuses; phone has separate status buttons | BD_SEGS, bdSetSeg | Keep both order states and separate phone controls. |
