"""Weekend US close, cross-surface consistency and stale trigger suppression. Mock Firestore only."""
from plan_handoff import webkit_fixture, fixture, plan_card, no_overflow, sync_playwright
import lr5c_common as portfolio


def check(pw,width):
    card=plan_card('NVDA',115,95,ready=False,track='ladder')
    def seed(page):
        fixture.seed(page,['users','testuid','watchlist','NVDA'],{
            'ticker':'NVDA','market':'US','port':'core','ladder_watch':True,
            'added_at':'2025-10-01T00:00:00.000Z'})
    b,_,p,_,errors,_=fixture.launch(webkit_fixture(pw,width<760),width,844 if width<760 else 960,
        extra=seed,doc=portfolio.doc(),cards={'q':card},clean=True,iso='2025-11-23T12:00:00+07:00')
    try:
        p.set_default_timeout(4500)
        js=p.evaluate
        js("()=>{switchTab('today');td3SetMode('d')}")
        p.wait_for_timeout(600)
        for stamp,stale in [('2025-11-20',True),('2025-11-21',False)]:
            js("""stamp=>firebase.__mockDb.collection('users').doc('testuid').collection('prices')
                .doc('NVDA').set({close:96,closeDate:'2025-11-14',daily:{date:stamp,close:110,suspect:false}})""",stamp)
            p.wait_for_function("stamp=>pxAuto.NVDA?.daily?.date===stamp",arg=stamp)
            result=js("""stamp=>{
              switchTab('today');todayRefresh(true);
              const x=td6bItems().find(x=>x.it?.id==='q');
              const watch=nt1bLevelState({subject:{type:'stock',key:'NVDA',market:'US'},level:115,levelDir:'down',side:'buy',invLevel:111});
              return {watch:watch.state,quote:x.it.displayQuote,trigger:ex2Reached(x.it),
                raw:coreCardsList.find(x=>x.id==='q').px,
                chart:wrPrice({ticker:'NVDA',market:'US'},false)};
            }""",stamp)
            print(width,stamp,str(result)[:360],flush=True)
            assert result['raw']==96 and result['quote']['value']==110
            assert result['quote']['stale']==stale and bool(result['trigger'])!=stale
            assert result['watch']==('none' if stale else 'wrong')
            label='Last Close · '+stamp+(' · Stale' if stale else '')
            assert label in result['chart']
            p.locator('[data-today-id=q] .ftPick').click()
            focus=p.locator('.tfPage').nth(1)
            assert label in focus.inner_text() and '$110.00' in focus.inner_text(),focus.inner_text()
            assert focus.locator('.tfNow').count()==int(not stale)
            marker=focus.locator('.tfStale')
            assert marker.count()==int(stale)
            if stale:
                assert focus.get_attribute('data-emphasis')=='quiet' and not focus.locator('.tfRail em').count()
                assert marker.evaluate("""el=>{
                  const css=getComputedStyle(el);
                  return css.borderWidth==='2px' && css.backgroundColor==='rgb(255, 255, 255)' &&
                    Math.abs(parseFloat(el.style.left)-73.5)<0.1
                }""")
            assert no_overflow(p)
            js("()=>{switchTab('watch');wlSetView('wl');wl1TrkSet('ladder')}")
            p.wait_for_timeout(300)
            assert label in p.locator('#tabWatch').inner_text(),(p.locator('#tabWatch').inner_text()[:400],
                js("()=>[pxAuto.NVDA,watchLastQuote(wlItemOf('NVDA'))]"))
            assert no_overflow(p)
            js("()=>{LR_SW.port='both';switchTab('mix');lr5cRender()}")
            text=p.locator('[data-lr5c-row=NVDA] [data-port-quote]').first.inner_text()
            assert label in text and '110' in text,text
            assert no_overflow(p)
        assert not errors,errors
        print('PASS',width,flush=True)
    finally:
        b.close()


if __name__=='__main__':
    with sync_playwright() as pw:
        for width in (390,1440,375,1024):
            check(pw,width)
