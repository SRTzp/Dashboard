// TG1 — unit test of the relay's evening digest (mock UrlFetch + Firestore). node tests/tg1_relay_test.js
const R = require('../tools/tva1-relay.gs');
let fails = 0;
function check(name, ok, detail) { console.log((ok ? 'PASS' : 'FAIL') + ' - ' + name + (ok ? '' : '  :: ' + JSON.stringify(detail))); if (!ok) fails++; }
const fs = o => { const f = {}; for (const k in o) f[k] = v(o[k]); return { fields: f }; };
function v(x) {
  if (typeof x === 'string') return { stringValue: x };
  if (typeof x === 'boolean') return { booleanValue: x };
  if (typeof x === 'number') return { integerValue: String(x) };
  if (Array.isArray(x)) return { arrayValue: { values: x.map(v) } };
  const f = {}; for (const k in x) f[k] = v(x[k]); return { mapValue: { fields: f } };
}
const T = (iso) => new Date(iso);
const THU_2030 = T('2025-12-11T13:30:00Z');        // Thu 11 Dec 20:30 Bangkok
const SAT_2030 = T('2025-12-13T13:30:00Z');
const SUN_2030 = T('2025-12-14T13:30:00Z');
function digest(items, at) { return { at: at || '2025-12-11T11:42:00Z', date: '2025-12-11', items, counts: {} }; }   // 18:42 Bangkok
function deps(opts) {
  const calls = [];
  const docs = opts.docs || {};
  return {
    calls,
    props: Object.assign({ UID: 'u1', DISCORD_URL: 'https://discord.test/alerts' }, opts.props || {}),
    token: 'tok', now: opts.now || THU_2030,
    fetch(url, o) {
      calls.push({ url, o });
      if (o && o.method === 'post') return { getResponseCode: () => 204 };
      const name = url.split('/').pop();
      if (docs[name] === undefined) return { getResponseCode: () => 404, getContentText: () => '{}' };
      return { getResponseCode: () => 200, getContentText: () => JSON.stringify(fs(docs[name])) };
    }
  };
}
const posts = d => d.calls.filter(c => c.o && c.o.method === 'post');

// 1 format
const items = [
  { kind: 'notPlaced', sym: 'TCAP.BK', acct: 'main', text: '' }, { kind: 'notPlaced', sym: 'ANET', acct: 'main', text: '' },
  { kind: 'ordersWaiting', sym: 'BTC', acct: 'fam', text: '2 d' },
  { kind: 'nearStop', sym: 'NVDA', acct: 'main', text: '110 (0.3R)' },
  { kind: 'brokerUnchecked', sym: 'Check broker', acct: '', text: '1 of 2' }];
let d = deps({ docs: { today: digest(items) } });
let r = R.runDigest_(d);
const want = ['📋 Thu 11 Dec · 20:30', '• 2 plans not placed — TCAP.BK, ANET', '• 1 order waiting 2 d — BTC (FAM)', '• 1 near stop — NVDA 110 (0.3R)', '• Check broker not done today', '(as of 18:42 — open the app to refresh)'].join('\n');
check('message format: header · one line per kind · as-of line', r.status === 'posted' && r.message === want, r.message);
check('posts once to DISCORD_URL with {content}', posts(d).length === 1 && posts(d)[0].url === 'https://discord.test/alerts' && JSON.parse(posts(d)[0].o.payload).content === want, posts(d));
check('reads digest/today with the Bearer token', d.calls.some(c => /\/users\/u1\/digest\/today$/.test(c.url) && c.o.headers.Authorization === 'Bearer tok'));
// 2 all clear
d = deps({ docs: { today: digest([]) } }); r = R.runDigest_(d);
check('nothing due → "✅ All clear · Thu 11 Dec"', r.message === '✅ All clear · Thu 11 Dec' && posts(d).length === 1, r);
// 3 stale
d = deps({ docs: { today: digest(items, '2025-12-09T09:00:00Z') } }); r = R.runDigest_(d);
check('digest older than 24 h → first line "⚠ Dashboard not opened since Tue 9 Dec — numbers may be old"', r.message.split('\n')[0] === '⚠ Dashboard not opened since Tue 9 Dec — numbers may be old' && r.message.split('\n')[1].startsWith('📋'), r.message);
d = deps({ docs: { today: digest([], '2025-12-09T09:00:00Z') } }); r = R.runDigest_(d);
check('stale + nothing due → warning is still sent (not "all clear")', r.message.split('\n')[0].startsWith('⚠') && !/All clear/.test(r.message), r.message);
d = deps({ docs: {} }); r = R.runDigest_(d);
check('no digest document at all → warning, no crash', r.status === 'posted' && r.message.startsWith('⚠ Dashboard not opened since —'), r);
// 4 disabled
d = deps({ docs: { today: digest(items), settings: { enabled: false } } }); r = R.runDigest_(d);
check('settings.enabled = false → no post', r.status === 'skipped' && r.reason === 'disabled' && posts(d).length === 0, r);
d = deps({ docs: { today: digest(items), settings: { enabled: true } } }); r = R.runDigest_(d);
check('settings.enabled = true → posts', r.status === 'posted');
// 5 weekend
for (const [nm, dt] of [['Saturday', SAT_2030], ['Sunday', SUN_2030]]) { d = deps({ docs: { today: digest(items) }, now: dt }); r = R.runDigest_(d); check(nm + ' → no message, nothing even read', r.reason === 'weekend' && d.calls.length === 0, r); }
// 6 DIGEST_URL
d = deps({ docs: { today: digest(items) }, props: { DIGEST_URL: 'https://discord.test/digest' } }); r = R.runDigest_(d);
check('DIGEST_URL set → used instead of DISCORD_URL', posts(d).length === 1 && posts(d)[0].url === 'https://discord.test/digest', posts(d).map(c => c.url));
// 7 cap + decide + tp
const many = [];
['A', 'B', 'C'].forEach(s => many.push({ kind: 'decide', sym: s, acct: 'main', text: 'entry hit 1 d' }));
many.push({ kind: 'tpHit', sym: 'XAUUSD', acct: 'main', text: 'TP1 2,684 hit' });
r = R.runDigest_(deps({ docs: { today: digest(many) } }));
check('decide counts as "plans not placed" · target hits have their own line', /• 3 plans not placed — A, B, C/.test(r.message) && /• 1 target hit — XAUUSD TP1 2,684 hit/.test(r.message), r.message);
check('at most 6 bullet lines (+n beyond)', r.message.split('\n').filter(l => l.startsWith('•')).length <= 6);
// 8 errors
d = deps({ docs: { today: digest(items) } }); const f0 = d.fetch; d.fetch = (u, o) => /today$/.test(u) ? { getResponseCode: () => 403, getContentText: () => '{}' } : f0(u, o);
r = R.runDigest_(d); check('Firestore error → no post, status error', r.status === 'error' && posts(d).length === 0, r);
d = deps({ docs: { today: digest(items) }, props: { DISCORD_URL: '' } }); r = R.runDigest_(d);
check('no webhook configured → skipped', r.status === 'skipped' && posts(d).length === 0, r);
// 9 old alert path unchanged
check('TVA1 alert handler still exported and rejects a wrong key', R.handle_('{"sym":"X","side":"long","price":1,"key":"no"}', { props: { KEY: 'k' }, fetch() {}, token: 't', now: 'x' }).status === 403);
console.log(fails ? `FAILED ${fails}` : 'ALL PASS');
process.exit(fails ? 1 : 0);
