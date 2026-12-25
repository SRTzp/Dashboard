"""Watch refresh round trip, mock Firestore only. Optional WATCH_SHOTS directory."""
import os
from pathlib import Path
from playwright.sync_api import sync_playwright, expect
from run_tests_phase363 import make_pw
import rs2a_common as C


def first_view(page, card, name, engine, width):
    # Capture before any click or auto-scrolling locator action.
    if os.getenv('WATCH_SHOTS'):
        page.screenshot(path=str(Path(os.environ['WATCH_SHOTS'])/f'first-{name}-{engine}-{width}.png'), scale='css')
    result=card.evaluate("""root=>{
        const visible=selector=>{
            const r=root.querySelector(selector).getBoundingClientRect();
            return r.width>0 && r.top>=0 && r.bottom<=innerHeight &&
              r.left>=-1 && r.right<=innerWidth+1 &&
              root.contains(document.elementFromPoint(r.left+r.width/2,r.top+r.height/2));
        };
        return {market:visible('.wr-stats'), business:visible(root.querySelector('.wr-fold')?'.wr-fold > summary':'.wr-summary'),
            trend:visible(':scope > .wr-scroll tbody tr:first-child, .wr-core [data-series]:not([hidden]) tbody tr:first-child'),
            fits:root.scrollWidth<=root.clientWidth+1};
    }""")
    assert all(result.values()), (name,engine,width,result)
    print('PASS first view',name,engine,width)


def check_snapshot(card):
    fold=card.locator('.wr-fold')
    if fold.count():
        assert not fold.evaluate('el=>el.open')
        fold.locator(':scope > summary').click()
        expect(fold.locator('.wr-summary')).to_be_visible()
    box=card.locator('.wr-summary')
    link=box.locator('.wr-business summary')
    for expanded in [False,True,False]:
        if box.locator('.wr-business').evaluate('el=>el.open') != expanded:
            link.click()
        assert box.locator('.wr-business').evaluate('el=>el.open') == expanded
        assert box.evaluate("""box=>box.scrollWidth<=box.clientWidth+1 &&
            [...box.querySelectorAll('.wr-breakdown>div')].every(row=>{
                const [label,pct]=row.children;
                return !row.offsetWidth || (label.getBoundingClientRect().right<=pct.getBoundingClientRect().left+1 &&
                    pct.getBoundingClientRect().right<=box.getBoundingClientRect().right+1)
            })""")
        assert card.evaluate('()=>document.documentElement.scrollWidth<=innerWidth+1')


