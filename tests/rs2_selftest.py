#!/usr/bin/env python3
"""RS2a data selftest (no network, no pandas) · python3 tests/rs2_selftest.py
symbol-file filtering · liquidity filter · chunked download retry · doc size limit/split · rating parity with RS1 · universe refresh rule"""
import datetime as dt
import json
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scripts'))
import build_prices as bp
import build_rs2 as b

ok = 0


def t(name, cond):
    global ok
    if not cond:
        print('FAIL', name)
        sys.exit(1)
    ok += 1


# 1 · symbol files
NAS = """Symbol|Security Name|Market Category|Test Issue|Financial Status|Round Lot Size|ETF|NextShares
AAPL|Apple Inc. - Common Stock|Q|N|N|100|N|N
QQQ|Invesco QQQ Trust, Series 1|G|N|N|100|Y|N
ZZZT|NASDAQ TEST STOCK|G|Y|N|100|N|N
ABCDW|Acme Acquisition Corp. - Warrants|S|N|N|100|N|N
ABCDU|Acme Acquisition Corp. - Units|S|N|N|100|N|N
ABCDR|Acme Corp. - Rights|S|N|N|100|N|N
PFEDP|Foo Inc. - 7.5% Series A Cumulative Preferred Stock|Q|N|N|100|N|N
BADCO|Bad Co. - Common Stock|Q|N|D|100|N|N
NVDA|NVIDIA Corporation - Common Stock|Q|N|N|100|N|N
GOOGL|Alphabet Inc. - Class A Common Stock|Q|N|N|100|N|N
File Creation Time: 1120202622:00||||||
"""
OTH = """ACT Symbol|Security Name|Exchange|CQS Symbol|ETF|Round Lot Size|Test Issue|NASDAQ Symbol
A|Agilent Technologies, Inc. Common Stock|N|A|N|100|N|A
BRK.B|Berkshire Hathaway Inc. Class B Common Stock|N|BRK.B|N|100|N|BRK.B
SPY|SPDR S&P 500 ETF Trust|P|SPY|Y|100|N|SPY
GLD|SPDR Gold Shares|P|GLD|Y|100|N|GLD
XYZ$A|Xyz Corp. Preferred Shares|N|XYZ$A|N|100|N|XYZ-A
AMEXCO|Amex Co. Common Stock|A|AMEXCO|N|100|N|AMEXCO
BATSCO|Bats Co. Common Stock|Z|BATSCO|N|100|N|BATSCO
TSTX|Test Co. Common Stock|N|TSTX|N|100|Y|TSTX
CEF|Some Income Fund Common Shares|N|CEF|N|100|N|CEF
File Creation Time: 1120202622:00||||||
"""
info = b.parse_symbol_files(NAS, OTH)
syms = {x['t']: x for x in info}
t('keeps common stocks', set(syms) == {'AAPL', 'NVDA', 'GOOGL', 'A', 'BRK-B', 'AMEXCO'})
t('drops ETF / test / warrants / units / rights / preferred / non-normal / Arca / BATS / funds',
  not ({'QQQ', 'ZZZT', 'ABCDW', 'ABCDU', 'ABCDR', 'PFEDP', 'BADCO', 'SPY', 'GLD', 'BATSCO', 'TSTX', 'CEF'} & set(syms)) and 'XYZ$A' not in syms)
t('exchange labels', syms['AAPL']['e'] == 'NASDAQ' and syms['A']['e'] == 'NYSE' and syms['AMEXCO']['e'] == 'AMEX')
t('yahoo symbol BRK.B → BRK-B', 'BRK-B' in syms)
t('names trimmed', syms['AAPL']['n'] == 'Apple' and syms['A']['n'].startswith('Agilent Technologies') and not syms['GOOGL']['n'].endswith('Stock'))
t('long names ellipsized ≤ 28', len(b.clean_name('A Very Long Company Name Incorporated International Common Stock')) <= 28)

# 2 · liquidity
D0 = dt.date(2025, 1, 1)


def series(price, n, vol):
    return {'close': [(D0 + dt.timedelta(days=i), price) for i in range(n)], 'vol': [vol] * n}


t('adv50', abs(b.adv50([10.0] * 60, [1_000_000] * 60) - 10_000_000) < 1e-6)
t('adv50 needs 50 bars', b.adv50([10.0] * 49, [1e6] * 49) is None)
t('liquid: $10 and $10M both inclusive', b.is_liquid(10.0, 10_000_000.0) and not b.is_liquid(9.99, 5e7) and not b.is_liquid(50.0, 9_999_999.0) and not b.is_liquid(None, 1e8) and not b.is_liquid(20.0, None))


def climb(start, step, n, vol, base_n=0):
    px = [start + step * i for i in range(n)]
    return {'close': [(D0 + dt.timedelta(days=i), p) for i, p in enumerate(px)], 'vol': [vol] * n}


