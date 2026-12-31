"""Daily UI regression on WebKit, synthetic data only."""
from plan_handoff import webkit_fixture, fixture, doc_c, plan_card, no_overflow, sync_playwright

def check(pw, width):
    cards = {f"p{i}": plan_card(f"ABC{i}", 70+i, 64+i, px=70+i if i<6 else 100+i,
             ready=i<6,acct="main" if i%2==0 else "fam",track="ladder") for i in range(30)}
    for i in range(6,30):
        cards[f"p{i}"].update(s1=True,plan={},track="winner",sx1_zone="70-80")
    browser,_,page,_,errors,_=fixture.launch(webkit_fixture(pw,width<760),width,844 if width<760 else 960,
                                          doc=doc_c(),cards=cards,clean=True)
    page.on('console',lambda m: print(m.text[:200]) if 'Today' in m.text and m.type=='warning' else None)
    try:
        page.set_default_timeout(3500)
        page.evaluate("()=>{switchTab('today');td3SetMode('d')}")
        page.wait_for_timeout(650)
        find=page.locator
        print(width,errors[:2],page.evaluate("""()=>[typeof fullToday,typeof renderTodayFocus,typeof renderTodayMarket,
          ...['.ftZone','.ftPick','.tfCard','.tm-flow','.tfSelect button'].map(s=>document.querySelectorAll(s).length),
          document.documentElement.scrollWidth,document.querySelector('.ftBar')?.innerText]"""),flush=True)
        assert find('.ftPick').count()==30 and find('.tm-flow details').count()==4
        assert no_overflow(page)
        assert find('.tfCard').count()==1
        assert find('.tfSelect').count()==0
        matrix=find('.ftActive .matrix')
        def widths():
            return matrix.evaluate("""m=>Array.from(m.querySelectorAll('.phasehead'),h=>h.getBoundingClientRect().width)""")
        initial=widths()
        print('Matrix widths',initial,flush=True)
        assert len(initial)==4 and initial[1]>initial[3],initial
        assert matrix.locator('.ftVacant').count()>=1
        assert matrix.evaluate("""m=>m.scrollWidth<=m.clientWidth+1&&
            [...m.querySelectorAll('.ftVacant .labelcell')].every(c=>c.offsetHeight<55)""")
        picks=find('.ftPick:visible')
        picks.last.click()
        selected=find('.ftPick[aria-pressed=true]')
        assert selected.count()==1
        assert selected.locator('b').first.inner_text() in find('.tfPage:not([inert]) .tfSymbol').inner_text()
        if width<760:
            assert 6<=picks.count()<30
            find('.ftBar').get_by_text('Expand All').click()
            assert picks.count()==30 and widths()==initial
            if width>=375:
                assert matrix.evaluate("""m=>[...m.querySelectorAll('.slot')].some(s=>{
                  const chips=[...s.querySelectorAll('.ftPick')].filter(b=>b.offsetWidth);
                  return chips.length>=4 && chips[0].getBoundingClientRect().top===chips[1].getBoundingClientRect().top
                })""")
            find('.ftBar').get_by_text('Collapse All').click()
        else:
            assert picks.count()==30
            find('.tfNav button').last.click()
            active=find('.tfPage').nth(1).locator('.tfSymbol')
            chosen=active.inner_text()
            page.keyboard.press('ArrowRight')
            assert active.inner_text()!=chosen
            page.keyboard.press('ArrowLeft')
            assert active.inner_text()==chosen
        find('.ftManage').click()
        assert picks.count()==0
        find('.ftManage').click()
        find('.ftFilter[data-level=urgent]').click()
        assert widths()==initial
        print('action count',picks.count(),flush=True)
        assert picks.count()>=6
        picks.first.click()
        symbol=find('.tfPage').nth(1).locator('.tfSymbol')
        first=symbol.inner_text()
        find('.tfNav button').last.click()
        assert symbol.inner_text()!=first
        find('.tfNav button').first.click()
        assert symbol.inner_text()==first
        if width<760:
            find('.tfPhone').evaluate('''card=>{
                for(const [name,x] of [['touchstart',260],['touchmove',170],['touchend',110]]){
                    const e=new Event(name,{cancelable:true,bubbles:true})
                    const point={clientX:x,clientY:225,identifier:1}
                    Object.assign(e,{touches:name==='touchend'?[]:[point],changedTouches:[point]})
                    card.dispatchEvent(e)
                }
            }''')
            page.wait_for_timeout(320)
            assert symbol.inner_text()!=first
        assert widths()==initial
        find('[data-tm-id=rrg] summary').click()
        find('[data-tm-period=W]').click()
        assert find('[data-tm-period=W]').get_attribute('aria-pressed')=='true'
        find('[data-today-rrg]').evaluate('''el=>{
            for(const [type,x] of [['pointerdown',240],['pointerup',110]])
                el.dispatchEvent(new PointerEvent(type,{isPrimary:true,pointerId:1,clientX:x,clientY:50}))
        }''')
        assert find('[data-tm-period=D]').get_attribute('aria-pressed')=='true'
        find('.tm-flow details summary').first.click()
        assert find('.tm-flow details[open]').count()>=1
        page.evaluate("td3SetMode('w')")
        assert find('.ftZone').count()==0 and find('.tfCard').count()==0
        assert not errors,errors
        print('PASS',width,flush=True)
    finally:
        browser.close()

if __name__=='__main__':
    with sync_playwright() as pw:
        for w in [390,1440,1024,375]:
            check(pw,w)
