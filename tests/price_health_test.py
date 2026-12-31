"""No network, Firebase credentials, or provider packages needed."""
import datetime as dt
import pathlib
import sys
import unittest
from unittest.mock import Mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'scripts'))
import price_health as health

NOW = dt.datetime(2026, 12, 31, 1, tzinfo=dt.timezone.utc)
BAR = {'date':'2026-12-30', 'close':105, 'suspect':False}
BARS = [('2026-12-29', 100), ('2026-12-30', 105)]


class Health(unittest.TestCase):
    def test_all_accounts_and_active_watch(self):
        syms = health.prices.pick_rs_tickers(
            [{'ticker':'AA','status':'open'}, {'ticker':'BB','market':'TH','status':'plan'}],
            [{'ticker':'CC'}, {'ticker':'AA'}, {'ticker':'DD','archived':True}])
        self.assertEqual(set(syms), {'AA','BB.BK','CC'})
        fetch, save, wait = Mock(), Mock(), Mock()
        self.assertTrue(health.repair(syms, NOW, lambda _:BAR, fetch, save, wait))
        for call in (fetch,save,wait):
            call.assert_not_called()

    def test_missing_only_and_read_back(self):
        db = {'A':BAR}
        fetch = Mock(side_effect=[TimeoutError(), BARS[:1], BARS])
        waits = []
        self.assertTrue(health.repair(['A','B.BK'],NOW,db.get,fetch,db.__setitem__,waits.append))
        self.assertEqual(db['B.BK'], BAR)
        self.assertEqual(waits, [30,90])
        self.assertEqual([c.args[0] for c in fetch.call_args_list], ['B.BK']*3)

    def test_no_false_green(self):
        for bars in ([], BARS[:1], BARS+[('2026-12-31',107)], [('2026-12-29',10),('2026-12-30',200)]):
            save=Mock()
            self.assertFalse(health.repair(['A'],NOW,lambda _:None,lambda _:bars,save,lambda _:None))
            self.assertEqual(save.call_count, 3 if len(bars)==3 else 0)
        self.assertFalse(health.repair([], NOW, None,None,None))
        for bad in (None, -1, True, float('nan')):
            self.assertFalse(health.valid(dict(BAR,close=bad), BAR['date']))

    def test_short_window_and_identity(self):
        import io, json
        from unittest.mock import patch
        data = {'meta':{'symbol':'A','currency':'USD'},
                'timestamp':[int(NOW.replace(day=day, hour=15).timestamp()) for day in (29,30)],
                'indicators':{'quote':[{'close':[100,105]}]}}
        def reply(*args, **kwargs):
            return io.StringIO(json.dumps({'chart':{'result':[data]}}))
        with patch('urllib.request.urlopen', reply):
            db, issues = {}, {}
            self.assertTrue(health.repair(['A'], NOW, db.get, lambda _:[], db.__setitem__,
                                          lambda _:None, lambda s:health.daily_chart(s,NOW), issues))
            self.assertEqual(db['A'], BAR)
            self.assertFalse(issues)
            with self.assertRaises(ValueError):
                health.daily_chart('OTHER', NOW)

    def test_missing_daily_requires_matching_regular_close(self):
        from unittest.mock import patch
        for date, hour in [(NOW.replace(day=30),21), (NOW.replace(month=11,day=27),18)]:
            close = date.replace(hour=hour).timestamp()
            now = date.replace(hour=23)
            for offset, delta, value, allowed in [(1,0,105,True),(0,300,105,False),
                                                  (60,0,105,False),(2,0,106,False),(-1,0,105,False)]:
                daily = {'timestamp':[close-2*86400,close], 'meta':{'regularMarketTime':close+offset,
                         'regularMarketPrice':105}, 'indicators':{'quote':[{'close':[100,None]}]}}
                tape = {'timestamp':[close+delta], 'indicators':{'quote':[{'close':[value]}]}}
                with patch.object(health,'chart',side_effect=[daily,tape]):
                    self.assertEqual((date.date(),105) in health.daily_chart('A',now),allowed)

    def test_range_backfill_and_merge(self):
        history = health.prices.PriceHistory(BARS, [
            (NOW.replace(day=d).date(),99,109,c) for d,c in [(29,100),(30,105)]])
        db = {'daily': BAR}
        def save(symbol, bar):
            db.update(health.price_patch(db, bar))
        self.assertTrue(health.repair(['A'],NOW,lambda _:db['daily'],lambda _:history,
                                      save, Mock(),needs_ranges=lambda *_: True))
        self.assertEqual(db, {'daily':BAR, 'brokerBars':[{'date':BAR['date'],'low':99,'high':109}]})
        merged = dict(BAR,brokerBars=db['brokerBars'])
        self.assertEqual(health.price_patch({},merged),db)
        self.assertFalse(health.price_patch({'daily':dict(BAR,date='2026-12-31')},merged))
        self.assertFalse(health.price_patch({'daily':dict(BAR,close=106)},merged))
        self.assertTrue(health.repair(['A'],NOW,lambda _:BAR,Mock(side_effect=TimeoutError()),
                                      save,Mock(),needs_ranges=lambda *_: True))

    def test_range_fallback(self):
        from unittest.mock import patch
        reply = {'timestamp':[NOW.replace(day=d,hour=15).timestamp() for d in (29,30)],
                 'indicators':{'quote':[{'low':[95,97],'high':[102,111],'close':[100,105]}]}}
        with patch.object(health, 'chart', return_value=reply):
            history = health.daily_chart('A',NOW)
            self.assertEqual(health.prices.broker_bars(history,'A',NOW),
                             [{'date':BAR['date'],'low':97,'high':111}])

    def test_market_boundaries(self):
        # SET holiday Dec 31, US early close Nov 27 and weekend.
        for day,hour,expected in [(27,18,'2026-11-25'),(27,19,'2026-11-27'),(29,19,'2026-11-27')]:
            now=NOW.replace(month=11,day=day,hour=hour)
            self.assertEqual(health.prices.expected_sessions(now)['us']['daily'], expected)
        dates=health.prices.expected_sessions(NOW.replace(hour=23))
        self.assertEqual(dates['th']['daily'],'2026-12-30')
        self.assertEqual(dates['us']['daily'],'2026-12-31')


if __name__=='__main__':
    unittest.main()
