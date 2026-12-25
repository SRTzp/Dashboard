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

    def test_chart_uses_only_completed_sessions(self):
        src=w.Sources.__new__(w.Sources)
        src.t='ABC'
        src.now=dt.datetime(2026,12,21,16,tzinfo=w.UTC)
        days=[dt.datetime(2026,12,d) for d in (17,18,21)]
        src.y=Mock()
        src.y.calendar={}
        src.y.history.return_value={'Volume':dict.fromkeys(days,100),
                                    'Open':dict(zip(days,[99,100,998])),
                                    'High':dict(zip(days,[103,104,1000])),
                                    'Low':dict(zip(days,[97,98,997])),
                                    'Close':dict(zip(days,[101,102,999]))}
        with patch.object(w,'volume_ratio',return_value=None):
            market=src.market()
        self.assertEqual(market['asOf'],'2026-12-18')
        self.assertEqual(market['closes'],[101,102])
        self.assertEqual(market['dates'],['2026-12-17','2026-12-18'])
        self.assertEqual(market['opens'],[99,100])
        self.assertEqual(market['highs'],[103,104])
        self.assertEqual(market['lows'],[97,98])
        self.assertEqual(market['volumes'],[100,100])
        src.y.history.assert_called_once_with(period='2y', timeout=12)

    def test_chart_high_excludes_incomplete_and_old_sessions(self):
        src=w.Sources.__new__(w.Sources)
        src.t='ABC'
        src.now=dt.datetime(2026,12,21,16,tzinfo=w.UTC)
        days=[dt.datetime(2025,12,18),dt.datetime(2026,12,17),
              dt.datetime(2026,12,18),dt.datetime(2026,12,21)]
        src.y=Mock()
        src.y.calendar={}
        bars={'Volume':dict.fromkeys(days,100),'Close':dict.fromkeys(days,100),
              'High':dict(zip(days,[999,125,110,888]))}
        src.y.history.return_value=bars
        with patch.object(w,'volume_ratio',return_value=None):
            self.assertEqual(src.market()['high52'],125)
            del bars['High'][days[1]]
            self.assertNotIn('high52',src.market())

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
        self.assertEqual([c.args[0] for c in self.ai.call_args_list], ["business","catalyst"])

    def test_new_event(self):
        class Update(Fake):
            def news(self): return dict(items=[])
        data=w.refresh(self.item,NOW+dt.timedelta(days=8),Update,self.ai)
        self.assertEqual(2,self.ai.call_count)
        self.assertEqual(data['news']['items'],[])
        self.assertNotIn('impact',data['analysis'])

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
        result={'status':'completed','output':[{'content':[{'type':'output_text',
            'text':'{"source":9,"impact":"unlinked"}'}]}]}
        with patch.object(w,'paid_response',return_value=result) as post:
            self.assertRaises(ValueError,w.summarize,None,'catalyst',w.evidence(self.first))
            body=post.call_args.args[1]
            self.assertFalse(body['store'])
            self.assertEqual(body['model'],'gpt-5.4-mini')
            self.assertNotIn('PRIVATE',body['input'])

    def test_ledger(self):
        tx,month,request=Mock(),Mock(),Mock()
        month.get.return_value.to_dict.return_value={'used':w.CAP-10000}
        self.assertRaises(w.BudgetFull,w.book,tx,month,request,10001,'business',NOW)
        tx.create.assert_not_called()
        w.book(tx,month,request,10000,'business',NOW)
        tx.set.assert_called_once_with(month,{'used':w.CAP,'cap':w.CAP})
        month.get.return_value.to_dict.return_value={'used':w.CAP}
        record=tx.create.call_args.args[1]
        request.get.return_value.to_dict.return_value=record
        usage={'input_tokens':2,'output_tokens':1}
        w.settle(tx,month,request,usage)
        tx.update.assert_any_call(month,{'used':w.CAP-4000})
        record['charged']=6000
        w.settle(tx,month,request,usage)
        self.assertEqual(tx.update.call_count,2)
        self.assertRaises(ValueError,w.cost,-1,2)

    def test_pause(self):
        ai=Mock(side_effect=w.BudgetFull)
        data=w.refresh({'ticker':'ABC'},NOW,Fake,ai)
        self.assertEqual(data['market'],self.first['market'])
        self.assertNotIn('analysis',data)
        midnight=dt.datetime(2026,12,31,17,tzinfo=w.UTC)
        self.assertFalse(w.needs_ai(data,midnight-dt.timedelta(seconds=1)))
        self.assertTrue(w.needs_ai(data,midnight))

    def test_new_news_only(self):
        class Changed(Fake):
            def news(self):
                result=super().news()
                result['items'][0]['title']='Revised guidance'
                return result
        self.ai.reset_mock()
        data=w.refresh(self.item,NOW+dt.timedelta(days=8),Changed,self.ai)
        self.ai.assert_called_once()
        self.assertEqual(self.ai.call_args.args[0],'catalyst')
        self.assertEqual(data['analysis']['business'],'widgets')
        self.assertFalse(w.needs_ai(data,NOW))

    def test_fail_closed(self):
        import types
        post=Mock(side_effect=TimeoutError)
        tx=Mock()
        db=Mock()
        db.transaction.return_value=tx
        month=db.collection.return_value.document.return_value
        month.get.return_value.exists=False
        with patch.dict(sys.modules,{'requests':types.SimpleNamespace(post=post),
                'firebase_admin':types.SimpleNamespace(firestore=types.SimpleNamespace(transactional=lambda fn:fn))}),patch.dict(w.os.environ,{'OPENAI_API_KEY':'mock'}):
            self.assertRaises(TimeoutError,w.summarize,db,'business',{'business':'example'})
            tx.create.assert_called_once()
            tx.update.assert_not_called()
            month.get.return_value.exists=True
            month.get.return_value.to_dict.return_value={'used':w.CAP}
            self.assertRaises(w.BudgetFull,w.summarize,db,'business',{'business':'example'})
            post.assert_called_once()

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

    def test_core(self):
        item=dict(ticker='ABC',ladder_watch_set=True,ladder_watch=True,my_thesis={'why':'PRIVATE'})
        def generate(kind,data):
            if kind=='core':
                self.assertNotIn('PRIVATE',str(data))
                self.assertNotIn('headlines',data)
                return {'core':dict(thesis='Review')}
            return dict(source=0,impact='impact',business='business')
        ai=Mock(side_effect=generate)
        first=w.refresh(item,NOW,Fake,ai)
        self.assertEqual(first['analysis']['core']['thesis'],'Review')
        self.assertNotIn('core',self.first['analysis'])
        self.assertTrue(w.needs_ai(self.first,NOW,True))
        self.assertFalse(w.needs_ai(first,NOW,True))
        item['watchResearch']=first
        self.assertIsNone(w.refresh(item,NOW,Fake,ai))
        self.assertEqual(ai.call_count,3)
        self.assertTrue(w.core_track({'ticker':'abc'},{'ABC'}))
        self.assertFalse(w.core_track(dict(item,ladder_watch=False),{'ABC'}))

    def test_core_request(self):
        import json
        data={k:'test' for k in w.CORE_FIELDS}
        result={'status':'completed','output':[{'content':[{'type':'output_text','text':json.dumps(data)}]}]}
        with patch.object(w,'paid_response',return_value=result) as call:
            self.assertEqual(w.summarize(None,'core',{'symbol':'ABC'}),{'core':data})
            self.assertEqual(call.call_args.args[1]['model'],w.MODEL)

    def test_segments(self):
        def filing(second):
            xml='<root xmlns:x="urn:x"><DocumentPeriodEndDate>2025-12-31</DocumentPeriodEndDate><DocumentFiscalYearFocus>2025</DocumentFiscalYearFocus><unit id="u"><measure>iso4217:USD</measure></unit>'
            for key,v in [('CloudMember',60),('HardwareMember',second)]:
                xml+=f'<context id="{key}"><startDate>2025-01-01</startDate><endDate>2025-12-31</endDate><explicitMember dimension="x:StatementBusinessSegmentsAxis">{key}</explicitMember></context>'
                xml+=f'<Revenues unitRef="u" contextRef="{key}">{v}</Revenues>'*2
            return (xml+'</root>').encode()
        year={'sales':100,'end':'2025-12-31'}
        fy,mix=w.filing_mix(filing(40),year)
        self.assertEqual(fy,2025)
        self.assertEqual([p['pct'] for p in mix['parts']],[60,40])
        self.assertIsNone(w.filing_mix(filing(90),year)[1])
        self.assertRaises(ValueError,w.filing_mix,filing(40),dict(year,end='2024-12-31'))

    def test_external_segments(self):
        def filing(cuts):
            xml='<root><DocumentPeriodEndDate>2025-12-31</DocumentPeriodEndDate><DocumentFiscalYearFocus>2025</DocumentFiscalYearFocus><unit id="u"><measure>USD</measure></unit>'
            def row(name,value,kind=None):
                nonlocal xml
                key=f'{name}{kind}{value}'
                axis='StatementBusinessSegmentsAxis' if kind else 'ProductOrServiceAxis'
                xml+=f'<context id="{key}"><startDate>2025-01-01</startDate><endDate>2025-12-31</endDate><explicitMember dimension="{axis}">{name}Member</explicitMember>'
                if kind:
                    xml+=f'<explicitMember dimension="ConsolidationItemsAxis">{kind}Member</explicitMember>'
                xml+=f'</context><Revenues unitRef="u" contextRef="{key}">{value}</Revenues>'
            row('Product',80)
            row('Service',20)
            row('Cloud',65,'OperatingSegments')
            row('Hardware',43,'OperatingSegments')
            for name,value in cuts:
                row(name,value,'IntersegmentElimination')
            return w.filing_mix((xml+'</root>').encode(),dict(sales=100,end='2025-12-31'))[1]
        cuts=[('Cloud',5),('Hardware',3)]
        mix=filing(cuts)
        self.assertTrue(mix['externalOnly'])
        self.assertEqual([p['pct'] for p in mix['parts']],[60,40])
        self.assertEqual([p['pct'] for p in mix['products']],[80,20])
        for invalid in [cuts[:1],cuts+[('Cloud',7)],[('Cloud',4),('Hardware',3)]]:
            self.assertEqual(filing(invalid)['basis'],'Products & services')

    def test_inputs(self):
        self.assertEqual(w.symbol({'ticker':'PTT','market':'TH'}),'PTT.BK')
        self.assertEqual(w.symbol({'ticker':'BRK.B'}),'BRK-B')
        self.assertFalse(w.headlines([dict(content=dict(pubDate='2026-01-01T00:00:00Z',title='stale',canonicalUrl={'url':'https://example.org'}))],NOW))
        self.assertRaises(ValueError,w.symbol,{'ticker':'../foo'})
        self.assertNotIn('analysis',w.refresh({'ticker':'ABC'},NOW,Fake))

    def run_sync(self,records,write_error=False,missing_key=False):
        from contextlib import redirect_stdout
        from io import StringIO
        admin=Mock()
        col=admin.firestore.client.return_value.collection.return_value.document.return_value.collection.return_value
        docs=[]
        for _ in records:
            doc=Mock()
            doc.to_dict.return_value={'ticker':'PRIVATE'}
            if write_error:
                doc.reference.update.side_effect=RuntimeError('PRIVATE write failure')
            docs.append(doc)
        col.stream.return_value=docs
        out=StringIO()
        env={'FIREBASE_SA':'{}','FIREBASE_UID':'PRIVATE','WATCH_AI':'1' if missing_key else '0'}
        with patch.dict(sys.modules,{'firebase_admin':admin}),patch.dict(w.os.environ,env,clear=True), \
             patch.object(w,'refresh',side_effect=records),redirect_stdout(out):
            status=w.sync(NOW,10)
        self.assertNotIn('PRIVATE',out.getvalue())
        return status,out.getvalue()

    def test_single_partial_warning_no_private_fields(self):
        status,log=self.run_sync([{'market':{'asOf':'2026-12-19'},'retry':{'financial':1,'PRIVATE':1}}])
        self.assertEqual(status,0)
        self.assertIn('saved 1 partial 1 conflicts/errors 0',log)
        self.assertIn('::warning::',log)
        self.assertIn('financial',log)

    def test_mixed_partial_and_fallback(self):
        records=[dict(market={'asOf':'2026-12-19'}) for _ in range(5)]
        records.append(dict(financial={'sec':'unavailable','quarters':[{'sales':50}]}))
        status,log=self.run_sync(records)
        self.assertEqual(status,0)
        self.assertIn('saved 6 partial 1',log)
        self.assertIn('SEC',log)

    def test_no_usable_result_fails(self):
        for rec in [{'retry':{'market':1}}, {'financial':{'sec':'unavailable'},'news':{'items':[]}}]:
            status,log=self.run_sync([rec])
            self.assertEqual(status,1)
            self.assertIn('::error::',log)

    def test_write_errors_and_missing_keys_fail(self):
        for args in [{'write_error':True},{'missing_key':True}]:
            self.assertEqual(self.run_sync([{'profile':{'description':'ok'}}],**args)[0],1)

    def test_empty_queue_and_full_success(self):
        for records in [[],[{'profile':{'description':'ok'}}]]:
            status,log=self.run_sync(records)
            self.assertEqual(status,0)
            self.assertNotIn('::warning::',log)

    def test_retry_keeps_old_market(self):
        class Timeout(Fake):
            def market(self): raise TimeoutError('PRIVATE')
        later=NOW+dt.timedelta(days=1)
        refreshed=w.refresh(self.item,later,Timeout)
        self.assertEqual(refreshed['market'],self.first['market'])
        self.assertEqual(refreshed['retry']['market'],int(later.timestamp())+21600)
        self.assertEqual(w.partial_reasons(refreshed),{'market'})

if __name__=='__main__': unittest.main()
