"""Offline WebKit, synthetic plans only."""
from plan_handoff import webkit_fixture, fixture, doc_c, plan_card, no_overflow, sync_playwright


def check(pw, width):
    cards = {a: plan_card('ABC', 70, 64, px=70, ready=True, acct=a, track='ladder')
             for a in ('main','fam')}
    cards['ord'] = plan_card('DDD',151,140,px=150,track='winner',
        ln4={'placedAt':'2026-10-02T01:00:00.000Z',
             'stockOrders':{'0':{'entry':150,'stop':142,'qty':20}}})
    b,_,p,_,errors,_=fixture.launch(webkit_fixture(pw,width<760),width,844 if width<760 else 960,
                                     doc=doc_c(),cards=cards,clean=True)
    try:
        p.set_default_timeout(4500)
        js=p.evaluate
        js("()=>{switchTab('today');td3SetMode('d')}")
        p.wait_for_timeout(650)
        p.locator('[data-today-id="fam"] .ftPick').click()
        focus=p.locator('.tfPage:not([inert])').first
        assert 'Risk' in focus.inner_text(),focus.inner_text()
        assert js("JSON.parse(sessionStorage.getItem('dash.today.focus.v1')).book==='fam'")
        js("()=>{document.dispatchEvent(new Event('visibilitychange'));todayRefresh(true)}")
        assert 'Family' in focus.inner_text(),focus.inner_text()
        # Simulate rebuilding Today after a suspended tab lost its in-memory selection.
        js("""()=>{const k='dash.today.focus.v1',value=sessionStorage.getItem(k);
          fullToday.clear();sessionStorage.setItem(k,value);todayRefresh(true)}""")
        assert 'Family' in focus.inner_text(),focus.inner_text()
        assert no_overflow(p)
        js("coreBuy1Open('ord')")
        val=lambda key:p.locator('#cb'+key).input_value()
        assert [val(k) for k in ('Px','Qty','Stop')]==['150','20','142']
        date=p.locator('#cbDate')
        assert not date.is_visible() and val('Date')==js('posThaiToday()')
        p.locator('.fillDateBtn').click()
        date.fill('2026-09-29')
        assert date.is_visible() and val('Date')=='2026-09-29'
        date.fill(js('posThaiToday()'))
        assert not date.is_visible()
        px=p.locator('#cbPx')
        for price in ['149,8','149.80','149.8']:
            px.fill('')
            px.press_sequentially(price)
            assert js('coreBuy1Read().px')==149.8 and not p.locator('#cbSave').is_disabled()
        assert no_overflow(p) and js("document.querySelector('#cbStop').getBoundingClientRect().top===document.querySelector('#cbPx').getBoundingClientRect().top")
        js("coreCardsList.find(c=>c.id==='ord').ln4.stockOrders[0].qty=12")
        assert not js("actionCore(coreCardsList.find(c=>c.id==='ord'))===coreDlg.revision")
        p.locator('#cbSave').click()
        assert p.locator('#cbSave').is_disabled() and 'changed' in p.locator('#cbErr').inner_text()
        js("()=>{coreSheetClose();coreCardsList.find(c=>c.id==='ord').ln4.stockOrders[0].qty=20;coreBuy1Open('ord')}")
        px.fill('149.8')
        p.locator('#cbSave').click()
        p.wait_for_function("getBook('main').trades.some(t=>t.sym==='DDD'&&t.qty===20&&t.entry===149.8&&t.sl===142)")
        p.wait_for_function("coreCardsList.find(c=>c.id==='ord').status==='open'&&!bookSession.saving")
        js("""()=>{const c=coreCardsList.find(c=>c.id==='ord');
            c.ln4.placedLv={1:new Date().toISOString()};
            c.ln4.stockOrders={1:{qty:5,entry:153.25,stop:148}};
            coreBuyAddOpen('ord',1)}""")
        assert p.locator('#caQty').input_value()=='5'
        assert p.locator('#caPx').input_value()=='153.25'
        assert not p.locator('#caDate').is_visible()
        p.locator('#caPx').fill('153.1')
        assert js('coreBuyAddRead().px')==153.1 and no_overflow(p)
        assert not errors,errors
        print('PASS',width,flush=True)
    finally:
        b.close()


if __name__=='__main__':
    with sync_playwright() as pw:
        for w in (390,1440,375,1024):
            check(pw,w)
