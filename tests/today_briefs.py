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
            date:thaiToday(),saved:new Date().toISOString(),headline:'Market news',significant:true,morning:'SET Morning text',overnight:'US snapshot',overnightLinks:['https://example.org/us'],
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
        assert 'Morning text' in f('#rbTodayPreview').inner_text() and f('#rbTodayPreview a').count()==1
        assert 'US snapshot' in f('#rbTodayPreview').inner_text() and 'SET · ไทย' in f('#rbTodayPreview').inner_text()
        f('#rbTodayPreview button').click()
        js("document.querySelector('[data-today-id=XYZ] .ftPick').click()")
        assert not f('.rbStock').count()
        assert js(geometry)==before
        for mode in ('active','stale','empty','different'):
            js("""mode=>{
              dailyResearch.clear()
              const saved=new Date().toISOString()
              window.fetch=async()=>Response.json({date:thaiToday(),saved,headline:'SET',morning:'SET morning',overnight:'US overnight',stocks:{},flows:{},
                evening:{date:mode==='stale'?'2021-01-01':thaiToday(),baseline:mode==='different'?'old':saved,checked:saved,coverage:'partial',
                events:mode==='empty'?[]:[{title:'New evidence',impact:'Effect',watch:'Next step',url:'https://example.org/new'}]}})
              dailyResearch.refresh()
            }""",mode)
            f('.rbMorning').wait_for()
            assert ('Pre-Market Update' in f('.rbMorning').inner_text())==(mode=='active')
            f('.rbMorning').click()
            box=f('#rbTodayPreview')
            assert 'SET morning' in box.inner_text() and 'US overnight' in box.inner_text()
            assert ('New evidence' in box.inner_text())==(mode=='active')
            assert box.evaluate('x=>x.scrollWidth<=x.clientWidth+1')
            f('#rbTodayPreview button').click()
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
