"""Offline production UI with synthetic broker data only."""
from plan_handoff import webkit_fixture, fixture, doc_c, no_overflow, sync_playwright
from re1c_common import cards

def check(pw,width):
    doc,holdings=doc_c(),cards()
    for acct,sym in [('main','AMD'),('fam','META'),('fam','IBM')]:
        key='extra'+sym
        doc['books'][acct]['trades'].append(dict(doc['books']['main']['trades'][0],
            id=key,sym=sym,posGroup=key,qty=10))
        holdings[key]=dict(holdings['cA'],acct=acct,ticker=sym,trade_id=key)
    b,_,p,_,errors,_=fixture.launch(webkit_fixture(pw,width<760),width,844 if width<760 else 960,
                                     doc=doc,cards=holdings,clean=True)
    try:
        p.set_default_timeout(4000)
        js=p.evaluate
        js("()=>{switchTab('today');td3SetMode('d')}")
        p.wait_for_timeout(500)
        js("ex2BrokerOpen('main')")
        row=p.locator('[data-ex2-row="cA"]')
        print(width,row.inner_text())
        assert '#6 ' in row.inner_text()
        row.locator('summary').click()
        row.get_by_label('Broker SL').fill('194.5')
        row.locator('summary').click()
        row.locator('[data-ex2-ck]').click()
        assert row.get_by_label('Broker Qty').is_visible()
        assert row.get_attribute('data-ex2-on')=='0'
        row.get_by_label('Broker Qty').fill('5')
        assert row.get_by_label('Stop duration').input_value()=='Unknown'
        row.locator('details button').click()
        assert '194.5 × 5' in row.inner_text()
        p.locator('[data-ex2-rest]').click()
        assert row.get_attribute('data-ex2-on')=='0'
        row.locator('[data-ex2-ck]').click()
        assert row.get_attribute('data-ex2-on')=='1' and '195 × 6' in row.inner_text()
        js("""()=>{const date=ux3LastDone(Date.now());
            pxAuto.AAPL={daily:{date,close:202,suspect:false},brokerBars:[{date,low:193,high:205}]};
            ex2BcTodo();ex2BrokerOpen('main')}""")
        assert 'แตะ SL' in row.inner_text(),row.inner_text()
        js("()=>{delete pxAuto.AAPL;ex2BrokerOpen('main')}")
        assert 'แตะ SL' in row.inner_text()
        assert no_overflow(p) and js("Array.from(document.querySelectorAll('.ex2-r')).every(r=>r.scrollWidth<=r.clientWidth+1)")
        row.locator('[data-ex2-ck]').click()
        assert 'แตะ SL' not in row.inner_text() and row.get_attribute('data-ex2-on')=='1'
        duration=row.get_by_label('Stop duration')
        tick=row.locator('[data-ex2-ck]')
        duration.select_option('GTC')
        assert tick.inner_text()=='Confirm'
        assert js("ln4Cfg().brokerEvidence.main.cA.proof.duration")=='Unknown'
        tick.click()
        assert js("(()=>{const p=ln4Cfg().brokerEvidence.main.cA.proof;return [p.price,p.qty,p.duration]})()")==[195,6,'GTC']
        duration.select_option('GTD')
        expiry=row.get_by_label('GTD expiry')
        assert expiry.is_visible()
        tick.click()
        assert js("ln4Cfg().brokerEvidence.main.cA.proof.duration")=='GTC'
        expiry.fill('2030-01-01')
        assert no_overflow(p) and row.evaluate('r=>r.scrollWidth<=r.clientWidth+1')
        tick.click()
        assert 'GTD 2030-01-01' in row.inner_text() and 'Daily' in row.inner_text()
        js("""()=>{let date=ux3LastDone(Date.now()),brokerBars=[];
            for(let d=date;brokerBars.length<10;d=posAddDaysISO(d,-1)){
                if(ux3IsSession(d))brokerBars.unshift({date:d,low:198,high:205});
            }
            pxAuto.AAPL={daily:{date,close:202,suspect:false},brokerBars};
            ex2BrokerOpen('main')}""")
        assert 'Weekend Review' in row.inner_text(), row.inner_text()
        assert js("getBook('main').trades.find(t=>t.id==='m1').status")== 'open'
        js("()=>{ex2Close();td3SetMode('w')}")
        p.locator('[data-week-broker] button').click()
        assert 'Weekend Review' in row.inner_text() and no_overflow(p)
        js("ex2BrokerOpen()")
        main=p.locator('[data-ex2-acct="main"] [data-ex2-multi]')
        fam=p.locator('[data-ex2-acct="fam"] [data-ex2-multi]')
        assert main.is_visible() and fam.is_visible()
        main.click()
        batch=p.locator('[data-ex2-batch="main"]')
        assert 'META' not in batch.inner_text() and 'NVDA' not in batch.inner_text()
        assert 'SL 195 · Qty 6' in batch.inner_text()
        for key in ['cA','extraAMD']:
            batch.locator(f'input[value="{key}"]').check()
        submit=batch.locator('[type=submit]')
        assert submit.is_disabled()
        batch.locator('select').select_option('GTD')
        assert submit.is_disabled()
        batch.locator('[type=date]').fill('2031-03-04')
        assert submit.is_enabled() and 'Confirm 2' in submit.inner_text()
        assert no_overflow(p) and batch.evaluate('r=>r.scrollWidth<=r.clientWidth+1')
        submit.click()
        assert js("ln4Cfg().brokerEvidence.main.extraAMD.proof.expiry")=='2031-03-04'
        assert js("ln4Cfg().brokerEvidence.main.cA.proof.qty")==6
        assert js("!ln4Cfg().brokerEvidence.fam")
        fam.click()
        family=p.locator('[data-ex2-batch="fam"]')
        assert family.locator('input:checked').count()==0
        assert family.locator('select').input_value()==''
        family.locator('input[value="extraIBM"]').check()
        family.locator('select').select_option('Day')
        family.locator('[type=submit]').click()
        assert js("ln4Cfg().brokerEvidence.fam.extraIBM.proof.duration")=='Day'
        assert js("!ln4Cfg().brokerEvidence.fam.extraMETA")
        assert js("ln4Cfg().brokerEvidence.main.cA.proof.expiry")=='2031-03-04'
        assert not errors, errors
        print(width, 'PASS')
    finally:
        b.close()

with sync_playwright() as pw:
    for w in (390,1440): check(pw,w)
