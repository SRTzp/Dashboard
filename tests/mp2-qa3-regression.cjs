'use strict';

const assert = require('node:assert/strict');
const { test } = require('node:test');
const path = require('node:path');

// Run from the dashboard repository root with node --test /path/to/this/file.
const root = process.env.DASHBOARD_REPO || process.cwd();
const R = require(path.join(root, 'risk-engine.js'));
const A = require(path.join(root, 're1-adapter.js'));
const now = Date.parse('2026-12-16T12:00:00+07:00');
const day = 86400000;
const equity = 1e6;
const signal = {sma: [20, 50], adj: true, state: 'green', inputs_asof: {a: '2026-12-15'}};
const order = {
  entry: 100, stop: 90, tp: 130, side: 'long', homeworkDone: true,
  cond: {ema50: true, structure: true}, product: 'GOLD',
  mult: 1, fx: 1, lotStep: 1, minLot: 1, ideaId: 'new',
};

function state(ideas, at = now, account = 'main') {
  return R.mpState({now: at, account, ideas, basis: {ok: true, weekEquity: equity}});
}

function loss(id, at, overrides = {}) {
  return {
    id, account: 'main', strategy: 'winner', status: 'closed', side: 'long',
    entryAt: at - 2 * day, closedAt: at,
    tranches: [{entry: 100, stop: 90, initialStop: 90, qty: 10, mult: 1, fx: 1}],
    exits: [{time: at, qty: 10, price: 95, fees: 0}],
    ...overrides,
  };
}

function trade(id, overrides = {}) {
  return {
    id, sym: id, port: 'core', status: 'open', bias: 'Long', cur: 'THB',
    entry: 100, sl: 90, sl0: 90, qty: 10, mult: 1, date: '2026-12-14',
    openedAt: '2026-12-14', ...overrides,
  };
}

function source({main = [], fam = [], ideas = [], cards = [], fx = 35, weekFx = fx, at = now} = {}) {
  return {
    now: at, accounts: [{id: 'main'}, {id: 'fam'}], cards, ideas, costsOn: false,
    ff: {ratios: {ACWI_BIL: signal, HYG_IEI: signal}},
    specs: {GOLD: {cur: 'THB', contract: 1}}, portCur: {core: 'THB', satB: 'THB'},
    books: Object.fromEntries(Object.entries({main, fam}).map(([id, trades]) => [
      id, {trades, settings: {fx, capital: {core: equity}, equitySnapshots: [
        {id: 'month', bkkDate: '2026-12-01', equity, confirmed: true, fx: 32},
        {id: 'week', bkkDate: '2026-12-14', equity, confirmed: true, fx: weekFx},
      ]}},
    ])),
  };
}

test('control: default rates, exact week-start budgets and floor-to-lot', () => {
  const L = A.live(source(), 'main');
  const spec = {...order, stop: 93, lotStep: 3, minLot: 3};
  for (const [size, budget] of [[A.sizeMomentum, 4000], [A.sizeSat, 2500]]) {
    const result = size(L, spec);
    assert.deepEqual(result.reasons, []);
    assert.equal(result.qty, Math.floor(budget / 21) * 3);
    assert.ok(result.money <= budget && result.money + 21 > budget);
  }
  assert.deepEqual([L.mp.counters.dayLimit, L.mp.counters.weekLimit,
    L.mp.counters.monthLimit], [6000, 12000, 48000]);
});

test('rolling window includes the tenth Bangkok weekday and excludes future closes', () => {
  const monday=Date.parse('2026-12-07T00:00:00+07:00');
  const sunday=Date.parse('2026-12-20T23:59:59.999+07:00');
  const trades=[loss('a',monday),loss('b',sunday-3*day,{strategy:'sat'})];
  assert.equal(state(trades,sunday).half,false);
  trades.push(loss('c',sunday));
  assert.equal(state(trades,sunday-1).half,false);
  const half=state(trades,sunday);
  assert.equal(half.streak.windowStart,monday);
  assert.deepEqual([half.riskPct,half.levRiskPct],[.2,.125]);
  assert.equal(state(trades,sunday,'fam').half,false);
  assert.equal(state(trades,sunday+1).streak.n,2);
  assert.equal(state(trades,sunday+1).half,false);
  trades[0]=loss('a',monday-1);
  assert.equal(state(trades,sunday).half,false);
});
test('1R resets, small wins and unknown initial stops leave the count alone',()=>{
  const trades=[1,2,3].map(i=>loss(String(i),now-day*i));
  const after=price=>loss('later',now,{exits:[{time:now,qty:10,price,fees:0}]});
  assert.equal(state([...trades,after(109.99)]).streak.n,3);
  assert.equal(state([...trades,after(110)]).streak.n,0);
  assert.equal(state([...trades,loss('unknown',now,{tranches:[]})]).streak.n,3);
  assert.equal(state([after(95.01)]).streak.n,0);
  assert.equal(state([after(95)]).streak.n,1);
});

