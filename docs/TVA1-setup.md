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
10. After editing the script: Deploy → Manage deployments → edit → New version (the URL stays).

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
