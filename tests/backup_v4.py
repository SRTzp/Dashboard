"""Offline schema 4 export, restore, account isolation and failure paths."""
import json


def exercise(pw, launch, flagged_doc, check):
    doc = flagged_doc()
    for i, k in enumerate(('main', 'fam')):
        doc['books'][k]['settings']['equitySnapshots'] = [
            dict(id='s'+k, acct=k, confirmed=True, equity=(i+1)*1000000, currency='THB',
                 at=1794787200000, bkkDate='2026-11-16')]
    fixtures = {
        'coreCards': {'main-card': dict(ticker='CAT', acct='main', strategy='W', status='plan', plan=dict(entry=73, stop=69, qty=12)),
                      'fam-card': dict(ticker='CAT', acct='fam', strategy='M', status='plan', plan=dict(entry=71, stop=68, qty=17))},
        'watchlist': {'CAT': dict(ticker='CAT', port='core', market='US', note='test', facts={'note':'retain'}, archived=True)},
        'ideas': {'a': dict(id='inner', name='example', candidates=[])},
        'ideas_my': {'b': dict(id='inner-b', ticker='CAT', note='draft')},
        'stockNotes': {'CAT': dict(text='memo', tags=['alpha'])},
        'prices': {'CAT': dict(close=80, closeDate='2026-11-16', ema10w=75)}
    }
    browser, _, page, _, errors, _ = launch(pw, 390, 844, doc)
    try:
        page.evaluate("""fixtures=>{for(const [c,rows] of Object.entries(fixtures))
          for(const [id,data] of Object.entries(rows)) firebase.__mockDb.__seedDoc(['users',uid,c,id],data)}""", fixtures)
        text = page.evaluate("async()=> (await bkBuild()).json")
        obj = json.loads(text)
        check('BK4 complete manifest and nested IDs', obj['_meta']['schema']==4 and
              all({r['id']:r['data'] for r in obj[c]}==rows for c,rows in fixtures.items()))
        invalid = page.evaluate("""async text=>{
          const tests=[o=>delete o.prices,o=>o.coreCards.pop(),o=>o.watchlist[0].id='../bad',
            o=>o.coreCards[0].id=o.coreCards[1].id,o=>delete o.doc.books.fam,
            o=>o.doc.books.main.settings.equitySnapshots[0].equity++,
            o=>o._meta.partial=['stockNotes']];
          const n=__ops.length;
          for(const change of tests){const o=JSON.parse(text);change(o);if(await bkRestoreLoad(JSON.stringify(o)))return false}
          return n===__ops.length
        }""", text)
        check('BK4 missing, damaged, partial, duplicate and invalid records rejected before writing',invalid)
        partial = page.evaluate("""async()=>{
          firebase.__mockDb.__denyPath(['users',uid,'stockNotes']);
          const b=await bkBuild();
          return b.partial.includes('stockNotes') && !bkRestoreParse(b.json).ok
        }""")
        check('BK4 denied read never produces a complete backup',partial)
    finally:
        browser.close()

    browser, _, page, _, errors, _ = launch(pw, 390, 844, flagged_doc())
    try:
        def restore(keys):
            return page.evaluate("""async ([text,keys])=>{
              bkRsClose();bkRestoreLast=null;
              if(!await bkRestoreLoad(text,'fixture.json'))throw Error('load');
              for(const x of bkRs.el.querySelectorAll('input[data-bk]'))x.checked=keys.includes(x.dataset.bk);
              bkRs.el.querySelector('#bkRsConfirm').value=BK_RS_WORD;
              await bkRestoreRun();
              return bkRestoreLast;
            }""",[text,keys])
        page.evaluate("()=>firebase.__mockDb.__denyPath(['users',uid,'stockNotes'])")
        check('BK4 incomplete safety backup blocks writes',restore(['coreCards']) is None and
              page.evaluate("()=>!firebase.__mockDb.__dump()['users/testuid/coreCards/main-card']"))
        page.evaluate("()=>firebase.__mockDb.__allowPath(['users',uid,'stockNotes'])")
        res=restore(['acct:main',*fixtures])
        check('BK4 restores selected sets and makes a safety backup',res and len(res)==7 and
              all(v['fail']==0 and v['ok'] for v in res.values()) and page.evaluate('()=>__dl.length===1'),str(res))
        check('BK4 Main restore leaves Family equity alone',page.evaluate("()=>in1TotalTHB('main')===1000000 && in1TotalTHB('fam')!==2000000"))
        res=restore(['acct:fam'])
        check('BK4 separate Family restore',res and page.evaluate("()=>in1TotalTHB('main')===1000000 && in1TotalTHB('fam')===2000000"))
        data=page.evaluate('()=>firebase.__mockDb.__dump()')
        for c,rows in fixtures.items():
            check('BK4 persisted '+c,all(data.get('users/testuid/'+c+'/'+k)==v for k,v in rows.items()))
        page.evaluate("()=>firebase.__mockDb.__seedDoc(['users',uid,'watchlist','CAT'],{note:'newer'})")
        res=restore(list(fixtures))
        check('BK4 repeated import preserves newer records',res and all(v['skip']==len(fixtures[k]) and not v['fail'] for k,v in res.items()) and
              page.evaluate("()=>firebase.__mockDb.__dump()['users/testuid/watchlist/CAT'].note==='newer'"))
        page.evaluate("""()=>{window.originalTx=db.runTransaction; db.runTransaction=async()=>{throw Error('permission-denied')}}""")
        res=restore(['prices'])
        check('BK4 denied price write is reported',res and res['prices']['fail']==1 and not res['prices']['ok']
              and page.locator('[data-bk-res="prices"].bad').is_visible())
        page.evaluate("()=>{db.runTransaction=window.originalTx}")
        check('BK4 no page errors',not errors,str(errors[:2]))
    finally:
        browser.close()
