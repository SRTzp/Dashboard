"""Offline production UI with synthetic broker data only."""
from plan_handoff import webkit_fixture, fixture, doc_c, no_overflow, sync_playwright
from re1c_common import cards

def check(pw,width):
    b,_,p,_,errors,_=fixture.launch(webkit_fixture(pw,width<760),width,844 if width<760 else 960,
                                     doc=doc_c(),cards=cards(),clean=True)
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
        row.locator('input').first.fill('194.5')
        row.locator('input').last.fill('5')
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
        assert js("getBook('main').trades.find(t=>t.id==='m1').status")== 'open'
        assert not errors, errors
        print(width, 'PASS')
    finally:
        b.close()

with sync_playwright() as pw:
    for w in (390,1440): check(pw,w)
