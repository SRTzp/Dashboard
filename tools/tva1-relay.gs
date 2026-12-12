/**
 * TVA1 relay: TradingView webhook -> Discord + Firestore users/{uid}/tvAlerts/{autoId}
 * Deploy as Web app (execute as me, anyone with link).
 * Script Properties: KEY, DISCORD_URL, UID   (never put them in code) · optional DIGEST_URL (evening summary to another channel)
 * TG1: eveningDigest() runs from a daily time trigger (20:00-21:00 Bangkok, see docs/TVA1-setup.md) and posts users/{uid}/digest/today to Discord.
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

/* ───────────────────────── TG1 · evening digest ───────────────────────── */
var DG_DAYS = ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'];
var DG_MON = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
var DG_STALE_MS = 24 * 3600 * 1000, DG_MAX_LINES = 6;

/** Bangkok wall clock of a Date (UTC+7, no DST) as plain numbers. */
function bkk_(d) {
  var t = new Date(d.getTime() + 7 * 3600000);
  return { dow: t.getUTCDay(), day: t.getUTCDate(), mon: t.getUTCMonth(), hh: t.getUTCHours(), mm: t.getUTCMinutes() };
}
function pad2_(n) { return (n < 10 ? '0' : '') + n; }
function dayLabel_(d) { var b = bkk_(d); return DG_DAYS[b.dow] + ' ' + b.day + ' ' + DG_MON[b.mon]; }
function hm_(d) { var b = bkk_(d); return pad2_(b.hh) + ':' + pad2_(b.mm); }

/** Firestore REST value -> plain JS. */
function fromFs_(v) {
  if (!v || typeof v !== 'object') return null;
  if ('stringValue' in v) return v.stringValue;
  if ('integerValue' in v) return Number(v.integerValue);
  if ('doubleValue' in v) return Number(v.doubleValue);
  if ('booleanValue' in v) return v.booleanValue;
  if ('timestampValue' in v) return v.timestampValue;
  if ('nullValue' in v) return null;
  if ('arrayValue' in v) return (v.arrayValue.values || []).map(fromFs_);
  if ('mapValue' in v) { var o = {}, f = v.mapValue.fields || {}; for (var k in f) o[k] = fromFs_(f[k]); return o; }
  return null;
}
function docToObj_(doc) { var o = {}, f = (doc && doc.fields) || {}; for (var k in f) o[k] = fromFs_(f[k]); return o; }

function who_(it) { return it.sym + (it.acct && it.acct !== 'main' ? ' (' + String(it.acct).toUpperCase() + ')' : ''); }
var DG_LINES = [
  { kinds: ['notPlaced', 'decide'], text: function (L) { return L.length + (L.length === 1 ? ' plan' : ' plans') + ' not placed — ' + L.map(who_).join(', '); } },
  { kinds: ['ordersWaiting'], text: function (L) {
      var one = L.length === 1 && L[0].text;
      return L.length + (L.length === 1 ? ' order' : ' orders') + ' waiting' + (one ? ' ' + L[0].text : '') + ' — ' + L.map(function (i) { return who_(i) + (!one && i.text ? ' ' + i.text : ''); }).join(', ');
  } },
  { kinds: ['nearStop'], text: function (L) { return L.length + ' near stop — ' + L.map(function (i) { return who_(i) + (i.text ? ' ' + i.text : ''); }).join(', '); } },
  { kinds: ['tpHit'], text: function (L) { return L.length + (L.length === 1 ? ' target hit — ' : ' targets hit — ') + L.map(function (i) { return who_(i) + (i.text ? ' ' + i.text : ''); }).join(', '); } },
  { kinds: ['brokerUnchecked'], text: function () { return 'Check broker not done today'; } }
];