def check(pw, width, engine):
    quarters=[dict(end='2026-'+month+'-30',salesYoY=n,epsYoY=n+5,margin=60)
              for month,n in [('03',10),('06',20),('09',30)]]
    data=dict(symbol='NVDA',version=1,market=dict(asOf='2026-10-01',relativeVolume=1.3),
              financial=dict(quarters=quarters,years=[dict(end='2025-12-31',fyLabel=2025)],
              mix=dict(fy=2025,basis='Segments',products=[dict(name='Product',pct=80),dict(name='Service',pct=20)],parts=[dict(name='Cloud',pct=60),dict(name='Tools',pct=40)])),news=dict(items=[dict(title='Sample headline',date='2026-09-30',url='https://example.org/news')]),
              analysis=dict(business='ออกแบบชิปประมวลผล'),
              profile=dict(description='<img src=x> literal '+('LongEnglishBusinessDescription'*12)))
    wl=[dict(t='NVDA', x=dict(archived=True,note='keep',watchResearch=data,ladder_watch=False,
                              hw=dict(trigger='keep'),watchOpinions=dict(momentum=dict(level='สูง',at='2025-01-01'))))]
    research=dict(data,symbol='COST',analysis=dict(business='ธุรกิจตัวอย่าง',core=dict(thesis='Core draft',moat='<img src=x> test',
                  breaker='Review condition')),financial=dict(quarters=quarters,years=[dict(end='2024-12-31',sales=10000000),dict(end='2025-12-31',sales=12000000,fyLabel=2025)]))
    wl.append(dict(t='COST',x=dict(ladder_watch=True,ladder_watch_set=True,watchResearch=research)))
    device=make_pw(pw,engine,width,844) if engine=='webkit' else pw
    browser,page,errors,_=C.open_screen(device,width,844,wl=wl)
    try:
        page.set_default_timeout(7000)
        watch=page.locator('#tabWatch .v491-watch-reference')
        watch.locator('[data-rs2-row][data-sym="NVDA"]').click()
        watch.get_by_role('button',name='Restore · Momentum').click()
        page.wait_for_function("()=>!wlItemOf('NVDA').archived && !!wlItemOf('NVDA').watchRestored")
        assert page.evaluate("wlItemOf('NVDA').note==='keep' && wlItemOf('NVDA').hw.trigger==='keep'")
        page.evaluate("()=>{rs2.sheet=false;wlSetView('wl');wl1TrkSet('winner');v491WatchStockOpen('NVDA')}")
        card=watch.locator('.wr:visible')
        expect(card).to_have_count(1)
        first_view(page,card,'momentum',engine,width)
        expect(card.locator('.wr-stats b').first).to_have_text('99')
        if width>=1024:
            expect(watch.locator('[data-v491-watch-stock][data-sym="NVDA"]:visible')).to_contain_text('RS 99')
        check_snapshot(card)
        expect(card.locator('.wr-business')).to_contain_text('80%')
        expect(card).to_contain_text('35%')
        expect(card).to_contain_text('+35%')
        expect(card).to_contain_text('Q3 FY26')
        expect(card.locator('.wr-summary')).to_contain_text('ออกแบบชิปประมวลผล')
        expect(card).not_to_contain_text('Sample headline')
        sources=watch.locator('.wr-sources:visible')
        expect(sources).to_have_count(1)
        expect(sources.locator('a').first).to_be_hidden()
        sources.locator('summary').click()
        expect(sources).to_contain_text('Sample headline')
        expect(sources).to_contain_text('<img src=x> literal')
        assert not sources.locator('img').count()
        sources.locator('summary').click()
        expect(card.locator('.wr-mix')).to_contain_text('60%')
        expect(card.locator('.wr-spark')).to_have_count(3)
        expect(card.locator('.wr-direction').first).to_have_attribute('title','+10 จุดเปอร์เซ็นต์ จากไตรมาสก่อน')
        expect(card.locator('.wr-direction').last).to_have_attribute('title','0 จุดเปอร์เซ็นต์ จากไตรมาสก่อน')
        assert card.evaluate("""el=>[...el.querySelectorAll('.wr-direction')].every(x=>{
            const a=x.firstElementChild.getBoundingClientRect();
            return x.childElementCount===1 && a.width>0 && a.right<=innerWidth+1;
        })""")
        assert page.evaluate("""()=> {
            const q=[{end:'2025-03-31'},{end:'2025-06-30'}];
            const deltas=[-8,-3,-0.5,0,0.5,3,8].map(d=>wrSlope([20,20+d],q,false,'salesYoY').delta);
            const y=[{end:'2024-12-31'},{end:'2025-12-31'}];
            return deltas.join(',')==='-8,-3,-0.5,0,0.5,3,8' &&
                wrSlope([60,60.12],q,false,'margin').delta===0.12 &&
                wrSlope([100,125],y,true,'sales').delta===25 &&
                wrSlope([-2,1],y,true,'eps').delta==null &&
                wrSlope([10,null],q,false,'salesYoY').delta==null &&
                wrSlope([10,20],y,false,'salesYoY').delta==null;
        }""")
        assert not card.locator('img,[data-level][aria-pressed=true]').count()
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
        if os.getenv('WATCH_SHOTS'):
            page.screenshot(path=str(Path(os.environ['WATCH_SHOTS'])/f'{engine}-{width}.png'))
        notes=card.locator('.wr-notes details').first
        notes.locator('summary').click()
        notes.locator('textarea').fill('Review next quarter')
        expect(card.locator('[role=status]')).to_contain_text('ยังไม่บันทึก')
        notes.locator('summary').click()
        card.locator('[data-tag="Guidance Up"]').click()
        expect(card.locator('[data-tag="Guidance Up"]')).to_have_attribute('aria-pressed','true')
        card.locator('[data-level="ต่ำ"]').click()
        card.locator('.wr-save').click()
        page.wait_for_function("()=>wlItemOf('NVDA').watchOpinions?.momentum?.level==='ต่ำ'")
        assert page.evaluate("""()=>{const x=wlItemOf('NVDA');return x.watchOpinions.momentum.tags.includes('Guidance Up')
            && x.watchOpinions.momentum.note==='Review next quarter' && x.watchOpinions.previousMomentum.level==='สูง' && x.hw.trigger==='keep' && !wl1HwDone(x)}""")
        if width>=1024:
            page.evaluate("window.scrollTo(0,document.documentElement.scrollHeight)")
        page.evaluate("()=>{wl1TrkSet('ladder');v491WatchStockOpen('COST')}")
        core=watch.locator('.wr-core:visible')
        expect(core).to_contain_text('Core draft')
        first_view(page,watch.locator('.wr:visible'),'core',engine,width)
        check_snapshot(watch.locator('.wr:visible'))
        expect(core.locator('[data-series="0"]')).to_be_visible()
        expect(core.locator('[data-series="0"] thead')).to_contain_text('FY2024 – FY2025')
        expect(core).to_contain_text('+20% YoY')
        core.locator('[data-series="0"] .wr-trend button').first.click()
        expect(core.locator('.wr-values:visible')).to_contain_text('2024-12-31')
        core.locator('[data-period="1"]').click()
        expect(core.locator('[data-series="1"]')).to_be_visible()
        core.locator('summary').first.click()
        assert not core.locator('img').count()
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
        if os.getenv('WATCH_SHOTS'):
            page.screenshot(path=str(Path(os.environ['WATCH_SHOTS'])/f'core-{engine}-{width}.png'))
        page.evaluate("()=>hwGo('COST')")
        field=page.locator('[data-hw1-f="why"]:visible').first
        field.locator('summary').first.click()
        ta=field.locator('textarea')
        field.locator('details button').first.click()
        expect(ta).to_have_value('Core draft')
        ta.fill('My own view')
        field.locator('details button').first.click()
        expect(ta).to_have_value('My own view')
        assert page.evaluate("!wl1HwDone(wlItemOf('COST'))")
        print('PASS',engine,width,'Core financial periods, AI draft, personal edits and mandatory review')
        assert not errors, errors
        print('PASS',engine,width,'Restore, Watch data, tags, conviction, previous opinion and homework isolation')
    finally:
        browser.close()


if __name__=='__main__':
    with sync_playwright() as pw:
        for width,engine in [(1440,'chromium'),(390,'webkit'),(360,'webkit'),(430,'webkit')]:
            check(pw,width,engine)
