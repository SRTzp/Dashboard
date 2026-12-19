# Port mockup mapping

Source is Trading-V4.9.html and engine map 06. The latest owner decision supersedes the earlier layout exceptions.

| Tag | Element | Source or handler | Decision |
| --- | --- | --- | --- |
| A | Equity/holdings/exposure/FX strip, holdings, Momentum risk | lr5cRender, mixCombinedHoldings, re1PortBlock, mpRules | Use source typography and actual account amounts. |
| B | Demo cash estimates | No equivalent in the mockup fixture | Use confirmed values only. |
| C | Legacy charts, pools and risk appendix | mixPieBlock, renderPortfolioMix, bdPortRiskRender | Park appendix and keep the underlying readers. |
| D | Demo assigns exposure from sample cost and product constants | snapshotBasis, posView, in1PortTHB | Keep existing account and contract definitions. |
