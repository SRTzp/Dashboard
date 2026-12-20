# Plan mockup mapping

Source is Trading-V4.9.html and engine map 02. The latest owner decision supersedes the earlier layout exceptions.

| Tag | Element | Source or handler | Decision |
| --- | --- | --- | --- |
| A | Strategy filter, Setup/Orders/Holding lanes, status controls and New plan | bdRender, bdBoardHtml, bdSetChip, bdSetSeg, goPlanTop | Map source labels, card values and existing actions. |
| B | Demo In Zone and demo full-fill switch | No equivalent; sx2Edit and fill sheets | Use real alert state and existing fill UI. |
| C | Account/portfolio panels and detailed risk shortcuts | lfPlanChrome, mpHeaderHtml | Park the secondary views and keep engine placement guards. |
| D | Order lane combines statuses; phone has separate status buttons | BD_SEGS, bdSetSeg | Keep both order states and separate phone controls. |

## Job 6 workflow review (no business logic changes)

- Stage 1 uses the existing direction/zone and alert flow. The current form also requires trend plus a structure action; it is not direction/zone alone.
- In Zone invokes the original alert handler, which opens the Stage 2 price sheet. Existing stock Stage 2 writes entry/SL/targets and opens the Place sheet; Lev records via the existing Mark placed route. The execution checklist is not a mandatory independent reversal/pivot-breakout gate; stock does not show that checklist. This differs from a strict requirement for a separately confirmed Stage 2 reversal/pivot. Owner decision required before engine/workflow changes.
- Complete plans remain eligible for Place without a stored Ready flag; the Ready text is a display state. Ordered and holding classification, broker fill confirmation and Port position creation are untouched.
- Existing full risk figures, homework size reason and secondary card context remain available via existing restore flags. Setup tags/account/age and waiting title are now restorable through plan.setupContext. See parked records.