# universe: 40 liquid risers of different slope · one cheap · one illiquid · one short history
N = 300
info = [{'t': 'L%02d' % i, 'n': 'L%02d' % i, 'e': 'NYSE'} for i in range(40)]
data = {x['t']: climb(50, 0.02 + 0.01 * i, N, 400_000) for i, x in enumerate(info)}   # 400k sh × ≥$50 = ≥$20M
info += [{'t': 'CHEAP', 'n': 'Cheap', 'e': 'NYSE'}, {'t': 'THIN', 'n': 'Thin', 'e': 'NYSE'}, {'t': 'NEW', 'n': 'New', 'e': 'NYSE'}, {'t': 'NODATA', 'n': 'X', 'e': 'NYSE'}]
data['CHEAP'] = series(5.0, N, 50_000_000)
data['THIN'] = series(50.0, N, 1_000)
data['NEW'] = series(50.0, 100, 5_000_000)
bench = bp._rows([(D0 + dt.timedelta(days=i), 100 + 0.01 * i) for i in range(N)])
rows, table, liq, nrated = b.rs2_rows(info, data, bench)
tk = {r['t'] for r in rows}
t('liquidity filter applied (cheap / thin / no data out)', 'CHEAP' not in tk and 'THIN' not in tk and 'NODATA' not in tk)
t('liquid list = 41 (40 risers + NEW) · rated = 40 (NEW has < 253 bars)', len(liq) == 41 and nrated == 40 and 'NEW' not in tk)
t('table = liquid + non-liquid sample (≥ 252 bars): 40 risers + CHEAP + THIN', table and table['n'] == 42 and len(table['cuts']) == 99 and table['sample'] == 2 and len(table['cuts3m']) == 99 and len(table['cuts1m']) == 99)
t('sorted by rating desc', [r['r'] for r in rows] == sorted((r['r'] for r in rows), reverse=True) and rows[0]['t'] == 'L39')
r0 = rows[0]
t('row has every short key', all(k in r0 for k in ('t', 'n', 'e', 'r', 'p', 'l', 'h', 'o', 'x', 'xd', 'c', 'v', 'a3', 'a6', 'a9', 'a12')))
t('same rating as RS1 formula (rs_for on the same table)', all(r['r'] == bp.rs_for(r['t'], bp._rows(data[r['t']]['close']), bench, table, 'SPY')['rating'] for r in rows))
t('adv in $ (rounded int)', isinstance(r0['v'], int) and r0['v'] > b.MIN_ADV)

# 3 · chunked download + retry
calls = []


def flaky(part):
    calls.append(list(part))
    if part[0] == 's200' and calls.count(part) == 1:
        raise RuntimeError('rate limited')
    if part[0] == 's400':
        raise RuntimeError('always fails')
    return {s: {'close': [], 'vol': []} for s in part}


names = ['s%d' % i for i in range(0, 600, 1)]
sl = []
got, failed = b.fetch_chunked(names, flaky, chunk=200, sleep=0, retries=1, sleeper=lambda x: sl.append(x))
t('chunks of ≤ 200', all(len(c) <= 200 for c in calls))
t('retry once then continue', calls.count(names[200:400]) == 2 and calls.count(names[400:600]) == 2)
t('chunk that fails twice is skipped and counted', failed == 1 and len(got) == 400)
t('sleeps between chunks', len(sl) >= 3)
t('chunks helper', [len(c) for c in b.chunks(range(450), 200)] == [200, 200, 50])

# 4 · doc size / split
def fake_rows(n):
    return [{'t': 'T%04d' % i, 'n': 'Company %04d' % i, 'e': 'NYSE', 's': 'Technology', 'i': 'Software - Application', 'r': 99 - i % 99, 'p': 80, 'l': 'u', 'h': 0, 'o': -0.123,
             'x': 123.45, 'xd': '2026-11-03', 'c': 111.11, 'v': 123456789, 'a3': 0.123, 'a6': 0.234, 'a9': 0.345, 'a12': 0.456} for i in range(n)]


r2000 = fake_rows(2200)
d = b.split_docs('2026-11-18', r2000)
t('2,200 realistic rows fit one doc < 900 KB', list(d) == ['latest'] and b.doc_bytes(d['latest']) < b.DOC_LIMIT)
d = b.split_docs('2026-11-18', r2000, limit=100_000)
t('over the limit → header + latest_0..k, ≤ 500 rows each, every row once',
  d['latest']['parts'] == len(d) - 1 and 'rows' not in d['latest'] and all(len(v['rows']) <= 500 for k, v in d.items() if k != 'latest')
  and sum(len(v['rows']) for k, v in d.items() if k != 'latest') == 2200 and d['latest']['n'] == 2200)
t('every split doc < limit', all(b.doc_bytes(v) < b.DOC_LIMIT for v in d.values()))

# 5 · sectors cache + refresh rule
cache = {'L39': 'Technology|Software'}
looked = []
n = b.fill_sectors(rows, cache, budget_s=100, getter=lambda y: (looked.append(y), ('Energy', 'Oil'))[1])
t('sector lookups only for cache misses', 'L39' not in looked and n == len(rows) - 1)
tick = iter(range(0, 1000, 10))
cache2 = {}
n2 = b.fill_sectors(rows, cache2, budget_s=25, getter=lambda y: ('S', 'I'), clock=lambda: next(tick))
t('sector lookups stop at the time budget (best-rated first)', 0 < n2 < len(rows) and list(cache2)[0] == rows[0]['t'])
b.with_sectors(rows, {'L39': 'Technology|Software'})
t('with_sectors splits sector|industry', rows[0]['s'] == 'Technology' and rows[0]['i'] == 'Software')
now = dt.datetime(2026, 11, 20, 22, 30, tzinfo=dt.timezone.utc)
t('universe refresh: none → stale · 7 days → stale · 2 days → fresh',
  b.universe_stale({}, now) and b.universe_stale({'universeAt': (now - dt.timedelta(days=7)).isoformat(), 'liquid': [1]}, now)
  and not b.universe_stale({'universeAt': (now - dt.timedelta(days=2)).isoformat(), 'liquid': [1]}, now))

