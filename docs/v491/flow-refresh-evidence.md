# Flow legacy data · 20 Dec 2026

## Scope

HF6 uses Chromium, mock Firebase and synthetic market bars. No live account was read or changed. The old isolated migration check only proved conversion. Its intermittent null alone does not identify what replaced the fixture. The new part_refresh test loads a document containing legacy rows, inspects the persisted home book and launches fresh browsers using that saved document, without injecting chart rows on reopen.

## Results

| Case | Observation |
| --- | --- |
| Initial load | Two daily series (XLK and XLE) and one weekly series (XLK) retained all four coordinate pairs per series. Each nested tail became eight flat numbers. |
| Background attempt without a job | Saved rows matched converted rows exactly. A new browser loaded both daily rows and the weekly row unchanged. |
| Forced refresh without a key, before fix | The reproducible failure returned zero daily and zero weekly rows. The no-key branch replaced the entire cache with an error object. |
| Forced refresh without a key, after fix | The error remains visible to the app as nokey. Both daily rows, the weekly row and their original timestamp survived save. A new browser retained all three series. |
| Valid background job | rrgAutoOnce completed with source job. Both timeframes contained 23 recalculated rows each, five points per row. All non-rrg Flow fields compared equal, including the breadth and QE notes, log, timeframe and display preferences. |
| Cold reopen after successful job | Both arrays exactly matched the saved job result. User fields matched the original loaded state and the chart rendered polylines. |

The job intentionally recalculates the latest rotation chart from market bars. It replaces derived rows and does not archive earlier chart snapshots. A missing key supplies no replacement data, so rrgRefreshTd now preserves the last good cache and its timestamp. This test covers the stated fixtures and does not establish the history of any live account.
