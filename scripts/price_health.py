"""Check actual completed daily bars independently of the full weekly / RS scan."""
import datetime as dt
import json
import os
import time
import urllib.parse
import urllib.request
from zoneinfo import ZoneInfo

import build_prices as prices


def valid(bar, date):
    if not isinstance(bar, dict) or bar.get('date') != date or bar.get('suspect') is not False:
        return False
    value = bar.get('close')
    return type(value) in (int, float) and prices.check(value)[0]


def chart(symbol, interval):
    url = 'https://query1.finance.yahoo.com/v8/finance/chart/' + urllib.parse.quote(symbol, safe='') + '?range=5d&interval=' + interval
    req = urllib.request.Request(url, headers={'User-Agent':'Mozilla/5.0'})
    with urllib.request.urlopen(req, timeout=10) as response:
        result = json.load(response)['chart']['result'][0]
    th = symbol.endswith('.BK')
    meta = result['meta']
    if meta['symbol'].upper() != symbol or meta['currency'] != ('THB' if th else 'USD'):
        raise ValueError('Unexpected instrument')
    return result


def daily_chart(symbol, now):
    # Never relabel yesterday's bar or use extended-hours trading.
    result = chart(symbol, '1d')
    th = symbol.endswith('.BK')
    zone = ZoneInfo('Asia/Bangkok' if th else 'America/New_York')
    quote = result['indicators']['quote'][0]
    closes = quote['close']
    days = [(dt.datetime.fromtimestamp(stamp, zone).date(), v)
            for stamp, v in zip(result['timestamp'], closes, strict=True) if v is not None]
    if all(isinstance(quote.get(k), list) and len(quote[k]) == len(closes) for k in ('low', 'high')):
        days = prices.PriceHistory(days, [
            (dt.datetime.fromtimestamp(t, zone).date(), lo, hi, c)
            for t, lo, hi, c in zip(result['timestamp'], quote['low'], quote['high'], closes, strict=True)
        ])
    target = prices.us_sessions.last_completed_session(now)
    if th or any(d == target for d, _ in days) or not any(d < target for d, _ in days):
        return days
    # The calendar's cut includes a 15-minute reporting buffer. Require an
    # actual closing print at 16:00 ET (13:00 on shortened sessions).
    minute = prices.us_sessions.close_min(target) - 15
    close = dt.datetime.combine(target, dt.time(minute//60, minute%60), zone).timestamp()
    quote = result['meta']
    regular = quote.get('regularMarketPrice')
    if type(regular) not in (int, float) or not prices.check(regular)[0]:
        return days
    if not 0 <= quote.get('regularMarketTime', 0) - close < 60:
        return days
    tape = chart(symbol, '5m')
    for stamp, value in zip(tape['timestamp'], tape['indicators']['quote'][0]['close'], strict=True):
        if stamp == close and value is not None and abs(value - regular) < 0.005:
            days.append((target, regular))
            break
    return days


def repair(symbols, now, read, fetch, save, sleep=time.sleep, fallback=None, issues=None, needs_ranges=None):
    """Retry only unresolved symbols. A successful provider call is not proof of persistence."""
    targets = prices.expected_sessions(now)
    issues = {} if issues is None else issues
    pending = set(symbols)
    if not pending:
        return False
    for delay in (0, 30, 90):
        if not pending:
            break
        if delay:
            sleep(delay)
        for symbol in sorted(pending):
            market = prices.rs_market(symbol)
            date = targets[market]['daily']
            if market == 'th' and not prices.set_sessions.covered(int(date[:4])):
                issues[symbol] = 'calendar unavailable'
                continue
            stage = 'read'
            fresh = False
            try:
                fresh = valid(read(symbol), date)
                if not fresh or (needs_ranges and needs_ranges(symbol, date)):
                    stage = 'fetch'
                    source = fallback if delay and fallback else fetch
                    history = source(symbol)
                    bars = prices._rows(history)
                    bar = prices.portfolio_daily(bars, symbol, now)
                    if fresh and not valid(bar, date):
                        pending.remove(symbol)
                        issues.pop(symbol, None)
                        continue
                    if not valid(bar, date):
                        issues[symbol] = ('no bar' if not bar else 'suspect' if bar['suspect']
                                          else 'last bar ' + bar['date'])
                        continue
                    stage = 'save'
                    ranges = prices.broker_bars(history, symbol, now)
                    save(symbol, dict(bar, brokerBars=ranges) if ranges else bar)
                    stage = 'readback'
                    if not valid(read(symbol), date):
                        issues[symbol] = 'readback mismatch'
                        continue
                pending.remove(symbol)
                issues.pop(symbol, None)
            except Exception as exc:
                if fresh and stage in ('fetch', 'save'):
                    # A range backfill failure must not invalidate a verified close.
                    pending.remove(symbol)
                    issues.pop(symbol, None)
                    continue
                issues[symbol] = stage + ' ' + type(exc).__name__
                # Public logs must not expose symbols or credentials.
                continue
    return not pending


def price_patch(data, bar):
    # Never replace a newer daily bar, or change a valid close in a concurrent repair.
    old = data.get('daily') or {}
    if str(old.get('date', '')) > bar['date']:
        return {}
    daily = dict(bar)
    ranges = daily.pop('brokerBars', None)
    patch = {} if valid(old, bar['date']) else {'daily': daily}
    if ranges and (patch or old['close'] == daily['close']):
        patch['brokerBars'] = ranges
    return patch


def main():
    import firebase_admin
    from firebase_admin import credentials, firestore
    prices.set_sessions.refresh_calendar()
    prices.us_sessions.refresh_calendar()
    firebase_admin.initialize_app(credentials.Certificate(json.loads(os.environ['FIREBASE_SA'])))
    db = firestore.client()
    base = db.collection('users').document(os.environ['FIREBASE_UID'].strip())
    books = base.collection('prices')
    def records(name):
        return [doc.to_dict() or {} for doc in base.collection(name).stream()]
    cards = records('coreCards')
    portfolio = prices.pick_tickers(cards)
    range_dates = {}

    def read(sym):
        data = books.document(sym).get().to_dict() or {}
        ranges = data.get('brokerBars') or []
        range_dates[sym] = ranges[-1].get('date') if isinstance(ranges, list) and ranges and isinstance(ranges[-1], dict) else None
        return data.get('daily')

    def needs_ranges(sym, date):
        return sym in portfolio and range_dates.get(sym) != date

    @firestore.transactional
    def merge(tx, sym, bar):
        ref = books.document(sym)
        data = ref.get(transaction=tx).to_dict() or {}
        patch = price_patch(data, bar)
        if patch:
            tx.set(ref, dict(patch, ySym=sym, at=firestore.SERVER_TIMESTAMP), merge=True)

    def save(sym, bar):
        merge(db.transaction(), sym, bar)

    symbols = prices.pick_rs_tickers(cards, records('watchlist'))
    now = dt.datetime.now(dt.timezone.utc)
    # yfinance writes the requested ticker to stderr on some provider errors.
    import contextlib
    issues = {}
    with open(os.devnull, 'w') as sink, contextlib.redirect_stderr(sink), contextlib.redirect_stdout(sink):
        ok = repair(symbols, now, read, prices._yf_fetch, save, fallback=lambda s: daily_chart(s, now),
                    issues=issues, needs_ranges=needs_ranges)
    for issue in sorted({prices.rs_market(y) + ' ' + reason for y, reason in issues.items()}):
        print('Unresolved market:', issue)
    dates = prices.expected_sessions(now)
    if not ok or prices.expected_sessions(dt.datetime.now(dt.timezone.utc)) != dates:
        print('Incomplete daily prices. Retaining previous bars for unresolved quotes.')
        return 1
    missing = sum(needs_ranges(sym, dates[prices.rs_market(sym)]['daily']) for sym in portfolio)
    if missing:
        print('Portfolio instruments awaiting complete session ranges:', missing)
    label = 'SET ' + dates['th']['daily'] + ' US ' + dates['us']['daily']
    print('Verified ' + label)
    if os.getenv('GITHUB_OUTPUT'):
        with open(os.environ['GITHUB_OUTPUT'], 'a') as output:
            print('sessions=' + label, file=output)
    return 0


if __name__ == '__main__':
    try:
        raise SystemExit(main())
    except Exception as exc:
        print('Price check failed:', type(exc).__name__)
        raise SystemExit(1)
