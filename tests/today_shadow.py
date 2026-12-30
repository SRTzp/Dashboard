"""Read-only checks with two mock accounts. No real data or network."""
from plan_handoff import webkit_fixture, fixture, doc_c, plan_card, no_overflow, sync_playwright

with sync_playwright() as pw:
    for width in [390,1440]:
        cards={a:plan_card('ABC',n,n-6,px=n,ready=True,acct=a,track='ladder') for a,n in [('main',70),('fam',80)]}
        b,_,p,_,errors,_=fixture.launch(webkit_fixture(pw,width==390),width,844 if width==390 else 900,doc=doc_c(),cards=cards,clean=True)
        try:
            p.set_default_timeout(4500)
            p.evaluate("()=>{switchTab('today');td3SetMode('d')}")
            for a in ['','main','fam']:
                p.evaluate("a=>todayBookSelect(a)",a)
                p.wait_for_timeout(550)
                report=p.evaluate('todayShadow.read()')
                print(width,a,report.get('mandatory'),errors[:2])
                assert report and report['mandatory']=={'expected':7,'matched':2}
                assert [x['reason'] for x in report['coverage']]==['unlinked-open']*5,report['coverage']
                assert report['freshness']['research']=='unavailable'
                assert no_overflow(p)
                bg=p.locator('#tabToday .dailyBudget').evaluate('el=>getComputedStyle(el).backgroundImage')
                assert '21, 99, 173' in bg,bg
            p.evaluate("td3SetMode('w')")
            p.wait_for_timeout(550)
            assert p.evaluate("todayShadow.read().mandatory.matched")==2
            assert not errors,errors
            assert p.evaluate("()=>{todayShadow.clear();return todayShadow.read()}") is None
            print('PASS',width)
        finally:
            b.close()
