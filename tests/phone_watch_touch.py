"""Additional WebKit touch checks against the real dashboard and mock Firestore."""
import os
from pathlib import Path
import re
import tempfile
import traceback
from playwright.sync_api import sync_playwright, expect
import lib_phase39 as fixture
import rs2a_common as screen
from run_tests_phase363 import make_pw
import phone_layout

ROOT = Path(__file__).resolve().parents[1]
SHOTS = Path(os.environ['PHONE_SHOTS'])


def stock(symbol, core):
    years = [dict(end=f'{y}-12-31', fyLabel=y, sales=10**9*(y-2019)) for y in range(2021, 2026)]
    quarters = [dict(end=f'2026-{m}-30', epsYoY=x, salesYoY=6.71, margin=21.15)
                for m, x in zip(['03','06','09'], [84.94,-5.77,2.87])]
    mix = dict(fy=2025,basis='Segments',parts=[
        dict(name='Compute and Networking Infrastructure',pct=30.57),
        dict(name='Mission Systems',pct=26.39),dict(name='Space Systems',pct=24.47),
        dict(name='Defense Systems',pct=18.57)])
    data = dict(symbol=symbol,version=1,market=dict(relativeVolume=1.3,asOf='2026-10-01'),
                profile=dict(description='LongEnglishCompanyName'*16),
                analysis=dict(business='ทดสอบชื่อผลิตภัณฑ์และคำอธิบายธุรกิจแบบยาวบนหน้าจอมือถือ '*6),
                financial=dict(quarters=quarters,years=years,mix=mix))
    return dict(t=symbol,x=dict(watchResearch=data,ladder_watch=core,ladder_watch_set=True))


