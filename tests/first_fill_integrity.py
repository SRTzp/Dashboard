"""Synthetic disconnected Family holding and first-fill failure on two devices."""
from plan_handoff import webkit_fixture, fixture, doc_c, plan_card, no_overflow, sync_playwright


def check(pw,width):
    lot=dict(qty=200,px=125,stop=110,date='2026-09-22')
    cards={'lost':dict(plan_card('TEST.BK',125,110,acct='fam',track='ladder'),market='TH',status='open',
                       trade_id='lost-link',stop=110,lots=[lot]),
           'order':plan_card('DDD',50,45,px=50,ln4={'placedAt':'2026-10-02T01:00:00.000Z'})}
    b,_,p,_,errors,_=fixture.launch(webkit_fixture(pw,width<760),width,844 if width<760 else 950,
                                   doc=doc_c(),cards=cards,clean=True)
    try:
        p.set_default_timeout(6000)
        js=p.evaluate
        js("()=>{switchTab('today');td3SetMode('d')}")
        p.wait_for_timeout(650)
        target=p.locator('[data-re2-id="lost"] .ftPick')
        target.click()
        focus=p.locator('.tfPage:not([inert])').first
        assert 'Review Plan' in focus.inner_text()
        for control in ['.tfAction','.tfSymbol']:
            focus.locator(control).click()
            sheet=p.locator('[data-core-sheet="link-review"]')
            text=sheet.inner_text()
            assert all(word in text for word in ['TEST.BK','Family','125','110','200','25,000']),text
            assert no_overflow(p) and js("acctActive==='main'")
            sheet.locator('.ccFoot button').click()
        # Fix the book only, preserving the card and the original trade id.
        js("""()=>{const t={id:'lost-link',date:'2026-09-22',sym:'TEST.BK',port:'core',
              status:'open',cur:'THB',bias:'Long',entry:125,qty:200,sl:110,sl0:110,mult:1};
              getBook('fam').trades.push(t);saveBook('fam');flushPendingPersist()}""")
        p.wait_for_function("()=>!bookSession.saving&&!pendingLocalWrite&&bdById('lost')?.status==='hold'")
        js("todayRefresh(true)")
        target.click()
        assert 'Manage Position' in focus.inner_text() and '25,000' in focus.inner_text(),focus.inner_text()
        focus.locator('.tfAction').click()
        assert js("acctActive==='fam'&&bdOpenId==='lost'")
        js("()=>{bdClose();acctSwitch('main');todayRefresh(true)}")
        p.locator('[data-today-id="order"] .ftPick').click()
        focus.locator('.tfAction').click()
        p.locator('#cbPx').wait_for(state='visible')
        js("""()=>{const db=firebase.__mockDb;
            window.root=['users','testuid'];window.pathOrder=[...root,'coreCards','order'];
            window.prevTrades=db.__getDoc(root).books.main.trades.length;
            db.__denyPath(pathOrder);
            coreEl('cbPx').value='50';coreEl('cbQty').value='10';coreBuy1Save()}""")
        p.wait_for_function("()=>pendingLocalWrite&&!bookSession.saving&&bookSession.firstFills?.size===1")
        assert js("firebase.__mockDb.__getDoc(root).books.main.trades.length===prevTrades")
        assert js("!firebase.__mockDb.__getDoc(pathOrder).trade_id")
        js("()=>{firebase.__mockDb.__allowPath(pathOrder);return doPersist()}")
        js("()=>doPersist()")
        assert js("""()=>{const db=firebase.__mockDb,c=db.__getDoc(pathOrder),books=db.__getDoc(root).books;
            return c.status==='open'&&books.main.trades.length===prevTrades+1&&
              books.main.trades.filter(t=>t.id===c.trade_id&&t.sym==='DDD').length===1&&
              !books.fam.trades.some(t=>t.id===c.trade_id)}""")
        assert not errors, errors
        print('PASS',width,flush=True)
    finally:
        b.close()


if __name__=='__main__':
    with sync_playwright() as pw:
        for width in (390,1440,375,1024):
            check(pw,width)