test('stock placement survives a next-day fill across the Bangkok week boundary', () => {
  const placedAt = '2026-12-13T23:55:00+07:00';
  const openedAt = '2026-12-14T00:05:00+07:00';
  const card = {id: 'stock', acct: 'main', ticker: 'AAA', track: 'winner', status: 'open',
    trade_id: 'stock-trade', lots: [{qty: 10}], ln4: {placedLv: {0: placedAt}}};
  const S = source({main: [trade('stock-trade', {openedAt})], cards: [card]});
  const L = A.live(S, 'main');
  assert.equal(L.ideas[0].entryAt, Date.parse(placedAt));
  assert.equal(L.mp.counters.entriesWeek, 0);
});

test('a MAIN-only Lev placement cannot reserve FAM risk through an existing FAM slot', () => {
  const S = source({ideas: [{
    id: 'lev', asset: 'GOLD', pb_acct: 'main', bias: 'Long', status: 'plan',
    entry: 100, sl: 90, tp: 130, accts: {fam: {lot: 3}},
    ln4: {placedAt: '2026-12-16T09:00:00+07:00', snap: {'0': {lot: 5}}},
  }]});
  const main = A.live(S, 'main').mp.counters;
  const fam = A.live(S, 'fam').mp.counters;
  assert.deepEqual([main.entriesDay, main.lev, main.openRisk], [1, 1, 50]);
  assert.deepEqual([fam.entriesDay, fam.lev, fam.openRisk], [0, 0, 0]);
});

test('a nonexistent add-on target cannot bypass new-entry slots', () => {
  const L = A.live(source({main: [trade('a'), trade('b')]}), 'main');
  const result = A.sizeMomentum(L, {...order, isAddition: true, ideaId: 'missing'});
  assert.equal(result.allowedQty, 0);
  assert.equal(result.blocked, true);
});

test('a known working order with missing quantity cannot release usable risk room', () => {
  const S = source({cards: [{
    id: 'legacy', acct: 'main', ticker: 'AAA', track: 'winner', status: 'watch',
    plan: {entry: 100, stop: 90}, ln4: {placedAt: '2026-12-15T09:00:00+07:00'},
  }]});
  const L = A.live(S, 'main');
  assert.equal(L.mp.counters.open, 1);
  const result = A.sizeMomentum(L, order);
  assert.ok(result.blocked && result.allowedQty === 0, JSON.stringify({
    openRisk: L.mp.counters.openRisk, allowedQty: result.allowedQty, reasons: result.reasons,
  }));
});

test('fourth and fifth losses keep half risk without a count-based pause', () => {
  const friday = Date.parse('2026-12-18T16:00:00+07:00');
  const monday = Date.parse('2026-12-21T11:00:00+07:00');
  const trades = [loss('1', friday - 3000), loss('2', friday - 2000), loss('3', friday - 1000),
    loss('4', monday), loss('5', monday + 1000)];
  const tuesday = Date.parse('2026-12-22T00:00:00+07:00');
  const fourth = state(trades.slice(0,4),monday);
  assert.deepEqual([fourth.streak.n,fourth.half,fourth.streak.paused],[4,true,false]);
  assert.equal(R.mpCheck(fourth,{kind:'lev'}),null);
  const result = state(trades, tuesday);
  assert.deepEqual([result.streak.paused, result.streak.n, result.half], [false, 5, true]);
  assert.equal(state(trades, tuesday - 1).streak.paused, false);
  assert.equal(R.mpCheck(result,{kind:"stock"}),null);
  for (const kind of ['stock', 'lev']) {
    const rate = R.mpRate(result, kind);
    assert.equal(rate.riskPct, rate.baseRiskPct / 2);
  }
});