def journey(pw,w,h,top,bottom):
    html=(ROOT/'index.html').read_text()
    for edge,px in [('top',top),('bottom',bottom)]:
        html=re.sub(r'env\(safe-area-inset-'+edge+r'[^)]*\)',f'{px}px',html)
    with tempfile.NamedTemporaryFile('w',suffix='.html',dir=ROOT) as temp:
        temp.write(html)
        temp.flush()
        old=fixture.INDEX
        fixture.INDEX=temp.name
        try:
            browser,page,errors,_=screen.open_screen(make_pw(pw,'webkit',w,h),w,h,
                wl=[stock('NVDA',False),stock('COST',True)])
        finally:
            fixture.INDEX=old
        try:
            page.set_default_timeout(7000)
            page.evaluate("()=>{wlSetView('wl');wl1TrkSet('winner')}")
            dialog=page.locator('.v491-watch-dialog[open]:visible')
            def audit(stage):
                page.wait_for_timeout(250)
                page.screenshot(path=str(SHOTS/f'touch-{w}-{stage}.png'),scale='css')
                problems=dialog.evaluate("""d=>{
                    const issues=[];
                    for(const el of [document.documentElement,d,...d.querySelectorAll('.wr-summary,.wr-scroll,.wr-chips')]){
                      if(el.clientWidth && el.scrollWidth>el.clientWidth+1)
                        issues.push([el.className,el.scrollWidth,el.clientWidth]);
                    }
                    for(const el of d.querySelectorAll('.wr-breakdown>div')){
                      const a=el.firstElementChild.getBoundingClientRect(),b=el.lastElementChild.getBoundingClientRect();
                      if(a.width && a.right>b.left+1) issues.push('revenue overlap');
                    }
                    for(const cell of d.querySelectorAll('.wr-trend tbody td[title]')){
                      if(!cell.offsetWidth) continue;
                      const range=document.createRange();
                      range.selectNodeContents(cell.querySelector('b') || cell);
                      const lines=Array.from(range.getClientRects(),r=>Math.round(r.top));
                      if(new Set(lines).size>1 || cell.scrollWidth>cell.clientWidth+1)
                        issues.push(['split or clipped metric',cell.textContent]);
                    }
                    for(const el of d.querySelectorAll('.wr-direction')){
                      if(el.offsetWidth && (el.children.length!==1 || !el.querySelector('.wr-spark')))
                        issues.push('trend');
                    }
                    return issues;
                }""")
                assert not problems,(w,stage,problems)
                assert not errors,errors
            for sym,track in [('NVDA','winner'),('COST','ladder')]:
                page.evaluate('(track)=>wl1TrkSet(track)',track)
                row=page.locator(f'[data-v491-watch-stock][data-sym="{sym}"] button.row:visible')
                row.tap()
                expect(dialog).to_be_visible()
                expect(dialog).to_contain_text(sym)
                fold=dialog.locator('.wr-fold > summary')
                expect(fold).to_be_visible()
                expect(dialog.locator('.wr-summary')).to_be_hidden()
                fold.tap()
                expect(dialog.locator('.wr-summary')).to_be_visible()
                business_toggle=dialog.locator('.wr-business summary')
                audit(sym)
                business_toggle.tap()
                expect(dialog.locator('.wr-business[open]')).to_be_visible()
                audit(sym+'-expanded')
                business_toggle.tap()
                if track=='ladder':
                    dialog.locator('[data-period="1"]').tap()
                    expect(dialog.locator('[data-series="1"]')).to_be_visible()
                    page.evaluate('renderWatchlist()')
                    expect(dialog.locator('[data-period="1"]')).to_have_attribute('aria-pressed','true')
                    expect(dialog.locator('[data-series="1"]')).to_be_visible()
                    expect(dialog.locator('[data-series="0"]')).to_be_hidden()
                metric=dialog.locator('.wr-trend button:visible').first
                metric.tap()
                expect(dialog.locator('.wr-explain:visible')).to_contain_text('+8.64')
                audit(sym+'-delta')
                metric.tap()
                if track=='winner':
                    dialog.locator('.wr-notes summary').first.tap()
                    note=dialog.locator('.wr-notes textarea')
                    note.tap()
                    note.fill('ทดสอบข้อความบนมือถือ')
                    # Stress a smaller viewport while focused. This does not emulate the iOS keyboard.
                    page.set_viewport_size(dict(width=w,height=max(w+30,h-270)))
                    expect(note).to_be_focused()
                    note.scroll_into_view_if_needed()
                    audit('short')
                    page.set_viewport_size(dict(width=w,height=h))
                    expect(note).to_have_value('ทดสอบข้อความบนมือถือ')
                    note.blur()
                dialog.locator('[data-lr5-close]').tap()
                expect(dialog).to_have_count(0)
                expect(row).to_be_visible()
            for name in ['Today','Plan','Flow','Watch','Journal','Mix','Today']:
                page.locator('#tabBtn'+name).tap()
                expect(page.locator('#tab'+name)).to_be_visible()
                page.evaluate('window.scrollTo(0,document.documentElement.scrollHeight)')
                page.wait_for_timeout(300)
                assert page.evaluate("""()=>[...document.querySelectorAll('#tabsMain .tabbtn')].every(b=>{
                    const r=b.getBoundingClientRect();
                    return b.contains(document.elementFromPoint(r.x+r.width/2,r.y+r.height/2));
                })"""),(name,'navigation blocked after scroll')
            assert not errors,errors
            print('PASS touch',w,h,'Watch, Core, note, close and six tabs after scroll')
        except Exception:
            page.screenshot(path=str(SHOTS/f'failure-{w}.png'),scale='css')
            raise
        finally:
            browser.close()


if __name__=='__main__':
    failures=[]
    with sync_playwright() as pw:
        for size in [(430,932,59,34),(390,844,47,34),(375,667,0,0),(320,568,0,0)]:
            try:
                journey(pw,*size)
            except Exception:
                traceback.print_exc()
                failures.append(size)
        failures.extend(phone_layout.run(pw,393,852,59,34))
    if failures:
        raise AssertionError(failures)
    print('PASS additional iPhone checks')
