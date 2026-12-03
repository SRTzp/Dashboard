/**
 * TVA1 relay: TradingView webhook -> Discord + Firestore users/{uid}/tvAlerts/{autoId}
 * Deploy as Web app (execute as me, anyone with link).
 * Script Properties: KEY, DISCORD_URL, UID   (never put them in code)
 * Manifest oauthScopes must include datastore + script.external_request (see docs/TVA1-setup.md).
 */
var PROJECT_ID = 'trading-dashboard-srtz';

function json_(o) {
  return ContentService.createTextOutput(JSON.stringify(o)).setMimeType(ContentService.MimeType.JSON);
}

/** Readable Discord line: "XAUUSD long 2,351.20 (1H)"; a `msg` field wins if sent. */
function formatLine_(a) {
  if (a.msg) return String(a.msg);
  var p = Number(a.price);
  var ps = isFinite(p) ? p.toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 }) : String(a.price || '');
  return [a.sym, a.side, ps].join(' ') + (a.tf ? ' (' + a.tf + ')' : '');
}

/** Firestore REST document body. `at` is a timestamp set by the relay (server time). */
function buildDoc_(a, raw, nowIso) {
  var f = {
    sym: { stringValue: String(a.sym || '') },
    side: { stringValue: String(a.side || '').toLowerCase() },
    price: { doubleValue: Number(a.price) },
    at: { timestampValue: nowIso },
    raw: { stringValue: raw }
  };
  if (a.tf) f.tf = { stringValue: String(a.tf) };
  if (a.note) f.note = { stringValue: String(a.note) };
  return { fields: f };
}

/** Core handler, separated from doPost so it can be unit-tested with mocked deps. */
function handle_(raw, deps) {
  var props = deps.props, fetch = deps.fetch, token = deps.token, now = deps.now;
  var a;
  try { a = JSON.parse(raw); } catch (e) { return { status: 400, error: 'bad json' }; }
  if (!a || !props.KEY || a.key !== props.KEY) return { status: 403, error: 'forbidden' };
  if (!a.sym || !a.side || !isFinite(Number(a.price))) return { status: 400, error: 'missing sym/side/price' };

  var clean = {}; for (var k in a) if (k !== 'key') clean[k] = a[k];   // never store the secret
  var rawClean = JSON.stringify(clean);

  if (props.DISCORD_URL) {
    fetch(props.DISCORD_URL, {
      method: 'post', contentType: 'application/json', muteHttpExceptions: true,
      payload: JSON.stringify({ content: formatLine_(a) })
    });
  }
  var url = 'https://firestore.googleapis.com/v1/projects/' + PROJECT_ID +
    '/databases/(default)/documents/users/' + encodeURIComponent(props.UID) + '/tvAlerts';
  var res = fetch(url, {
    method: 'post', contentType: 'application/json', muteHttpExceptions: true,
    headers: { Authorization: 'Bearer ' + token },
    payload: JSON.stringify(buildDoc_(a, rawClean, now))
  });
  var code = res && res.getResponseCode ? res.getResponseCode() : 200;
  if (code >= 300) return { status: 502, error: 'firestore ' + code };
  return { status: 200, ok: true };
}

function doPost(e) {
  var p = PropertiesService.getScriptProperties().getProperties();
  var r = handle_(e && e.postData ? e.postData.contents : '', {
    props: p,
    fetch: function (u, o) { return UrlFetchApp.fetch(u, o); },
    token: ScriptApp.getOAuthToken(),
    now: new Date().toISOString()
  });
  return json_(r);   // Apps Script web apps cannot set HTTP status; status is in the body
}

function doGet() { return json_({ ok: true, service: 'tva1-relay' }); }

/** Run from the editor to test end to end (sends a fake XAUUSD alert). */
function testRelay() {
  var p = PropertiesService.getScriptProperties();
  var body = JSON.stringify({ sym: 'XAUUSD', side: 'long', price: 2351.2, tf: '1H', key: p.getProperty('KEY') });
  Logger.log(JSON.stringify(doPost({ postData: { contents: body } }).getContent()));
}
