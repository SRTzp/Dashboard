# Trading Dashboard · 27 Dec 2026

## Start here

- Worktree `/Users/peach/Documents/ChatGPT/Trading Dashboard/Dashboard-Visual-Repair`
- Branch `codex/restore-dec23-layout`
- Approved baseline for future changes is the Dec 27 merge into `main`, identified locally by `dashboard-baseline-2026-12-27`. The tested application checkpoint is `c9faa5e`. Keep this filename as the stable resume entry point.
- Check `git status --short --branch`, `git rev-parse --short HEAD` and `git merge-base --is-ancestor dashboard-baseline-2026-12-27 HEAD` before editing. Continue from this baseline or its latest local descendant. Preserve subsequent work. Leave generated screenshots and untracked comparison mockups alone.
- Future work stays local by default. No redesign, push or merge without owner approval. Preserve the approved UI, stored data, risk rules, account separation and trading workflows. Keep replies short in English.

## Approved scope

- Today, Flow, Watch, Journal and Port are approved. Keyboard shortcuts 1–5. P opens the Order Panel. There is no separate Plan page.
- Today shows action items and pinned setups in Do now. Focus allows two setups per account and syncs across devices. Keep broker checks and Momentum Risk scoped by account. Keep weekly Snapshot handling and equity safeguards. What Changed should avoid duplicating Do now.
- Flow keeps Market Mood. Legacy Regime details use the flow.regimeDetails restore flag. RRG Quick Scan shows 10 groups and five points for Daily and Weekly, with all 23 available on expansion. Preserve cache warnings and phone scrolling.
- Watch includes My Ideas tracking and review, AI Generated, Momentum Stock, Core and Screen. Keep saved idea rays, chart history for moving averages, six-month Momentum and Screen views and one-year Core. Volume Profile and POC are estimates. Never fabricate missing market values.
- Watch to Plan includes autofill, risk checks and per-account duplicate detection. Preserve editable Auto Position and Quick Copy. Pending Limit and Stop copy Entry, Market copies SL. Keep manual copy including TP1 and TP2.
- Journal and Port stay at the agreed base scope pending real use. Preserve off-plan warnings, review and FX handling, Futures multipliers and Main/Family isolation. Defer enhancements until requested.

## Local checkpoint · 26 Dec 2026

- Today and Flow show Risk-off indicators and consistent sizing colors. Today keeps half risk inline and explains new Leaders using RS and distance from the high.
- Screen uses six-month line charts for Quick and Detail, with loading and short-history handling. Business Snapshot checks ticker identity and shows available quarterly metrics. Keep missing data explicit.
- Journal and Port share futures contract values and currency handling. Entry fees apply once on scale-outs. New exits reopen reviews.
- The latest five fixes guard repeated or stale confirmations, show combined linked exits, enforce lot steps, validate exit dates and keep EMA values out of Volume Profile price bounds.

## Frozen local checkpoint · 26 Dec 2026

- Based on a788508. Added stale-form guards for exits, entries, stops, edit, cancel, restore and delete. Satellite stops follow the position account, retain tighter stops and check updated prices.
- Account saves compare trade and deleted-trade data in a Firestore transaction. Conflicts keep unsaved changes in memory. Use Review, verify the backup downloaded and compare local edits with server data before re-entering them. Keep the page open until saved or backed up. Separate plan/log documents and non-trade fields are outside this conflict check.
- 41/41 offline suites passed including 100 simulated two-client cases. Owner reported passing browser checks at 1440, 390 and 430 px for layout, position changes and sync warning. Production Firestore was not used for verification.
- 27 Dec 2026 · Full regression passed on `c9faa5e` (166/166, exit 0). Verified the recorded commit, 150 passing runner results and 16 additional Node logs in `regression.8TG8wZ` against the owner’s combined result. The 100 simulated sync cases are included in the Node results.
- 27 Dec 2026 · Physical iPhone and Mac passed all five isolated sync checks using the checkpoint save code and a local Firestore emulator. The Mac log confirmed the exit, phone stop change, rejection of the stale edit and unchanged Family data. Synthetic Main finished at 3 shares with stop 95. This exercise covered the sync path only.

## Previous verification · 26 Dec 2026

- Before the latest five fixes, 166/166 passed (150/150 in 5,790 seconds in `regression.mkPQUX` plus 16 Node suites).
- After the fixes, 41/41 offline suites passed. Owner ran `python3 tests/risk_screen_layout.py` successfully at 1440, 390 and 430px in desktop and mobile browser layouts.
- The nine-suite targeted run returned exit 1. LR5a passed 154/154. CL2 failed at 390 and 1440 because it expected exactly half of an odd number of XAUUSD lot steps. Corrected the test to verify both legs and total quantity (0.35 → 0.17 sold, 0.18 left). Trading logic unchanged in that correction. Offline Journal checks passed and the owner confirmed the CL2 rerun passed 56/56. The other seven individual summaries were not supplied.
- Continue one issue at a time with focused tests and local checkpoints. Reserve one full regression for when changes are complete before merge. This checkpoint has not had a post-fix full run. Push and merge require separate owner approval.

## Verification · 25 Dec 2026

- 166/166 suites passed with zero failures. Full regression 150/150 in 5,685 seconds plus 16 separately executed Node suites. The earlier 14 failures passed targeted reruns and the full run. Count them once.
- Full run folder was regression.oW1Fpc in the Mac temporary directory. Temporary logs may expire. Browser checks use mock data and phone/desktop layouts. They do not certify live broker execution or all physical-device behavior.
- For isolated preview run `python3 tests/preview_dashboard.py` and open http://127.0.0.1:18942/phone or http://127.0.0.1:18942/mac.
- For future changes check both layouts, calculations, account isolation and human-error cases. Run targeted suites first. Keep assertions intact. Run the complete set before release.

From the worktree root in Mac Terminal, run the full suite and every additional CJS test once.

```bash
caffeinate -i bash -c '
export JOBS=2
rc=0
bash tests/run_regression.sh || rc=1
for f in tests/*.cjs; do
  grep -Fq "$f" tests/run_regression.sh && continue
  if node "$f"; then echo "PASS $f"; else echo "FAIL $f"; rc=1; fi
done
echo "DONE · exit $rc"
exit "$rc"
'
```
