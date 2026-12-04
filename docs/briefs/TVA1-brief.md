# TVA1 · TradingView alerts → dashboard (via Apps Script relay) (LOCKED)

SRTp 3 Dec 2026. Run AFTER EX2 is merged (uses its `Alert hit` + Decide). Branch `claude/tva1` from fresh origin/main. **No layout change at all** — no new block, card, row type or button. Alerts only change text/state in places that already exist (Planned row line 2, Do now item, Market line).

## Flow
TradingView alert (webhook) → **Google Apps Script web app (relay)** → ① forwards the same message to SRTp's Discord webhook (as today) ② writes Firestore `users/{uid}/tvAlerts/{autoId}` = `{sym, side, price, tf?, note?, at(server time), raw}`.
- Message from TradingView (JSON): `{"sym":"XAUUSD","side":"long","price":{{close}},"tf":"{{interval}}","key":"<secret>"}`. Relay rejects a wrong/missing `key` (no write, no Discord). Discord text = readable line `XAUUSD long 2,351.20 (1H)` (keep any existing text if `msg` field is sent).
- Relay auth: Apps Script runs as SRTp (owner of the Firebase project), Firestore REST with `ScriptApp.getOAuthToken()` + scope `datastore`; Discord URL, uid and key stored in Script Properties (not in code). Deliver `tools/tva1-relay.gs` + `docs/TVA1-setup.md` (step-by-step for SRTp, ≤ 15 lines: create script, paste, set properties, Deploy → Web app (execute as me, anyone with link), copy URL, paste into each TV alert webhook, test button).
- Firestore rule block for `tvAlerts` (read by owner only; writes only via the relay's OAuth) — show in the report, SRTp deploys it.

## Dashboard
- Listener on `tvAlerts` (last 7 days). Match: open Sat plan (Planned, not placed) with same symbol (normalise XAUUSD/XAU, BTCUSD/BTCUSDT/BTC, Brent/UKOIL/BR, S50 symbols) and same side → mark **Alert hit automatically** (EX2 path, `alertAt` = alert time). Planned row line 2 becomes `alert 08:15 · decide ›` (amber) and the Decide item goes to Do now — exactly as a manual Alert hit. Manual `Alert hit ›` and the 2-day limit stay.
- No matching plan → one short text item at the end of the existing Market line: `XAU alert 08:15 · no plan ›` (› = New plan prefilled sym/side/price). Max 1 shown + `+n`; older than 24 h hidden.
- Same alert never applied twice (store `usedBy` on the alert doc). Alerts older than 7 days ignored.

## Tests — `phaseTVA1`
- Relay (unit, mocked UrlFetch): bad key → 403, no Discord, no write; good key → both calls with the right payload.
- Dashboard (mock Firestore): matching alert → plan Alert hit + Do now decide; wrong side → no match → Market line item; duplicate alert → applied once; >7 d ignored.
- **Layout unchanged**: screenshot diff of Today 1440 + 390 with and without an alert = only the changed text spans differ; no new elements outside Planned row / Do now / Market line.
- Screenshots `docs/screenshots/tva1-{matched,unmatched}-{390,1440}.png`.

When the FULL regression + hooks are green, push and give me the PR link. If anything fails or needs a decision, stop and ask me. Run suites one at a time.
