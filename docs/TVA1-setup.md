# TVA1 setup — TradingView alerts → Discord + dashboard

1. script.google.com → New project (signed in as the Firebase project owner) → name it `tva1-relay`.
2. Paste all of `tools/tva1-relay.gs` into `Code.gs`.
3. Project Settings → tick "Show appsscript.json", then add to it: `"oauthScopes": ["https://www.googleapis.com/auth/datastore","https://www.googleapis.com/auth/script.external_request"]`.
4. Project Settings → Script Properties → add `KEY` (long random secret), `DISCORD_URL` (existing Discord webhook), `UID` (your Firebase auth uid).
5. Deploy → New deployment → Web app → Execute as **Me**, Who has access **Anyone** → Deploy → authorise the scopes.
6. Copy the Web app URL (`…/exec`).
7. In each TradingView alert: Notifications → Webhook URL = that URL. Message:
   `{"sym":"XAUUSD","side":"long","price":{{close}},"tf":"{{interval}}","key":"<your KEY>"}`
   (optional `"msg":"…"` replaces the Discord text).
8. Test: editor → run `testRelay` → expect a Discord line `XAUUSD long 2,351.20 (1H)` and a new doc in Firestore `users/<uid>/tvAlerts`.
9. Deploy the Firestore rule below (Firebase console → Firestore → Rules).
10. **TG1 evening summary** (optional): Script Properties → add `DIGEST_URL` only if the summary should go to another Discord channel than the alerts (otherwise `DISCORD_URL` is used). Run `installDigestTrigger` once from the editor (or Triggers → Add trigger → `eveningDigest` → Time-driven → Day timer → 8pm to 9pm; time zone Asia/Bangkok) and authorise. Test: run `eveningDigest` — Mon–Fri it posts, Sat/Sun it does nothing. Switch it off in the app: ⋯ › Display › Evening summary › Off.
11. After editing the script: Deploy → Manage deployments → edit → New version (the URL stays).

Note: the web app returns HTTP 200 always; a wrong key shows `{"status":403}` in the body, with no Discord post and no write.

## Firestore rule (inside `match /databases/{db}/documents`)
```
match /users/{uid}/tvAlerts/{id} {
  allow read: if request.auth != null && request.auth.uid == uid;
  allow update: if request.auth != null && request.auth.uid == uid
    && request.resource.data.diff(resource.data).affectedKeys().hasOnly(['usedBy']);
  allow create, delete: if false;   // relay writes with the owner's OAuth token, which bypasses rules
}
```
The `update` clause lets the dashboard stamp `usedBy` so an alert is never applied twice.

## Firestore rule for TG1 (the dashboard writes the digest and the on/off setting)
```
match /users/{uid}/digest/{doc} {
  allow read, write: if request.auth != null && request.auth.uid == uid;
}
```
Without it the app works as before; the digest is simply not saved (one console warning) and the relay finds nothing to read. The relay itself reads with the owner OAuth token (rules do not apply to it). **Not deployed by the code change — add it in the Firebase console and Publish.**

## MP3 — alerts for stocks as well as Lev assets
The dashboard now matches a `tvAlerts` row to **any open Stage 1 plan** (Momentum · Stock or Momentum · Lev) by **symbol + side**:
- the symbol is compared after dropping an exchange prefix (`NASDAQ:ANET` → `ANET`) and ignoring case (`anet` = `ANET`); Lev assets keep their existing names (`XAUUSD`, `BTCUSDT`, `BRENT`, `S50…`);
- stock plans are long-only, so only `long` / `buy` alerts match them;
- an alert from before the plan's setup was saved never matches; one alert hits each plan once (`usedBy` is stamped as before).
**The relay does not change** — in TradingView set the alert on the **1H pullback** with the same message format, e.g. `{"sym":"{{exchange}}:{{ticker}}","side":"long","price":{{close}},"tf":"{{interval}}","key":"<your KEY>"}`. A stock needs no entry in any list: having a Stage 1 plan for the ticker is enough.
When the alert matches, the plan's row turns into **Alert hit ›**, which opens Stage 2 (Entry + SL; TP1 / TP2 are added from Settings › Momentum risk › *TP (R, ½ each)*).