test('Lev locks for the week after a Step 4 loss even with a clear shared gate', () => {
  const main = Array.from({length: 4}, (_, n) => trade('lev' + n, {
    port: 'satB', status: 'closed', exitPrice: 99,
    closedAt: new Date(now - day + n * 1000).toISOString(),
    openedAt: '2026-12-13',
  }));
  const L = A.live(source({main}), 'main');
  assert.equal(L.mp.streak.n, 0);
  assert.equal(R.mpCheck(L.mp, {kind: 'lev'}), null);
  const result = A.sizeSat(L, order);
  assert.ok(result.blocked && result.reasons.includes('SAT_LOCKED'));
  assert.equal(R.mpCheck(L.mp, {kind: 'stock'}), null);
  assert.equal(A.live(source({main}), 'fam').sat.step.locked, false);
  assert.equal(A.live(source({main:main.slice(0,3)}), 'main').sat.step.locked, false);
  const reset = Date.parse('2026-12-21T00:00:00+07:00');
  assert.equal(A.live(source({main, at:reset-1}), 'main').sat.step.locked, true);
  assert.equal(A.live(source({main, at:reset}), 'main').sat.step.locked, false);
});

test('editing an ordered idea checks incremental risk without double-counting its reservation', () => {
  const S = source({cards: [{
    id: 'ordered', acct: 'main', ticker: 'AAA', market: 'TH', track: 'winner', status: 'watch',
    plan: {entry: 100, stop: 90, ps1: {rows: [{px: 100, qty: 50}]}},
    ln4: {placedAt: '2026-12-15T09:00:00+07:00'},
  }], main: [trade('existing', {qty: 460})]});
  const L = A.live(S, 'main');
  assert.equal(L.mp.counters.openRisk, 5100);
  const result = A.sizeMomentum(L, {...order, ideaId: 'c:ordered'});
  assert.equal(result.allowedQty, 140); // 6,000 day cap minus 4,600 from the other holding.
});

test('an entry fee belongs to the earliest exit regardless of exit storage order', () => {
  const idea = loss('split', now, {
    entryFees: 15,
    exits: [{id: 'a', time: now - day, qty: 5, price: 100},
      {id: 'z', time: now, qty: 5, price: 100}],
  });
  assert.deepEqual(R.realizedEvents(idea).map(({time, net}) => [time, net]),
    [[now - day, -15], [now, 0]]);
});

test('custom account limits and rates remain isolated during interleaved sizing', () => {
  R.setMpConfig({byAcct: {
    main: {risk: .5, levRisk: .3, weekPct: 1.4},
    fam: {risk: .3, levRisk: .15, weekPct: .9},
  }});
  try {
    const S = source();
    for (const [id, stock, lev, cap] of [
      ['main', 500, 300, 14000], ['fam', 300, 150, 9000], ['main', 500, 300, 14000],
    ]) {
      const L = A.live(S, id);
      assert.deepEqual([A.sizeMomentum(L, order).qty, A.sizeSat(L, order).qty,
        L.mp.counters.weekLimit], [stock, lev, cap]);
    }
  } finally {
    R.setMpConfig({});
  }
});

test('month loss usage uses the month snapshot FX while limits use week-start equity', () => {
  const S = source({weekFx: 36, main: [trade('old-usd', {
    cur: 'USD', status: 'closed', exitPrice: 90,
    openedAt: '2026-12-04', closedAt: '2026-12-09T11:00:00+07:00',
  })]});
  const {mp, basis} = A.live(S, 'main');
  assert.deepEqual([basis.weekFx, basis.monthFx], [36, 32]);
  assert.equal(mp.counters.weekUsed, 0);
  assert.equal(mp.counters.monthLimit, 48000);
  assert.equal(mp.counters.monthUsed, 3200);
});

function placedLev(overrides = {}) {
  const at = '2026-12-16T09:00:00+07:00';
  return {
    id: 'lev', pb_acct: 'main', asset: 'GOLD', bias: 'Long', status: 'plan',
    entry: 100, sl: 90, tp: 130, ln4: {placedAt: at, snap: {'0': {t: at, lot: 5}}},
    ...overrides,
  };
}

