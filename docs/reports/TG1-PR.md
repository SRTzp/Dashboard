# TG1 · Evening summary to Discord (via the TVA1 relay)

No dashboard layout change (Today is pixel/DOM-identical with and without the writer; the only UI is one row in ⋯ › Display).

## What it does
1. **Digest** — every time Today renders (any tab; debounced 0.7 s) the app builds `{at, date, items:[{kind, sym, acct, text}], counts:{notPlaced, ordersWaiting, nearStop, tpHit, decide, brokerUnchecked}}` from the same functions as Do now / NG1 (`td6bItems` · `td6cAct` · `ng1Reason` · `ex2Decision` · `ex2BcTodo`) and writes `users/{uid}/digest/today`. Only when something changed, otherwise at most one `at` refresh per 15 min. Mark placed / Filled / Check broker / close all end in a Today render, so they update it.
2. **Relay** — `tools/tva1-relay.gs` gets `eveningDigest()` (daily trigger 20:00–21:00 Bangkok, `installDigestTrigger()` creates it): reads `digest/settings` + `digest/today` with the owner OAuth token, posts to `DIGEST_URL` (else `DISCORD_URL`). Plain text, one line per kind (max 6 + `+n`), `✅ All clear · Thu 11 Dec`, stale (> 24 h) → first line `⚠ Dashboard not opened since <date> — numbers may be old`. Sat/Sun: nothing, nothing read.
3. **Display › Evening summary On / Off** → `digest/settings.enabled` (the relay respects it).

## For you to do (not done by this PR)
- **Add the Firestore rule** (Firebase console → Rules → Publish) — also in `docs/TVA1-setup.md`:
  `match /users/{uid}/digest/{doc} { allow read, write: if request.auth != null && request.auth.uid == uid; }`
  Until then the app works as before: the digest write is refused once (one console warning, nothing on screen) and the relay finds nothing.
- Paste the new `tva1-relay.gs` into Apps Script, add the optional `DIGEST_URL`, run `installDigestTrigger` once (setup step 10).

## Decisions (no stop needed)
- Digest categories: `decide` = Do now rows with the Decide action; `notPlaced` = ready Planned rows (Place ›); `ordersWaiting` = stale Ordered rows (Filled? ›); `nearStop` = Near stop; `tpHit` = TP1/TP2/mark-reached rows; `brokerUnchecked` = accounts' rows not ticked. In the message `decide` and `notPlaced` share the line "n plans not placed".
- Automated browsers skip the writer unless `localStorage dash.digestTest = '1'` (same convention as NG1's `dash.nudgeTest`): the test mock re-fires every listener on any write, which undid in-place fixture edits of older suites (ng1/ex2…).
- Branch is stacked on `claude/wk2` (not on main) as agreed for batch 2.

## Tests
`phaseTG1` (48): digest fields/counts vs NG1 items, updates after Mark placed and Check broker, near-stop row counted, Display On/Off ↔ `digest/settings`, layout unchanged, write refused (rule missing) → no error; relay unit tests `tests/tg1_relay_test.js` (node, mock UrlFetch + Firestore): format, all-clear, stale, disabled, weekend, `DIGEST_URL`, error paths.

## Regression
Batch 2 (WK2 → TG1) FULL run on this tip, JOBS=1: **132/132 ok · 0 failing** (8282 s), hooks superset PASS, sync_re1 ok, aw1 113/0. Includes `phaseWK2` and `phaseTG1`.