/** The Discord text, or null when there is nothing to post. digest = plain object of users/{uid}/digest/today. */
function digestMessage_(digest, now) {
  var lines = [], at = digest && digest.at ? new Date(digest.at) : null, stale = !at || isNaN(at.getTime()) || now.getTime() - at.getTime() > DG_STALE_MS;
  var items = (digest && Array.isArray(digest.items)) ? digest.items : [];
  var due = [];
  DG_LINES.forEach(function (g) {
    var L = items.filter(function (i) { return g.kinds.indexOf(i.kind) >= 0; });
    if (L.length) due.push(g.text(L));
  });
  var head = [];
  if (stale) head.push('⚠ Dashboard not opened since ' + (at && !isNaN(at.getTime()) ? dayLabel_(at) : '—') + ' — numbers may be old');
  if (!due.length && !stale) return '✅ All clear · ' + dayLabel_(now);
  head.push('📋 ' + dayLabel_(now) + ' · ' + hm_(now));
  if (!due.length) due.push('Nothing was due when it was last opened');
  var body = due.slice(0, DG_MAX_LINES).map(function (t) { return '• ' + t; });
  if (due.length > DG_MAX_LINES) body.push('+' + (due.length - DG_MAX_LINES) + ' more');
  var tail = at && !isNaN(at.getTime()) ? ['(as of ' + hm_(at) + ' — open the app to refresh)'] : [];
  return head.concat(body, tail).join('\n');
}

/** Core of the evening job, separated from the trigger so it can be unit-tested with mocked deps.
 *  deps: {props, fetch(url, opts), token, now: Date}. Returns {status:'posted'|'skipped'|'error', ...}. */
function runDigest_(deps) {
  var props = deps.props, now = deps.now;
  var b = bkk_(now);
  if (b.dow === 0 || b.dow === 6) return { status: 'skipped', reason: 'weekend' };
  var target = props.DIGEST_URL || props.DISCORD_URL;
  if (!target || !props.UID) return { status: 'skipped', reason: 'not configured' };
  var base = 'https://firestore.googleapis.com/v1/projects/' + PROJECT_ID + '/databases/(default)/documents/users/' + encodeURIComponent(props.UID) + '/digest/';
  function read(name) {
    var r = deps.fetch(base + name, { method: 'get', muteHttpExceptions: true, headers: { Authorization: 'Bearer ' + deps.token } });
    var code = r && r.getResponseCode ? r.getResponseCode() : 200;
    if (code === 404) return { code: 404, data: null };
    if (code >= 300) return { code: code, data: null };
    return { code: code, data: docToObj_(JSON.parse(r.getContentText())) };
  }
  var st = read('settings');
  if (st.code >= 300 && st.code !== 404) return { status: 'error', error: 'settings ' + st.code };
  if (st.data && st.data.enabled === false) return { status: 'skipped', reason: 'disabled' };
  var td = read('today');
  if (td.code >= 300 && td.code !== 404) return { status: 'error', error: 'today ' + td.code };
  var msg = digestMessage_(td.data, now);
  if (!msg) return { status: 'skipped', reason: 'nothing' };
  deps.fetch(target, { method: 'post', contentType: 'application/json', muteHttpExceptions: true, payload: JSON.stringify({ content: msg }) });
  return { status: 'posted', url: target, message: msg };
}

/** Time-driven trigger target (Triggers -> eveningDigest -> time-driven -> day timer -> 8pm to 9pm, Asia/Bangkok). */
function eveningDigest() {
  var r = runDigest_({
    props: PropertiesService.getScriptProperties().getProperties(),
    fetch: function (u, o) { return UrlFetchApp.fetch(u, o); },
    token: ScriptApp.getOAuthToken(),
    now: new Date()
  });
  Logger.log(JSON.stringify({ status: r.status, reason: r.reason || r.error || '' }));
  return r;
}
/** Run once from the editor to create the daily trigger. */
function installDigestTrigger() {
  ScriptApp.newTrigger('eveningDigest').timeBased().everyDays(1).atHour(20).inTimezone('Asia/Bangkok').create();
}

if (typeof module !== 'undefined') { module.exports = { digestMessage_: digestMessage_, runDigest_: runDigest_, handle_: handle_, docToObj_: docToObj_ }; }