function workingStock({id = 'stock', rows = [{px: 100, qty: 50}], sl = 90} = {}) {
  const placedAt = '2026-12-15T09:00:00+07:00';
  const placedLv = Object.fromEntries(rows.map((_, index) => [index, placedAt]));
  return {
    id, acct: 'main', ticker: 'AAA', track: 'winner', market: 'TH', status: 'watch',
    plan: {entry: rows[0].px, stop: sl, ps1: {rows}}, ln4: {placedLv},
  };
}

test('the current Lev snapshot owns its reservation despite a stale plan selector or lot', () => {
  const i = placedLev({accts: {main: {lot: 2}, fam: {lot: 9}}, entry: 150, sl: 130});
  Object.assign(i.ln4.snap['0'], {acct: 'fam', lot: 5, entry: 100, sl: 90});
  const S = source({ideas: [i]});
  const main = A.live(S, 'main').mp.counters;
  const fam = A.live(S, 'fam').mp.counters;
  assert.deepEqual([main.entriesDay, main.open, main.openRisk], [0, 0, 0]);
  assert.deepEqual([fam.entriesDay, fam.lev, fam.openRisk], [1, 1, 50]);
});

test('a stale snapshot from an older Lev placement cannot override the active account', () => {
  const i = placedLev({accts: {main: {lot: 5}, fam: {lot: 2}}});
  Object.assign(i.ln4.snap['0'], {t: '2026-12-14T09:00:00+07:00', acct: 'fam', lot: 9});
  const S = source({ideas: [i]});
  assert.equal(A.live(S, 'main').mp.counters.openRisk, 50);
  assert.equal(A.live(S, 'fam').mp.counters.open, 0);
});

test('legacy Lev ownership is resolved for one eligible slot and stays unknown when ambiguous', () => {
  const i = placedLev({pb_acct: undefined, accts: {fam: {lot: 5}}});
  const sole = source({ideas: [i]});
  assert.equal(A.live(sole, 'main').mp.counters.openRisk, 0);
  assert.equal(A.live(sole, 'fam').mp.counters.openRisk, 50);
  const ambiguous = source({ideas: [{...i, accts: {main: {lot: 5}, fam: {lot: 6}}}]});
  for (const id of ['main', 'fam']) {
    const L = A.live(ambiguous, id);
    assert.deepEqual([L.mp.counters.entriesDay, L.mp.counters.open, L.mp.counters.openRisk],
      [0, 0, null]);
    assert.equal(A.sizeMomentum(L, order).mpReason, 'unknownExposure');
  }
});

test('cancelled Lev linkage does not recreate a reservation in either account', () => {
  const i = placedLev({accts: {main: {trade_id: 'cancelled'}, fam: {lot: 8}}});
  const S = source({main: [trade('cancelled', {port: 'satB', status: 'cancelled',
    cancelledAt: '2026-12-16T10:00:00+07:00'})], ideas: [i]});
  for (const id of ['main', 'fam']) {
    const k = A.live(S, id).mp.counters;
    assert.deepEqual([k.open, k.entriesDay, k.openRisk], [0, 0, 0]);
  }
});

for (const field of ['qty', 'stop', 'fx', 'contract']) {
  test('an active Lev order with missing ' + field + ' blocks new risk in its own account', () => {
    const i = placedLev();
    const S = source({ideas: [i]});
    if (field === 'qty') delete i.ln4.snap['0'].lot;
    if (field === 'stop') i.ln4.snap['0'].sl = null;
    if (field === 'fx') {
      S.specs.GOLD.cur = 'USD';
      delete S.books.main.settings.fx;
    }
    if (field === 'contract') delete S.specs.GOLD.contract;
    const main = A.live(S, 'main');
    assert.deepEqual([main.mp.counters.open, main.mp.counters.openRisk], [1, null]);
    assert.equal(A.sizeMomentum(main, order).mpReason, 'unknownExposure');
    assert.equal(A.sizeMomentum(A.live(S, 'fam'), order).blocked, false);
    i.status = 'cancelled';
    const released = A.live(S, 'main');
    assert.equal(released.mp.counters.openRisk, 0);
    assert.equal(A.sizeMomentum(released, order).blocked, false);
  });
}

