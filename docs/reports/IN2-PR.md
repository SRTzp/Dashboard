# IN2 · Equity snapshot split stays editable mid-week

**Problem:** after the week's snapshot was confirmed, `in1SplitHtml` made the Core/Sat/Cash inputs read-only (`due` false), so a split could not be added until the next snapshot.

**Change** (Equity snapshot sheet, confirmed snapshot row)
- Total stays read-only. The 3 split inputs are editable at any time and show the saved split.
- New **Save split** button (disabled until a valid edit). Same ±฿1 check against that snapshot's Total; off → amber "Split = ฿x, Total = ฿y" and the button stays disabled.
- Saving (`in2SplitSave`) updates **only `snapshot.split`** of the latest confirmed snapshot: no new snapshot, no equity / date / fx change, no `riskEvents` entry. Then Settings › Equity split line refreshes at once and "≈" disappears for that account.
- Due (unconfirmed) rows are unchanged: the split is saved together with Confirm.

**Not done / note:** clearing a split is not offered (Save split needs at least one filled box).

## Tests
`phaseIN2` (32 checks, 1440 + 390): inputs editable / Total read-only on a confirmed snapshot · bad sum → warning + disabled (and a forced save writes nothing) · ±฿1 tolerance · saved on the same snapshot · nothing else changed (snapshot count, Total, risk events, risk budget and room numbers) · ≈ gone for that account only · Settings split line · reopen shows the saved split and it can be replaced · no overflow at 390, Save split ≥ 44 px.
Run: fast checks (hooks PASS, `sync_re1` ok, aw1 113/0) + `phaseIN1` 45/45 + `hf9` 20/20 + `rk2` 49/0 + `phaseIN2` 32/32. Not the FULL regression (as agreed).

🤖 Generated with [Claude Code](https://claude.com/claude-code)
