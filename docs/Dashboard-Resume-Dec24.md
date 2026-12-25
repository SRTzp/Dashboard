# Trading Dashboard · 25 Dec 2026

## Start here

- Worktree `/Users/peach/Documents/ChatGPT/Trading Dashboard/Dashboard-Visual-Repair`
- Branch `codex/restore-dec23-layout`
- Approved local baseline tag `dashboard-baseline-2026-12-25` supersedes `1e9ad01`. Keep this filename as the stable resume entry point.
- Check `git status --short --branch`, `git rev-parse --short HEAD` and `git merge-base --is-ancestor dashboard-baseline-2026-12-25 HEAD` before editing. Continue from this baseline or its latest local descendant. Preserve subsequent work. Leave generated screenshots and untracked comparison mockups alone.
- Local only. No redesign, push or merge without owner approval. Preserve the approved UI, stored data, risk rules, account separation and trading workflows. Keep replies short in English.

## Approved scope

- Today, Flow, Watch, Journal and Port are approved. Keyboard shortcuts 1–5. P opens the Order Panel. There is no separate Plan page.
- Today shows action items and pinned setups in Do now. Focus allows two setups per account and syncs across devices. Keep broker checks and Momentum Risk scoped by account. Keep weekly Snapshot handling and equity safeguards. What Changed should avoid duplicating Do now.
- Flow keeps Market Mood. Legacy Regime details use the flow.regimeDetails restore flag. RRG Quick Scan shows 10 groups and five points for Daily and Weekly, with all 23 available on expansion. Preserve cache warnings and phone scrolling.
- Watch includes My Ideas tracking and review, AI Generated, Momentum Stock, Core and Screen. Keep saved idea rays, chart history for moving averages, six-month Momentum and Screen views and one-year Core. Volume Profile and POC are estimates. Never fabricate missing market values.
- Watch to Plan includes autofill, risk checks and per-account duplicate detection. Preserve editable Auto Position and Quick Copy. Pending Limit and Stop copy Entry, Market copies SL. Keep manual copy including TP1 and TP2.
- Journal and Port stay at the agreed base scope pending real use. Preserve off-plan warnings, review and FX handling, Futures multipliers and Main/Family isolation. Defer enhancements until requested.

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