test('selected replacement receives one reservation credit and cannot spend the other order’s risk', () => {
  const card = workingStock({rows: [{px: 100, qty: 50}, {px: 100, qty: 70}]});
  const S = source({cards: [card], main: [trade('held', {qty: 450})]});
  const L = A.live(S, 'main');
  const candidate = {...order, ideaId: 'c:stock'};
  assert.equal(A.sizeMomentum(L, candidate).mpReason, 'replacementUnknown');
  assert.equal(A.sizeMomentum(L, {...candidate, replaceOrderId: 'wrong'}).allowedQty, 0);
  assert.equal(A.sizeMomentum(L, {...candidate, replaceOrderId: 'w:stock:0'}).allowedQty, 80);
  assert.equal(A.sizeMomentum(L, {...candidate, replaceOrderId: 'w:stock:1'}).allowedQty, 100);
});

test('a verified replacement may reduce risk while other exposure is unknown', () => {
  const card = workingStock();
  const L = A.live(source({cards: [card], main: [trade('bad-stop', {sl: null})]}), 'main');
  const result = A.sizeMomentum(L, {...order, ideaId: 'c:stock'});
  assert.deepEqual([result.mpReason, result.allowedQty, result.blocked], ['unknownExposure', 50, true]);
  const smaller = A.sizeMomentum(L, {...order, ideaId: 'c:stock', stop: 99, minStopDist: 100});
  assert.equal(smaller.blocked, false);
  assert.ok(smaller.money < 500);
});

test('a FAM or Lev holding cannot be used as a MAIN Stock add-on target', () => {
  const S = source({main: [trade('same-id', {port: 'satB'})], fam: [trade('fam-held')]});
  const L = A.live(S, 'main');
  for (const id of ['g:same-id', 'g:fam-held']) {
    const result = A.sizeMomentum(L, {...order, ideaId: id, isAddition: true});
    assert.deepEqual([result.mpReason, result.allowedQty], ['invalidTarget', 0]);
  }
});

test('partial Stock fills and a Lev fill share Bangkok entry counters once per idea per account', () => {
  const sunday = '2026-12-13T23:59:59+07:00', monday = '2026-12-14T00:00:00+07:00';
  const card = workingStock({rows: [{px: 100, qty: 10}, {px: 102, qty: 10}, {px: 103, qty: 10}]});
  Object.assign(card, {status: 'open', trade_id: 'base', lots: [{qty: 10}, {qty: 10}]});
  card.ln4.placedLv = {0: sunday, 1: monday, 2: monday};
  const i = placedLev({ln4: {placedAt: monday}, accts: {main: {trade_id: 'lev-fill'}}});
  const S = source({at: Date.parse(monday) + 3000, main: [
    trade('partial', {posGroup: 'stock', entry: 102, openedAt: monday}),
    trade('base', {posGroup: 'stock', openedAt: monday}),
    trade('lev-fill', {port: 'satB', openedAt: monday}),
  ], cards: [card], ideas: [i]});
  const L = A.live(S, 'main');
  const stock = L.ideas.find(idea => idea.id === 'c:stock');
  assert.equal(stock.entryAt, Date.parse(sunday));
  assert.equal(stock.workingOrders.length, 1);
  assert.deepEqual([L.mp.counters.open, L.mp.counters.entriesDay, L.mp.counters.entriesWeek],
    [2, 1, 1]);
  const fam = A.live(S, 'fam').mp.counters;
  assert.deepEqual([fam.open, fam.entriesDay, fam.entriesWeek], [0, 0, 0]);
});

test('a cleared legacy Stock flag can be recovered from the first fill’s entry order log', () => {
  const placedAt = '2026-12-13T23:55:00+07:00', fillAt = '2026-12-14T00:05:00+07:00';
  const card = workingStock();
  Object.assign(card, {status: 'open', trade_id: 'held', lots: [{qty: 50}], ln4: {placedAt: null},
    log: [
      {k: 'order', t: '2026-12-13T20:00:00+07:00', txt: 'Order placed · Entry 100'},
      {k: 'cancel', t: '2026-12-13T21:00:00+07:00', txt: 'Order cancelled'},
      {k: 'order', t: placedAt, txt: 'Order placed · Entry 100'},
      {k: 'fill', t: fillAt, txt: '#1 filled @ 100 · full'},
    ]});
  const L = A.live(source({cards: [card], main: [trade('held', {openedAt: fillAt})]}), 'main');
  assert.equal(L.ideas[0].entryAt, Date.parse(placedAt));
  assert.equal(L.mp.counters.entriesWeek, 0);
});
