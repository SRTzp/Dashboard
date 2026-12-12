# TG1 · Evening summary to Discord (via the TVA1 relay) (LOCKED)

SRTp 11 Dec 2026. Branch `claude/tg1` from fresh origin/main. **No dashboard layout change.** Goal: know what is left even without opening the app.

## How
1. **Dashboard writes a digest** every time Today renders (and on Mark placed / Filled / Check broker / close): `users/{uid}/digest/today` = `{at, date, items:[{kind, sym, acct, text}], counts:{notPlaced, ordersWaiting, nearStop, tpHit, decide, brokerUnchecked}}` — built from the **same functions as Do now / NG1** (no new logic). Firestore rule: owner read/write on `digest`.
2. **Relay (`tools/tva1-relay.gs`) gets a time trigger** `eveningDigest()` (Apps Script → Triggers → time-driven, daily 20:00–21:00 Bangkok; setup step added to `docs/TVA1-setup.md`). It reads `digest/today` with the owner OAuth token and posts to `DISCORD_URL` (or `DIGEST_URL` if set, so it can go to another channel).
3. Message (plain, one line per item, max 6 + `+n`):
   ```
   📋 Thu 11 Dec · 20:30
   • 2 plans not placed — TCAP.BK, ANET
   • 1 order waiting 2 d — BTC (FAM)
   • 1 near stop — NVDA 110 (0.3R)
   • Check broker not done today
   (as of 18:42 — open the app to refresh)
   ```
   Nothing due → `✅ All clear · Thu 11 Dec`. Digest older than 24 h → first line `⚠ Dashboard not opened since <date> — numbers may be old`.
4. Weekend (Sat/Sun): no message. Setting in Display (⋯ › Display): `Evening summary  On / Off` (stored in `digest/settings.enabled`, relay respects it).

## Tests — `phaseTG1`
- Digest written with correct counts for fixtures (same items as Do now / NG1); updates after Mark placed / Filled / broker check.
- Relay unit (mock UrlFetch + Firestore read): message format, all-clear, stale warning, disabled → no post, weekend → no post, `DIGEST_URL` used when set.
- Layout unchanged (Today screenshot diff = 0).

When the FULL regression + hooks are green, push and give me the PR link. If anything fails or needs a decision, stop and ask me. Run suites one at a time.
