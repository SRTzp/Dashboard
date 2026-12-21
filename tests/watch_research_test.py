"""Offline checks. No network, credentials or live database."""
from pathlib import Path
import sys
import unittest
import datetime as dt
from unittest.mock import Mock,patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import watch_research as w

NOW=dt.datetime(2026,12,21,tzinfo=w.UTC)
class Fake:
    def __init__(self,s,now): pass
    def market(self): return dict(asOf='2026-12-18',earnings='2027-01-01',relativeVolume=1.5)
    def profile(self): return dict(description='Widgets')
    def news(self): return dict(items=[dict(title='New product',date='2026-12-15',summary='Launch',url='https://example.org')])
    def financial(self): return dict(quarters=[dict(end='2026-09-30',sales=30,eps=4,gross=15)],years=[])

class TestWatch(unittest.TestCase):
    def setUp(self):
        env=patch.dict(w.os.environ,{},clear=True)
        env.start()
        self.addCleanup(env.stop)
        self.ai=Mock(return_value=dict(source=0,impact='conditional',business='widgets'))
        self.item=dict(ticker='ABC',note='PRIVATE',hw={'confirmedAt':'PRIVATE'},watchOpinions={'core':{'note':'PRIVATE'}})
        self.first=w.refresh(self.item,NOW,Fake,self.ai)
        self.item['watchResearch']=self.first

    def test_daily(self):
        self.assertEqual(['market'],w.due(self.item,NOW+dt.timedelta(days=1)))
        self.assertEqual(w.due(self.item,NOW+dt.timedelta(days=8)),['market','financial','news'])
        self.assertNotIn('PRIVATE',str(self.ai.call_args))

    def test_restore(self):
        self.item['archived']=True
        self.assertIsNone(w.refresh(self.item,NOW+dt.timedelta(days=99),None,self.ai))
        self.item['archived']=False
        self.assertIsNone(w.refresh(self.item,NOW,None,self.ai))
        w.refresh(self.item,NOW+dt.timedelta(days=8),Fake,self.ai)
        self.ai.assert_called_once()

    def test_new_event(self):
        class Update(Fake):
            def news(self): return dict(items=[])
        data=w.refresh(self.item,NOW+dt.timedelta(days=8),Update,self.ai)
        self.assertEqual(2,self.ai.call_count)
        self.assertEqual(data['news']['items'],[])

    def test_failures(self):
        class Bad(Fake):
            def financial(self): raise TimeoutError
            def news(self): raise TimeoutError
        now=NOW+dt.timedelta(days=8)
        data=w.refresh(self.item,now,Bad,self.ai)
        self.assertEqual(data['financial'],self.first['financial'])
        self.assertEqual(data['checked']['news'],self.first['checked']['news'])
        self.item['watchResearch']=data
        self.assertFalse(w.due(self.item,now))
        self.assertEqual(w.due(self.item,now+dt.timedelta(hours=7)),['financial','news'])

    def test_ai_rejects_unknown_source(self):
        import types
        response=Mock()
        response.json.return_value={'status':'completed','output':[{'content':[{'type':'output_text',
            'text':'{"business":"Widgets","source":9,"impact":"unlinked"}'}]}]}
        post=Mock(return_value=response)
        with patch.dict(sys.modules,{'requests':types.SimpleNamespace(post=post)}),patch.dict(w.os.environ,{'WATCH_AI_MODEL':'test','OPENAI_API_KEY':'mock'}):
            self.assertRaises(ValueError,w.summarize,w.evidence(self.first))
            self.assertFalse(post.call_args.kwargs['json']['store'])
            self.assertNotIn('PRIVATE',post.call_args.kwargs['json']['input'])

    def test_no_stale_snapshot_write(self):
        db,snap=Mock(),Mock()
        snap.reference.update.side_effect=RuntimeError('concurrent archive')
        self.assertRaises(RuntimeError,w.commit,db,snap,self.first)
        snap.reference.update.assert_called_once()
        snap.reference.set.assert_not_called()

    def test_compare(self):
        r=w.periods({'2024-03-31':dict(eps=-1,sales=100),'2025-03-31':dict(eps=1,sales=110,gross=44),
                     '2026-06-30':dict(eps=1,sales=140)})
        self.assertEqual(r[1]['salesYoY'],10)
        self.assertEqual(r[1]['margin'],40)
        self.assertIsNone(r[1]['epsYoY'])
        self.assertIsNone(r[2]['salesYoY'])
        self.assertEqual(w.volume_ratio([(None,10)]*50+[(None,25)]),2.5)
        self.assertIsNone(w.volume_ratio([(None,10)]*50))

    def test_sec(self):
        def fact(v,end,form):
            return dict(val=v,start='2025-01-01',end=end,form=form,filed='2026-01-25')
        def series(unit):return dict(units={unit:[fact(100,'2025-12-31','10-K'),fact(72,'2025-09-30','10-Q')]})
        q,y=w.sec_rows({'facts':{'us-gaap':{'Revenues':series('USD'),'EarningsPerShareDiluted':series('USD/shares')}}})
        self.assertEqual(q['2025-12-31']['sales'],28)
        self.assertNotIn('eps',q['2025-12-31'])
        self.assertEqual(y['2025-12-31']['eps'],100)

    def test_conditional_update(self):
        db,snap=Mock(),Mock()
        w.commit(db,snap,self.first)
        db.write_option.assert_called_once_with(last_update_time=snap.update_time)
        snap.reference.update.assert_called_once_with({'watchResearch':self.first},option=db.write_option.return_value)
        snap.reference.set.assert_not_called()

    def test_inputs(self):
        self.assertEqual(w.symbol({'ticker':'PTT','market':'TH'}),'PTT.BK')
        self.assertEqual(w.symbol({'ticker':'BRK.B'}),'BRK-B')
        self.assertFalse(w.headlines([dict(content=dict(pubDate='2026-01-01T00:00:00Z',title='stale',canonicalUrl={'url':'https://example.org'}))],NOW))
        self.assertRaises(ValueError,w.symbol,{'ticker':'../foo'})
        self.assertNotIn('analysis',w.refresh({'ticker':'ABC'},NOW,Fake))

if __name__=='__main__': unittest.main()
