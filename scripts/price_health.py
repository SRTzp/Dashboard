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
    closes = result['indicators']['quote'][0]['close']
    days = [(dt.datetime.fromtimestamp(stamp, zone).date(), v)
            for stamp, v in zip(result['timestamp'], closes, strict=True) if v is not None]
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


def repair(symbols, now, read, fetch, save, sleep=time.sleep, fallback=None, issues=None):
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
            try:
                if not valid(read(symbol), date):
                    stage = 'fetch'
                    source = fallback if delay and fallback else fetch
                    bars = prices._rows(source(symbol))
                    bar = prices.portfolio_daily(bars, symbol, now)
                    if not valid(bar, date):
                        issues[symbol] = ('no bar' if not bar else 'suspect' if bar['suspect']
                                          else 'last bar ' + bar['date'])
                        continue
                    stage = 'save'
                    save(symbol, bar)
                    stage = 'readback'
                    if not valid(read(symbol), date):
                        issues[symbol] = 'readback mismatch'
                        continue
                pending.remove(symbol)
                issues.pop(symbol, None)
            except Exception as exc:
                issues[symbol] = stage + ' ' + type(exc).__name__
                # Public logs must not expose symbols or credentials.
                continue
    return not pending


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
    def read(sym):
        return (books.document(sym).get().to_dict() or {}).get('daily')

    @firestore.transactional
    def merge(tx, sym, bar):
        ref = books.document(sym)
        old = (ref.get(transaction=tx).to_dict() or {}).get('daily') or {}
        if valid(old, bar['date']) or str(old.get('date', '')) > bar['date']:
            return
        tx.set(ref, {'daily': bar, 'ySym': sym, 'at': firestore.SERVER_TIMESTAMP}, merge=True)

    def save(sym, bar):
        merge(db.transaction(), sym, bar)

    symbols = prices.pick_rs_tickers(records('coreCards'), records('watchlist'))
    now = dt.datetime.now(dt.timezone.utc)
    # yfinance writes the requested ticker to stderr on some provider errors.
    import contextlib
    issues = {}
    with open(os.devnull, 'w') as sink, contextlib.redirect_stderr(sink), contextlib.redirect_stdout(sink):
        ok = repair(symbols, now, read, prices._yf_fetch, save, fallback=lambda s: daily_chart(s, now), issues=issues)
    for issue in sorted({prices.rs_market(y) + ' ' + reason for y, reason in issues.items()}):
        print('Unresolved market:', issue)
    dates = prices.expected_sessions(now)
    if not ok or prices.expected_sessions(dt.datetime.now(dt.timezone.utc)) != dates:
        print('Incomplete daily prices. Retaining previous bars for unresolved quotes.')
        return 1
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