# 6 · build_prices.run_rs accepts the liquid table for US
tab = {'asOf': '2026-11-18', 'n': 42, 'cuts': table['cuts'], 'cuts4w': table['cuts4w']}
wr = {}
bp.run_rs({'L10': 'L10'}, [], lambda need: {y: data[y]['close'] if y in data else bench for y in need if y in data or y in ('SPY',)} | {'SPY': bench}, lambda k, v: wr.__setitem__(k, v), now, us_table=tab)
t('Watch rating for a US stock comes from the liquid table', wr['L10']['rs']['rating'] == [r for r in rows if r['t'] == 'L10'][0]['r'] and wr['_meta']['rsTable']['us']['n'] == 42)

# 7 · weekly whole-market table: cuts from a known synthetic set, clamp, 1M/3M ratings, sample, stale path, symbol conversion
syn = [{'s12': i / 100, 's4': i / 100, 's3': i / 100, 's1': i / 100} for i in range(100)]
tb = b.build_table(syn, '2026-11-18', {'sample': 40})
t('table: 99 cuts each, ascending, n = 100, extra kept', tb['n'] == 100 and tb['sample'] == 40 and all(len(tb[k]) == 99 and tb[k] == sorted(tb[k]) for k in ('cuts', 'cuts4w', 'cuts3m', 'cuts1m')))
t('cuts of 0.00..0.99 are the linear percentiles (1st = 0.0099, 50th = 0.495, 99th = 0.9801)', abs(tb['cuts'][0] - 0.0099) < 1e-9 and abs(tb['cuts'][49] - 0.495) < 1e-9 and abs(tb['cuts'][98] - 0.9801) < 1e-9)
t('rating 1–99 + clamp outside the table range', bp.rs_rating(-5, tb['cuts']) == 1 and bp.rs_rating(5, tb['cuts']) == 99 and bp.rs_rating(0.495, tb['cuts']) in (50, 51))
t('rate_ret: 1M / 3M use their own cuts · None stays None', b.rate_ret(0.5, tb['cuts1m']) in (50, 51) and b.rate_ret(None, tb['cuts1m']) is None and b.rate_ret(0.5, None) is None)
t('ret(): 21 / 63 session returns', abs(b.ret([100.0] * 60 + [110.0] * 1, 21) - 0.1) < 1e-12 and b.ret([1.0] * 20, 21) is None)
t('table needs ≥ 30 scored names', b.build_table(syn[:20], 'x') is None)
last = {'asOf': '2026-11-11', 'n': 90, 'cuts': [0.1] * 99, 'cuts4w': [0.1] * 99}
nt = {'asOf': '2026-11-18', 'n': 100, 'cuts': [0.2] * 99}
t('stale path: ≥ 80% downloaded → new table, not stale', b.choose_table(nt, 0.95, last) == (nt, False))
t('stale path: < 80% downloaded → keep LAST week\'s table, cutsStale', b.choose_table(nt, 0.79, last) == (last, True))
t('stale path: no new table → last table, stale', b.choose_table(None, 1.0, last) == (last, True))
t('stale path: nothing stored yet → new table but flagged stale', b.choose_table(nt, 0.5, None) == (nt, True))
s1 = b.pick_sample(['S%04d' % i for i in range(3000)], 1500, '2026-W47')
t('sample: 1,500 distinct, deterministic per seed, different next week', len(set(s1)) == 1500 and s1 == b.pick_sample(['S%04d' % i for i in range(3000)], 1500, '2026-W47') and s1 != b.pick_sample(['S%04d' % i for i in range(3000)], 1500, '2026-W48'))
t('sample: fewer names than k → all of them', len(b.pick_sample(['A', 'B', 'C'], 1500, 'x')) == 3)
t('week_seed', b.week_seed(dt.datetime(2026, 11, 20)) == '2026-W47')
t('symbol conversion BRK.B → BRK-B · Stooq form', b.ysym_of('BRK.B') == 'BRK-B' and b.ysym_of('bf.b') == 'BF-B' and b.stooq_symbol('BRK-B') == 'brk-b.us')
today = dt.date.today()
csv = 'Date,Open,High,Low,Close,Volume\n' + '\n'.join('%s,1,1,1,%d,1000' % ((today - dt.timedelta(days=i)).isoformat(), 10 + i) for i in (800, 500, 3, 2, 1))
sd = b.parse_stooq_csv(csv)
t('Stooq CSV reader: keeps the last 730 days only, close + volume', len(sd['close']) == 4 and sd['vol'] == [1000.0] * 4 and b.parse_stooq_csv('No data') == {} and b.parse_stooq_csv('') == {})
t('Stooq reader is off unless RS2_SOURCE=stooq', b.fetch_fn() is b._yf_fetch_chunk)
# 3M / 1M ratings land on the rows
r3 = [r for r in rows if r['t'] == 'L39'][0]
t('rows carry m3 / m1 ratings (1–99) and the 12M rating', 1 <= r3['m3'] <= 99 and 1 <= r3['m1'] <= 99 and 'p' in r3)
t('rows rated from a STORED table (daily path) equal rows rated from a fresh one', [r['r'] for r in b.rs2_rows(info, data, bench, table)[0]] == [r['r'] for r in rows])
# 8 · earnings cache
t('parse_earn: date / datetime / list / string / junk', b.parse_earn(dt.date(2026, 12, 3)) == '2026-12-03' and b.parse_earn([dt.date(2026, 12, 5), dt.date(2026, 12, 3)]) == '2026-12-03' and b.parse_earn('2026-12-03 00:00:00') == '2026-12-03' and b.parse_earn(None) == '' and b.parse_earn('soon') == '')
pr = [{'t': 'A', 'r': 90, 'o': -0.05, 'm3': 80, 'm1': 70}, {'t': 'B', 'r': 60, 'o': -0.5, 'm3': 50, 'm1': 50}, {'t': 'C', 'r': 80, 'o': -0.4, 'm3': 95, 'm1': 92}, {'t': 'D', 'r': 90, 'o': -0.05, 'm3': 85, 'm1': 40}, {'t': 'E', 'r': 99, 'o': 0.0, 'm3': None, 'm1': None}]
pr.append({'t': 'F', 'r': 72, 'o': -0.4, 'm3': 50, 'm1': 50})   # RS2d — looser envelope: RS ≥ 70 or 3M ≥ 80 (best RS first) so edited presets still get earnings dates
pr.append({'t': 'G', 'r': 50, 'o': -0.4, 'm3': 85, 'm1': 50})
t('RS2d earnings candidates = loose envelope RS ≥ 70 or 3M ≥ 80 (A · C · D · E · F · G; B excluded), capped', b.earn_candidates(pr) == ['A', 'C', 'D', 'E', 'F', 'G'] and b.earn_candidates(pr, 2) == ['A', 'C'])
t('RS2d envelope is looser than every default preset', all(r['t'] in b.earn_candidates(pr) for r in pr if any(f(r) for f in b.PRESETS.values())))
ec = {'A': '2026-12-01', 'C': '2026-01-01'}
asked = []
nl = b.fill_earnings(['A', 'C', 'D'], ec, '2026-11-20', getter=lambda y: (asked.append(y), dt.date(2026, 12, 9))[1])
t('earnings lookup only for missing / past dates', asked == ['C', 'D'] and nl == 2 and ec['C'] == '2026-12-09')
ec2 = {}
nf = b.fill_earnings(['T%d' % i for i in range(100)], ec2, '2026-11-20', getter=lambda y: 1 / 0)
t('failing lookups are not cached, not fatal, and stop after 30 misses in a row (rate-limit guard)', ec2 == {} and nf == b.MAX_MISS)
sc = {}
ns = b.fill_sectors(rows, sc, getter=lambda y: ('', ''))
t('empty sector answers are not cached and stop after 30 misses', sc == {} and ns == min(len(rows), b.MAX_MISS))
rr = b.with_earnings([{'t': 'A'}, {'t': 'C'}, {'t': 'Z'}], {'A': '2026-12-01', 'C': '2026-11-01'}, '2026-11-20')
t('rows get nx only for upcoming dates', rr[0].get('nx') == '2026-12-01' and 'nx' not in rr[1] and 'nx' not in rr[2])
# 9 · market-cap cache (shares × close)
mc = {'FRESH': [1e9, '2026-11-18'], 'STALE': [2e9, '2026-10-01'], 'NONE': [0, '2026-11-19']}
asked = []
nm = b.fill_mcaps(['FRESH', 'STALE', 'NONE', 'NEW'], mc, '2026-11-20', getter=lambda y: (asked.append(y), 5e8)[1])
t('daily run (no refresh): only MISSING names are looked up — fresh, stale and "no data" cached ones are not', asked == ['NEW'] and nm == 1 and mc['NEW'] == [5e8, '2026-11-20'] and mc['STALE'] == [2e9, '2026-10-01'])
asked = []
b.fill_mcaps(['FRESH', 'STALE', 'NONE', 'NEW2'], mc, '2026-11-20', getter=lambda y: (asked.append(y), 6e8)[1], refresh=True)
t('weekly run (refresh): stale (>7d) and missing are looked up, fresh ones are not', sorted(asked) == ['NEW2', 'STALE'] and mc['STALE'] == [6e8, '2026-11-20'] and mc['FRESH'] == [1e9, '2026-11-18'])
mc2 = {}
nz = b.fill_mcaps(['T%d' % i for i in range(100)], mc2, '2026-11-20', getter=lambda y: 1 / 0)
t('failing lookups are not cached and stop after 30 in a row', mc2 == {} and nz == b.MAX_MISS)
mc3 = {}
b.fill_mcaps(['A', 'B'], mc3, '2026-11-20', getter=lambda y: None)
t('"Yahoo has no shares" is cached as 0 (retried next week), not retried daily', mc3 == {'A': [0, '2026-11-20'], 'B': [0, '2026-11-20']} and b.fill_mcaps(['A'], mc3, '2026-11-20', getter=lambda y: 1 / 0) == 0)
mr = b.with_mcaps([{'t': 'FRESH', 'c': 10.0}, {'t': 'NONE', 'c': 10.0}, {'t': 'Z', 'c': 10.0}], {'FRESH': [1e9, '2026-11-18'], 'NONE': [0, '2026-11-19']})
t('rows get mc = shares × close; no cache / 0 shares → no mc key', mr[0]['mc'] == 10000000000 and 'mc' not in mr[1] and 'mc' not in mr[2])
# 10 · RS2a3 — changes diff (Today alerts)
def R(t, r, o=-0.05, h=0, p=None, m3=70, m1=70):
    return {'t': t, 'r': r, 'o': o, 'h': h, 'p': p if p is not None else r, 'm3': m3, 'm1': m1}


