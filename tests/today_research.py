"""Offline Daily integration. Compare geometry before and after the private digest."""
from plan_handoff import webkit_fixture, fixture, doc_c, plan_card, no_overflow, sync_playwright


def check(pw,w):
    cards={s:plan_card(s,70,64,px=70,ready=True,track="ladder") for s in ('ABC','XYZ','CDE','EEE')}
    b,_,p,_,errors,_=fixture.launch(webkit_fixture(pw,w<760),w,844 if w<760 else 960,doc=doc_c(),cards=cards,clean=True)
    try:
        p.set_default_timeout(3500)
        js=p.evaluate
        js("()=>{switchTab('today');td3SetMode('d')}")
        p.wait_for_timeout(650)
        f=p.locator
        f('[data-today-id=ABC] .ftPick').click()
        geometry="""()=>{const r=s=>document.querySelector(s).getBoundingClientRect()
          return [r('.tfCard').height,r('.tfPage:nth-child(2) .tfAction').top-r('.tfPage:nth-child(2) .tfStats').bottom,
          r('.tfCard').width,r('.ftZone .matrix').width]}"""
        before=js(geometry)
        assert not f('.rbStock,.rbMorning').count()
        js("""()=>{
          dailyResearch.clear()
          auth.currentUser.getIdToken=async()=>'fixture'
          const net=window.fetch
          window.fetch=async(u,o)=>String(u).endsWith('/v1/today')?Response.json({
            date:thaiToday(),saved:new Date().toISOString(),headline:'Market news',significant:true,morning:'Morning text',
            change:'Change',watch:'Next',links:['javascript:alert(1)'],
            stocks:{'US:ABC':{body:'<img src=x> Stock ABC',flagged:true,links:['https://example.org']},
              'US:XYZ':{body:'No new event',flagged:false,links:['https://example.org']}},
            flows:{SET:{rows:[['2026-12-28',-2],['2026-12-29',3000]]}}}):net(u,o)
          dailyResearch.refresh()
        }""")
        f('.rbMorning').wait_for()
        assert f('.rbStock').count()==1,js("document.querySelector('.dailyDE')._full.rows.map(r=>r.researchKey)")
        after=js(geometry)
        assert before==after,(before,after)
        assert js("document.querySelector('.tfHead').scrollWidth<=document.querySelector('.tfHead').clientWidth+1")
        assert js("document.querySelector('.rbMorning').getBoundingClientRect().top<document.querySelector('.dailyBudget').getBoundingClientRect().top")
        if w>=760:
            assert js("document.querySelector('.tfCard').getBoundingClientRect().left>=document.querySelector('.ftZone .matrix').getBoundingClientRect().right")
        else:
            assert js("getComputedStyle(document.querySelector('[data-full-focus]')).position==='sticky'")
        f('.rbStock').click()
        assert 'Stock ABC' in f('#rbTodayPreview').inner_text() and not f('#rbTodayPreview img').count()
        f('#rbTodayPreview button').click()
        f('.rbMorning').click()
        assert 'Morning text' in f('#rbTodayPreview').inner_text() and not f('#rbTodayPreview a').count()
        f('#rbTodayPreview button').click()
        js("document.querySelector('[data-today-id=XYZ] .ftPick').click()")
        assert not f('.rbStock').count()
        assert js(geometry)==before
        for i in range(4):
            flow=f('[data-tm-id=flow%d]'%i)
            flow.locator('summary').click()
            assert 'Research' in flow.inner_text()
        assert no_overflow(p) and not errors,errors
        js("dailyResearch.clear()")
        assert not f('.rbStock,.rbMorning').count()
        print('PASS',w,before,flush=True)
    finally:
        b.close()


if __name__=='__main__':
    with sync_playwright() as pw:
        for w in [390,1440,375,1024,320]:
            check(pw,w)
