"""Watch refresh round trip, mock Firestore only. Optional WATCH_SHOTS directory."""
import os
from pathlib import Path
from playwright.sync_api import sync_playwright, expect
from run_tests_phase363 import make_pw
import rs2a_common as C


def check(pw, width, engine):
    quarters=[dict(end='2026-'+month+'-30',salesYoY=n,epsYoY=n+5,margin=60)
              for month,n in [('03',10),('06',20),('09',30)]]
    data=dict(symbol='NVDA',version=1,market=dict(asOf='2026-10-01',relativeVolume=1.3),
              financial=dict(quarters=quarters),news=dict(items=[]),
              profile=dict(description='<img src=x> literal'))
    wl=[dict(t='NVDA', x=dict(archived=True,note='keep',watchResearch=data,ladder_watch=False,
                              hw=dict(trigger='keep'),watchOpinions=dict(momentum=dict(level='สูง',at='2025-01-01'))))]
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
        expect(card).to_contain_text('35%')
        assert not card.locator('img,[data-level][aria-pressed=true]').count()
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
        if os.getenv('WATCH_SHOTS'):
            page.screenshot(path=str(Path(os.environ['WATCH_SHOTS'])/f'{engine}-{width}.png'))
        card.locator('[data-tag="Guidance Up"]').click()
        card.locator('[data-level="ต่ำ"]').click()
        card.locator('.wr-save').click()
        page.wait_for_function("()=>wlItemOf('NVDA').watchOpinions?.momentum?.level==='ต่ำ'")
        assert page.evaluate("""()=>{const x=wlItemOf('NVDA');return x.watchOpinions.momentum.tags.includes('Guidance Up')
            && x.watchOpinions.previousMomentum.level==='สูง' && x.hw.trigger==='keep' && !wl1HwDone(x)}""")
        assert not errors, errors
        print('PASS',engine,width,'Restore, Watch data, tags, conviction, previous opinion and homework isolation')
    finally:
        browser.close()


if __name__=='__main__':
    with sync_playwright() as pw:
        for width,engine in [(1440,'chromium'),(390,'webkit'),(360,'webkit'),(430,'webkit')]:
            check(pw,width,engine)