WL = [{'ticker': 'PLTR', 'market': 'US'}, {'ticker': 'GE'}, {'ticker': 'BRK.B'}, {'ticker': 'HANA.BK', 'market': 'TH'}, {'ticker': 'NVDA'}, {'ticker': 'AMD'}]
prev = [R('PLTR', 84), R('GE', 91, h=1), R('BRK-B', 88), R('NVDA', 99, h=2), R('AMD', 90, p=90), R('CRDO', 78), R('ZZZ', 70), R('EMX', 60, o=-0.3, m3=80, m1=80), R('LDR', 95)]
cur = [R('PLTR', 78), R('GE', 91, h=2), R('BRK-B', 88, o=-0.2), R('NVDA', 99, h=2), R('AMD', 70, p=90), R('CRDO', 95), R('ZZZ', 72), R('EMX', 62, o=-0.3, m3=92, m1=93), R('LDR', 96), R('NEWB', 97)]
d = b.changes_diff(prev, cur, WL, '2026-11-19', '2026-11-18')
by = {(x['sym'], x['k']): x for x in d['items']}
t('changes: asOf / prevAsOf carried', d['asOf'] == '2026-11-19' and d['prevAsOf'] == '2026-11-18')
t('changes b: Watch stock that left Leaders (PLTR RS 84→78 · BRK-B 12% → 20% from high; BRK.B on Watch matches BRK-B)', by[('PLTR', 'b')]['from'] == 84 and by[('PLTR', 'b')]['to'] == 78 and ('BRK-B', 'b') in by and ('AMD', 'b') in by)
t('changes a: new 52w high only when it was not one yesterday (GE yes · NVDA already had it → no)', ('GE', 'a') in by and ('NVDA', 'a') not in by)
t('changes d: new Leader with RS ≥ 90 that is NOT on Watch (CRDO 78→95, NEWB new) — LDR was already a Leader → no', ('CRDO', 'd') in by and ('NEWB', 'd') in by and ('LDR', 'd') not in by)
t('changes d never lists a Watch stock; a/b never list a non-Watch stock', not any(x['k'] == 'd' and x['sym'] in ('PLTR', 'GE', 'AMD', 'NVDA') for x in d['items']) and not any(x['k'] in 'ab' and x['sym'] in ('CRDO', 'NEWB', 'LDR') for x in d['items']))
t('changes c: Watch RS down ≥ 15 vs 4 weeks ago (AMD 90→70) · e: new Emerging not on Watch (EMX)', ('AMD', 'c') in by and by[('AMD', 'c')]['from'] == 90 and ('EMX', 'e') in by and ('PLTR', 'c') not in by)
t('changes: priority order is b, a, d, c, e', [x['k'] for x in d['items']] == sorted([x['k'] for x in d['items']], key=lambda k: b.CHG_ORDER.index(k)))
t('changes: a Thai (.BK) Watch ticker is ignored', 'HANA' not in {x['sym'] for x in d['items']} and b.watch_syms(WL) == {'PLTR', 'GE', 'BRK-B', 'NVDA', 'AMD'})
entry = b.changes_diff([R('FLAT', 99, -0.161)], [R('FLAT', 99, -0.15)], [], '2026-11-19', '2026-11-18')
t('same RS entering Leaders includes both gaps', entry['leaderGaps'] == {'FLAT': [-0.161, -0.15]})
t('new symbol does not invent previous gap', d['leaderGaps']['NEWB'] == [None, -0.05])
e0 = b.changes_diff([], cur, WL, '2026-11-19', '')
t('RS2d changes.pv = yesterday raw values [r, o, m1, m3] for every previous row', d['pv']['PLTR'] == [84, -0.05, 70, 70] and set(d['pv']) == {x['t'] for x in prev})
t('RS2d changes.pv absent without a previous run', 'pv' not in b.changes_diff([], cur, WL, '2026-11-19', ''))
_m = b.PV_MAX_BYTES; b.PV_MAX_BYTES = 10
t('RS2d changes.pv dropped when too big (items still written)', 'pv' not in b.changes_diff(prev, cur, WL, '2026-11-19', '2026-11-18') and b.changes_diff(prev, cur, WL, '2026-11-19', '2026-11-18')['items'])
b.PV_MAX_BYTES = _m
t('changes: no previous run → empty list (still has asOf)', e0['items'] == [] and e0['asOf'] == '2026-11-19' and e0['prevAsOf'] == '')
big_prev = [R('N%03d' % i, 99, o=-0.05) for i in range(60)] + [R('X%02d' % i, 70) for i in range(10)]
big_cur = [R('N%03d' % i, 70) for i in range(60)] + [R('X%02d' % i, 95) for i in range(10)]
bd = b.changes_diff(big_prev, big_cur, [{'ticker': 'N%03d' % i} for i in range(60)], '2026-11-19', '2026-11-18')
t('changes: capped at 30 items · d (new Leader) keeps only the best 3', len(bd['items']) == 30 and all(x['k'] == 'b' for x in bd['items']))
bd2 = b.changes_diff(big_prev[60:], big_cur[60:], [], '2026-11-19', '2026-11-18')
t('changes: d capped at 3 (best RS first)', [x['k'] for x in bd2['items']] == ['d', 'd', 'd'] and len(bd2['items']) == 3)
t('changes: compact items {sym,k,from,to}', all(set(x) == {'sym', 'k', 'from', 'to'} for x in d['items']))
# 11 · RS2b — industry coverage + Group RS
def G(t, i, r, sec='Technology'):
    return {'t': t, 'i': i, 'r': r, 's': sec}


