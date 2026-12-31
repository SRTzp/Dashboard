"""Check actual completed daily bars independently of the full weekly / RS scan."""
import datetime as dt
import json
import os
import time

import build_prices as prices


def valid(bar, date):
    if not isinstance(bar, dict) or bar.get('date') != date or bar.get('suspect') is not False:
        return False
    value = bar.get('close')
    return type(value) in (int, float) and prices.check(value)[0]


def repair(symbols, now, read, fetch, save, sleep=time.sleep):
    """Retry only unresolved symbols. A successful provider call is not proof of persistence."""
    targets = prices.expected_sessions(now)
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
                continue
            try:
                if not valid(read(symbol), date):
                    bars = prices._rows(fetch(symbol))
                    bar = prices.portfolio_daily(bars, symbol, now)
                    if not valid(bar, date):
                        continue
                    save(symbol, bar)
                    if not valid(read(symbol), date):
                        continue
                pending.remove(symbol)
            except Exception:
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
    with open(os.devnull, 'w') as sink, contextlib.redirect_stderr(sink), contextlib.redirect_stdout(sink):
        ok = repair(symbols, now, read, prices._yf_fetch, save)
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
