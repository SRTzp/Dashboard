"""Focus actions in isolated WebKit with duplicate tickers and guarded account changes."""
from plan_handoff import webkit_fixture, fixture, doc_c, plan_card, no_overflow, sync_playwright


def check(pw, width):
    cards = {key: plan_card("ABC", price, price-6, px=price, ready=True, acct=key, track="ladder")
             for key, price in (("main",70),("fam",80))}
    cards["setup"]=plan_card("XYZ",70,64,s1=True,plan={},track="winner",sx1_zone="70-80")
    cards["order"]=plan_card("DDD",50,45,px=50,ln4={"placedAt":"2026-10-02T01:00:00.000Z"})
    b,_,p,_,errors,dialogs=fixture.launch(webkit_fixture(pw,width<760),width,844 if width<760 else 950,
                                        doc=doc_c(),cards=cards,clean=True)
    try:
        p.set_default_timeout(3000)
        js=p.evaluate
        js("()=>{switchTab('today');td3SetMode('d')}")
        p.wait_for_timeout(650)
        def pick(name):
            p.locator('[data-today-id="'+name+'"] .ftPick').click()
        focus=p.locator('.tfPage').nth(1)
        action=focus.locator('.tfAction')
        pick('fam')
        assert no_overflow(p) and 'Place Order' in action.inner_text()
        js('serverConfirmed=false')
        action.click()
        assert dialogs and 'Not synced' in dialogs[-1] and js('acctActive')=='main',dialogs
        js('serverConfirmed=true')
        focus.locator('.tfSymbol').click()
        assert js('acctActive')=='fam'
        assert js("bdOpenId==='fam'")
        assert p.locator('#bdDrawer').is_visible()
        js('bdClose()')
        pick('main')
        action.click()
        assert js("acctActive")=='main'
        p.locator('#bdPop').wait_for(state='visible')
        assert js("bdById('main').status==='plan' && bdById('fam').status==='plan'")
        js('bdPopClose()')
        pick('order')
        assert 'Record Fill' in action.inner_text()
        action.click()
        assert js("!!coreEl('cbPx') && coreEl('cbPx').offsetWidth>0")
        js("()=>{coreEl('cbPx').value='50';coreEl('cbQty').value='10';coreBuy1Save()}")
        p.wait_for_function("bdById('order')?.status==='hold'")
        js("todayRefresh(true)")
        pick('order')
        assert 'Manage Position' in action.inner_text()
        assert focus.get_attribute('data-emphasis')=='quiet'
        assert not focus.locator('.tfNow').count()
        action.click()
        assert js("bdOpenId==='order'") and p.locator('#bdDrawer').is_visible()
        js('bdClose()')
        for price,label in [(46,'Review Stop'),(44,'Review Exit')]:
            js("px=>coreWrite('order',{px,pxDate:ux3LastDone(Date.now())})",price)
            p.wait_for_function("px=>bdById('order').ref.px===px",arg=price)
            js("todayRefresh(true)")
            pick('order')
            assert label in action.inner_text()
            assert focus.get_attribute('data-emphasis')=='stop'
            assert focus.locator('.tfRail em').count()==1
            action.click()
            assert js("bdOpenId==='order'") and p.locator('#bdDrawer').is_visible()
            js('bdClose()')
        # A Core pullback 2% above entry uses the same nearEntry rule as the board.
        for price,tone in [(71.4,'entry'),(75,'quiet')]:
            js("px=>coreWrite('main',{px,pxDate:ux3LastDone(Date.now())})",price)
            p.wait_for_function("px=>bdById('main').ref.px===px",arg=price)
            js('todayRefresh(true)')
            pick('main')
            assert focus.get_attribute('data-emphasis')==tone,(price,focus.inner_text())
        pick('setup')
        assert 'Edit Plan' in action.inner_text()
        action.click()
        assert js("pb2.id==='setup'") and p.locator('#bdPop').is_visible()
        assert not errors,errors
        print('PASS',width,flush=True)
    finally:
        b.close()


if __name__=='__main__':
    with sync_playwright() as pw:
        for w in (390,1440,375,1024):
            check(pw,w)