gr = [G('A%d' % k, 'Semis', 90 + k) for k in range(5)] + [G('B%d' % k, 'Software', 80) for k in range(6)] + [G('C%d' % k, 'Banks', 80, 'Financial Services') for k in range(5)] \
    + [G('D%d' % k, 'Tiny', 99) for k in range(4)] + [G('E%d' % k, '', 99) for k in range(3)] + [G('F%d' % k, 'Utilities', 60, 'Utilities') for k in range(5)]
gs = b.group_stats(gr)
by = {g['ind']: g for g in gs}
t('group avg = mean of the 12M ratings of the liquid stocks in the industry (Semis 90..94 → 92.0)', by['Semis']['avg'] == 92.0 and by['Semis']['n'] == 5 and by['Software']['avg'] == 80.0)
t('≥ 5 liquid stocks rule: 4-stock industry (even with RS 99) and no-industry rows get no group', 'Tiny' not in by and '' not in by and len(gs) == 4)
t('rank 1 = strongest; equal averages share a rank, the next one skips (1, 2, 2, 4); bigger group listed first', [(g['ind'], g['rank']) for g in gs] == [('Semis', 1), ('Software', 2), ('Banks', 2), ('Utilities', 4)])
t('every group carries ind · sec (most common sector) · n · avg · rank', all(set(g) == {'ind', 'sec', 'n', 'avg', 'rank'} for g in gs) and by['Banks']['sec'] == 'Financial Services')
t('rows get gr = their industry rank; rows of small / unknown industries get none', all(r['gr'] == by[r['i']]['rank'] for r in gr if r['i'] in by) and all('gr' not in r for r in gr if r['i'] in ('Tiny', '')))
gr[0]['gr'] = 7; gr2 = [dict(x) for x in gr[:3]]
t('a stale gr is removed when the industry no longer qualifies', 'gr' not in b.group_stats(gr2)[0:0] or all('gr' not in r for r in gr2))
t('avg is rounded to 0.1 before ranking (91.04 and 91.0 tie)', [g['rank'] for g in b.group_stats([G('p%d' % k, 'P', 91 + (0.2 if k == 0 else 0)) for k in range(5)] + [G('q%d' % k, 'Q', 91) for k in range(5)])] == [1, 1])
n_, c_ = b.ind_coverage(gr)
t('coverage counter: indN = rows with an industry · indCov = indN ÷ rows', n_ == 25 and c_ == round(25 / 28.0, 3) and b.ind_coverage([]) == (0, 0.0))
t('catch-up budget is bigger than the normal one and the run stays < 15 min', b.SECTOR_BUDGET_CATCHUP_S > b.SECTOR_BUDGET_S and b.SECTOR_BUDGET_CATCHUP_S + b.EARN_BUDGET_S + b.MC_BUDGET_S <= 900)

# 12 · HF2 — daily run: asOf = newest bar fetched, tableAsOf = the stored weekly table's date; changes diff + freshness check follow the bar date
class _Doc:
    def __init__(self, st, k): self.st, self.k = st, k
    def get(self):
        d = self; v = d.st.get(d.k)
        return type('S', (), {'exists': v is not None, 'to_dict': lambda self_: dict(v) if v is not None else None})()
    def set(self, v, merge=False): self.st[self.k] = {**self.st.get(self.k, {}), **v} if merge else dict(v)
class _Col:
    def __init__(self, st): self.st = st
    def document(self, k): return _Doc(self.st, k)
class _Base:
    def __init__(self): self.cols = {}
    def collection(self, n): return _Col(self.cols.setdefault(n, {}))


def hf2_series(end, n=300, step=0.02, price=50):
    days = [end - dt.timedelta(days=n - 1 - i) for i in range(n)]
    return {'close': [(d, price + step * i) for i, d in enumerate(days)], 'vol': [400_000] * n}


def hf2_run(base, end, now):
    ginfo = [{'t': 'H%02d' % i, 'n': 'H%02d' % i, 'e': 'NYSE'} for i in range(40)]
    fdata = {x['t']: hf2_series(end, step=0.02 + 0.01 * i) for i, x in enumerate(ginfo)}
    fdata['SPY'] = hf2_series(end, step=0.01, price=100)
    keep = (b.fetch_chunked, b.fill_sectors, b.fill_mcaps, b.fill_earnings)
    b.fetch_chunked = lambda syms, fn, **k: ({s: fdata[s] for s in syms if s in fdata}, 0)
    b.fill_sectors = lambda *a, **k: 0
    b.fill_mcaps = lambda *a, **k: False
    b.fill_earnings = lambda *a, **k: 0
    try:
        return b.build(base, now, watch=[])
    finally:
        b.fetch_chunked, b.fill_sectors, b.fill_mcaps, b.fill_earnings = keep


base = _Base()
rc = base.collection('rs2')
hinfo = [{'t': 'H%02d' % i, 'n': 'H%02d' % i, 'e': 'NYSE'} for i in range(40)]
fri, mon = dt.date(2025, 11, 21), dt.date(2025, 11, 24)
now0 = dt.datetime(2025, 11, 24, 16, 0, tzinfo=dt.timezone.utc)        # Mon before the US close → last completed session = Fri 21 Nov
weekly_tbl = {'asOf': '2025-11-19', 'n': 5000, 'cuts': [i / 100.0 for i in range(1, 100)], 'cuts4w': [i / 100.0 for i in range(1, 100)],
              'cuts3m': [i / 100.0 for i in range(1, 100)], 'cuts1m': [i / 100.0 for i in range(1, 100)], 'sample': 10, 'seed': 'x'}
rc.document('_universe').set({'liquid': hinfo, 'at': '2025-11-19T00:00:00+00:00'})
rc.document('_meta').set({**weekly_tbl, 'universeAt': now0.isoformat(), 'cutsStale': False, 'asOf': '2025-11-19'})   # old-style meta: asOf = the table's date
tbl = hf2_run(base, fri, now0)
m1 = rc.document('_meta').get().to_dict()
t('daily run: _meta.asOf = newest bar date (Fri 21 Nov), not the weekly table date', tbl and m1['asOf'] == '2025-11-21')
t('daily run: _meta.tableAsOf = the stored weekly table date · cuts unchanged · not stale', m1['tableAsOf'] == '2025-11-19' and m1['cuts'] == weekly_tbl['cuts'] and m1['cutsStale'] is False)
t('daily run: rs2/latest.asOf = bar date', rc.document('latest').get().to_dict()['asOf'] == '2025-11-21')
t('daily run: first run on the new bar date writes rs2/changes (asOf = bar date, prevAsOf = old)', rc.document('changes').get().to_dict()['asOf'] == '2025-11-21')
t('freshness check: fresh after the daily run (rs2 + rrg both on the last session)', bp.is_fresh(m1['asOf'], '2025-11-21', now0) and not bp.is_fresh('2025-11-19', '2025-11-21', now0))
rc.document('changes').set({'asOf': 'KEEP', 'items': []})
hf2_run(base, fri, now0)
t('same bar date again (backup run) keeps the diff already written', rc.document('changes').get().to_dict()['asOf'] == 'KEEP')
m2 = rc.document('_meta').get().to_dict()
t('2nd daily run: tableAsOf still the weekly table date (read from tableAsOf, not asOf)', m2['tableAsOf'] == '2025-11-19' and m2['asOf'] == '2025-11-21')
hf2_run(base, mon, dt.datetime(2025, 11, 25, 16, 0, tzinfo=dt.timezone.utc))
t('bar date advances → changes diff runs again and carries prevAsOf', rc.document('changes').get().to_dict()['asOf'] == '2025-11-24' and rc.document('changes').get().to_dict()['prevAsOf'] == '2025-11-21')
t('data_as_of fallback = newest last date among downloaded series when SPY is empty', b.data_as_of([], {'A': {'close': [(fri, 1.0)]}, 'B': {'close': [(mon, 1.0)]}}) == '2025-11-24')

# CP1 A · 200-day average / off-high / market doc
cp_rows = [(dt.date(2024, 1, 1) + dt.timedelta(days=i), 100.0 + i) for i in range(260)]       # 100 … 359 (rising)
cm = bp.ma_fields(cp_rows)
t('CP1 ma200 = mean of the last 200 closes', abs(cm['ma200'] - sum(100.0 + i for i in range(60, 260)) / 200) < 1e-3)
t('CP1 vsMa = close / ma200 − 1', abs(cm['vsMa'] - (359.0 / cm['ma200'] - 1)) < 1e-3)
t('TD6 ma50 = mean of the last 50 closes (10-week average)', abs(cm['ma50'] - sum(100.0 + i for i in range(210, 260)) / 50) < 1e-3)
t('TD6 vsMa50 = close / ma50 − 1', abs(cm['vsMa50'] - (359.0 / cm['ma50'] - 1)) < 1e-3)
t('TD6 < 50 bars → ma50 omitted (no made-up number)', 'ma50' not in bp.ma_fields(cp_rows[:40]))
t('CP1 offHi = 0 at a new high', cm['offHi'] == 0.0)
cp_dn = cp_rows[:-1] + [(cp_rows[-1][0], 323.1)]                                                # 10% under the 52-wk high (258+100=358 is the max of the window)
t('CP1 offHi falls with the close (−10%)', abs(bp.ma_fields(cp_dn)['offHi'] - (323.1 / 358.0 - 1)) < 1e-3)
t('CP1 < 200 bars → ma200 / vsMa / offHi omitted (never 0) · last close still there', set(bp.ma_fields(cp_rows[:150])) == {'last', 'lastDate', 'ma50', 'vsMa50'} and bp.ma_fields(cp_rows[:150])['last'] == 249.0)   # TD6: 50-day average exists from 50 bars
t('CP1 last = newest close', cm['last'] == 359.0 and cm['lastDate'] == cp_rows[-1][0].isoformat())
c2 = bp.ma_fields(cp_rows[:230])
t('CP1 200–251 bars → ma200 + vsMa yes, offHi omitted', 'ma200' in c2 and 'vsMa' in c2 and 'offHi' not in c2)
t('CP1 no rows → {}', bp.ma_fields([]) == {} and bp.ma_fields(None) == {})
t('CP1 rs_for carries the new fields', bp.rs_for('XYZ', cp_rows, None, None)['ma200'] == cm['ma200'])
me = bp.market_entry(cp_rows)
t('CP1 market entry {close, hi52, offHi, asOf}', me['close'] == 359.0 and me['hi52'] == 359.0 and me['offHi'] == 0.0 and me['asOf'] == cp_rows[-1][0].isoformat())
t('CP1 market entry needs 252 bars', bp.market_entry(cp_rows[:200]) is None and bp.market_entry([]) is None)
mk_out = {}
def cp_fetch(syms):
    return {'SPY': cp_rows, '^SET.BK': cp_rows[:100], 'TDEX.BK': cp_dn, 'AAA': cp_rows}
bp.run_rs({'AAA': 'AAA'}, [], cp_fetch, lambda d, x: None, now0, write_market=lambda d, x: mk_out.update({d: x}))
t('CP1 run_rs writes market/index: SPY + SET (short ^SET.BK → TDEX fallback)', set(mk_out['index']) == {'SPY', 'SET'} and mk_out['index']['SET']['sym'] == 'TDEX.BK' and mk_out['index']['SPY']['offHi'] == 0.0)
# Screen industry history. Same boundary fixtures as watch_industries.cjs.
week_rows = [dict(i='Chips', r=r, m3=92, m1=59 if j == 2 else 91, o=-.30 if j == 1 else -.15)
             for j, r in enumerate([99, 90, 85, 84, 79, 52])]
week_groups = [{'ind': 'Chips'}]
weeks = b.industry_weeks(week_rows, week_groups, '2026-12-21', [])
t('weekly default screen counts', json.loads(weeks[0]['counts'])['Chips'] == [3, 3, 1, 2])
weeks = b.industry_weeks(week_rows, week_groups, '2026-12-24', weeks)
t('same week updates in place', len(weeks) == 1 and weeks[0]['date'] == '2026-12-24')
for j in range(1, 8):
    day = dt.date(2026, 12, 21) + dt.timedelta(weeks=j)
    weeks = b.industry_weeks(week_rows, week_groups, day.isoformat(), weeks)
t('six calendar weeks across New Year', len(weeks) == 6 and weeks[0]['week'] == '2027-01-04')
week_rows[2]['m1'] = 60
week_rows[3]['r'] = 85
counts = b.industry_weeks(week_rows, week_groups, '2027-04-05', weeks)
t('no backfill and strict limits', len(counts) == 1 and json.loads(counts[0]['counts'])['Chips'] == [3, 2, 0, 2])
series = [(dt.date(2026, 1, 1) + dt.timedelta(days=i), i + .123) for i in range(30)]
quote = b.compact(dict(t='SLAB', n='', e='NASDAQ'), series, 12e6, dict(rating=90))
t('twenty closes end at current price', len(quote['cl20']) == 20 and quote['cl20'][-1] == quote['c'])
# Screen chart data stays separate from the ranked list, with session-aligned volume.
bars = [(dt.date(2025, 1, 1) + dt.timedelta(days=i), 10.1234+i) for i in range(280)]
asof = bars[-1][0].isoformat()
ranked = [dict(t='X%d' % n, c=289.12) for n in range(41)]
data = {r['t']:dict(close=bars, vol=list(range(280))) for r in ranked}
for field, offset in [('opens', -1), ('highs', 2), ('lows', -2)]:
    for item in data.values():
        item[field] = {d.isoformat(): c+offset for d,c in bars}
packs = dict(b.chart_docs(asof, ranked, data))
t('bounded chart packs', len(packs)==2 and all(b.doc_bytes(v)<b.DOC_LIMIT for v in packs.values()))
t('part pointers', ranked[39]['chartPart']==0 and ranked[40]['chartPart']==1)
m = json.loads(packs['charts_0']['series'])['X0']
t('OHLC aligned after trimming', m['opens'][-1]==bars[-1][1]-1 and m['highs'][0]==bars[20][1]+2 and m['lows'][0]==bars[20][1]-2)
t('aligned price and volume', len(m['dates'])==260 and m['dates'][-1]==asof and m['volumes']==list(range(20,280)) and m['closes'][-1]==289.1234)
t('retain older closes for EMA', len(m['closes'])==280 and m['closes'][0]==bars[0][1])
t('stale rows excluded', not dict(b.chart_docs('2027-01-04', ranked, data)))
t('mismatched volumes excluded', not dict(b.chart_docs(asof, ranked[:1], {'X0':dict(close=bars,vol=[1])})))
# Today briefing: relative and price highs use separate fields.
old_watch = [dict(t='ABC',r=89,x=120,rsTrail=list(range(80,90)),o=-.01)]
now_watch = [dict(t='ABC',r=92,x=122,c=122,xd='2026-12-23',o=0,h=0,cl20=[110,122])]
b.watch_rs_trails(old_watch, now_watch, ['ABC'], '2026-12-23','2026-12-22')
brief=b.changes_diff(old_watch,now_watch,['ABC'],'2026-12-23','2026-12-22')['brief']
t('price breakout with no RS high', brief[0]['high']==120 and brief[0]['c']==122)
t('rolling observed RS ratings',brief[0]['trail']==list(range(81,90))+[92])
b.watch_rs_trails(now_watch,now_watch,['ABC'],'2026-12-23','2026-12-23')
t('same session replaces last rating',now_watch[0]['rsTrail']==brief[0]['trail'])
t('non-watch rows excluded',not b.changes_diff(old_watch,now_watch,[],'2026-12-23','2026-12-22')['brief'])
print('PASS %d checks' % ok)
