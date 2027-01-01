"""Current six-tab iPhone and desktop audit with simulated safe insets and mock account data."""
import os
from pathlib import Path
import re
import tempfile

from playwright.sync_api import sync_playwright
import lib_phase39 as fixture
from run_tests_phase363 import make_pw, _PW
import re1c_common as C
import re1d_common as D
import rs2a_common as S

HERE = Path(__file__).resolve().parent


def seed():
    doc = C.doc_c()
    for book in doc['books'].values():
        book['trades'] = []
        book['settings']['equitySnapshots'] = [dict(id='fx', bkkDate=S.CLK[:10], equity=5000000,
                                                    confirmed=True, kind='weekly', fx=33)]
    doc['books']['main']['trades'] = [C.tr(id='t1', sym='NVDA', cur='USD', qty=10, entry=100, sl=90, sl0=90)]
    held = D.plan_card('NVDA', 100, 90, px=112, track='ladder', trade_id='t1',
                       lots=[dict(n=1, px=100, qty=10, stop=90, date='2026-10-01')],
                       status='open', stopHistory=[],
                       entrySplit=dict(account='main', port='comp', symbol='NVDA', price=100,
                                       stop=90, budget=13200, unit=33, units=[33], qty=10))
    held['plan']['ps1']['rows'][0]['qty'] = 10
    held['stop'] = 90
    held['plan']['ps1']['qtyFull'] = 40
    return doc, {'held': held, 'abc': D.plan_card('ABC', 70, 64, px=70, ready=True, track='ladder')}


def check_momentum_jump(page, phone):
    buttons=page.locator('#tabToday .dailyBudget .budgetTitle button:visible')
    if not phone:
        assert not buttons.count()
        return
    assert buttons.count()==1
    assert page.locator("#tabToday .today-risk-pair [data-mp-for]").count()==2
    original=page.locator('#acSw [aria-pressed=true]').get_attribute('data-acsw')
    positions=[]
    for i in range(2):
        row=page.locator('#tabToday .today-risk-pair [data-mp-for]').nth(i)
        page.evaluate('window.scrollTo(0,0)')
        row.locator('.v491-risk-link').tap()
        page.locator('#td4RiskSheet').wait_for(state='visible')
        assert row.locator('strong span').last.inner_text() in page.locator('#td4RiskSheet .v491-risk-sheet-context').inner_text()
        page.locator('[data-td4-rsheet-x]').tap()
        page.locator('#td4RiskSheet').wait_for(state='detached')
        buttons.first.tap()
        page.wait_for_function("""()=>{const el=document.querySelector('#tabToday [data-td6b-card="mom"] .labelcell');
          return el.getBoundingClientRect().top<document.querySelector('#tabsMain').getBoundingClientRect().top-30 && scrollY>0}""")
        page.wait_for_timeout(600)
        stock=page.locator('#tabToday [data-td6b-card="mom"] .labelcell').bounding_box()
        lev=page.locator('#tabToday [data-td6b-card="sat"] .labelcell').bounding_box()
        assert 0<=stock['y']<lev['y'], (stock,lev)
        positions.append(stock['y'])
        assert not page.locator('#td4RiskSheet').count()
        assert page.locator('#tabToday').is_visible()
        assert page.locator('#acSw [aria-pressed=true]').get_attribute('data-acsw')==original
    assert abs(positions[0]-positions[1])<=2, positions
    page.evaluate('window.scrollTo(0,0)')
    print('PASS Today shared Momentum jump and Risk isolation')


def check_new_plan(page, phone, name):
    # Pull up and pause anywhere on the bottom bar. Send the gesture to
    # the real hit target and simulate the trailing compatibility click.
    initial = page.locator('#acSw [data-acsw][aria-pressed=true]').get_attribute('data-acsw')
    if phone:
        target_name = dict(Today='Mix',Mix='Journal',Journal='Watch',Watch='Flow',Flow='Plan',Plan='Today')[name] if page.evaluate("matchMedia('(orientation: portrait)').matches") else 'Plan'
        plan = page.locator('#tabBtn'+target_name)
        plan.evaluate("""async b=>{
          const r=b.getBoundingClientRect(), clientX=r.x+r.width/2, clientY=r.y+r.height/2;
          const target=document.elementFromPoint(clientX,clientY);
          if(!b.contains(target)) throw Error('Tab covered: '+b.id);
          const t={clientX,clientY};
          function send(type,y){
            const e=new Event(type,{bubbles:true,cancelable:true});
            const point={clientX,clientY:y};
            Object.assign(e,{touches:type==='touchend'?[]:[point],changedTouches:[point]});
            target.dispatchEvent(e);
          }
          const dy=matchMedia('(orientation: portrait)').matches?-60:60;
          send('touchstart',clientY);
          const hint=document.getElementById('planPullHint');
          if(dy<0){
            send('touchmove',clientY-16);
            const box=hint.getBoundingClientRect();
            if(hint.dataset.state!=='pull' || !box.width || box.bottom>r.top ||
               getComputedStyle(hint).pointerEvents!=='none') throw Error('Missing or obstructive Plan hint');
          }
          send('touchmove',clientY+dy);
          if(dy<0){
            if(hint.dataset.state!=='ready') throw Error('Missing ready cue');
            await new Promise(resolve=>setTimeout(resolve,220));
            if(hint.getBoundingClientRect().width) throw Error('Plan hint remained open');
            if(!document.querySelector('#bdPop [data-pb2-step="type"]')) throw Error('Pull did not open before release');
          }
          send('touchend',clientY+dy);
          b.click();
        }""")
    else:
        page.keyboard.press('p')
    picker = page.locator('#bdPop [data-pb2-step="type"]')
    picker.wait_for(state='visible')
    if phone and page.evaluate("matchMedia('(orientation:portrait) and (max-width:600px)').matches"):
        picker.evaluate("""panel=>{
          const body=panel.closest('#pb2Body');
          if(!panel.closest('#bdPop.planPull')) throw Error('Missing Plan pull class');
          if(body.scrollWidth>body.clientWidth+1) throw Error('Plan picker overflow');
          const colors={S:'rgb(8, 106, 206)',D:'rgb(7, 133, 102)',F:'rgb(136, 93, 199)'};
          const options=panel.querySelectorAll('[data-bd-opt]');
          if(!options.length) throw Error('No strategies');
          for(const b of options){
            const dot=getComputedStyle(b,'::before');
            if(dot.backgroundColor!==colors[b.dataset.bdOpt] || dot.height!=='8px')
              throw Error('Strategy color missing '+b.dataset.bdOpt);
            if(!b.querySelector('.bd-m').getBoundingClientRect().height) throw Error('Hidden risk detail');
          }
        }""")
    account = page.locator('#acSw [data-acsw][aria-pressed=true]').get_attribute('data-acsw')
    assert account == initial
    # An explicit Plan account is preserved. Verify both picker directions
    # without switching the underlying book.
    selected = picker.locator('[data-lr-nacct][aria-pressed=true]')
    assert selected.get_attribute('data-lr-nacct') == initial
    if initial != 'main':
        for target in ('main', initial):
            picker.locator(f'[data-lr-nacct="{target}"]').click()
            assert selected.get_attribute('data-lr-nacct') == target
            assert page.locator('#acSw [data-acsw][aria-pressed=true]').get_attribute('data-acsw') == initial
    assert page.locator('#tab'+name).is_visible()
    if name == 'Watch':
        picker.locator('[data-bd-opt="F"]').click()
        page.locator('#bdPop [data-pb2-back]').click()
        picker.wait_for(state='visible')
    picker.locator('[data-bd-popx]').click()
    page.locator('#bdPop').wait_for(state='detached')
    assert page.locator('#tab'+name).is_visible()
    assert page.locator('#acSw [data-acsw][aria-pressed=true]').get_attribute('data-acsw') == initial
    print('PASS New plan and return', name, account)


def run(pw, w, h, top, bottom, engine='webkit'):
    phone = w < 900
    print(f'Opening {engine} {w}x{h} · inset {top}/{bottom}', flush=True)
    html = (HERE.parent / 'index.html').read_text()
    # Mobile emulation otherwise returns zero for CSS env() even with an iPhone UA.
    for edge, px in [('top', top), ('bottom', bottom)]:
        html = re.sub(r'env\(safe-area-inset-' + edge + r'[^)]*\)', f'{px}px', html)
    doc, cards = seed()
    device = make_pw(pw, engine, w, h) if phone else _PW(pw, engine, {})
    with tempfile.NamedTemporaryFile('w', suffix='.html', dir=HERE.parent) as copy:
        copy.write(html)
        copy.flush()
        old = fixture.INDEX
        fixture.INDEX = copy.name
        try:
            browser, _, page, _, errors, _ = fixture.launch(device, w, h, doc=doc, cards=cards,
                                                            clean=True, iso=S.CLK)
        finally:
            fixture.INDEX = old
        try:
            assert page.evaluate('innerWidth') == w
            shots = os.environ.get('PHONE_SHOTS')
            page.set_default_timeout(8000)
            # Verify the default five visible tabs before the six-tab compatibility audit.
            assert page.locator("#tabsMain .tabbtn:visible").evaluate_all("els=>els.map(x=>x.id)") == [
                "tabBtnToday","tabBtnFlow","tabBtnWatch","tabBtnJournal","tabBtnMix"]
            # Exercise the six-tab header and full strategy picker in this legacy layout audit.
            page.evaluate("()=>{v491Parking.set('nav.planTab');v491Parking.set('plan.fullPicker')}")
            audit = (HERE / 'phone_layout.js').read_text()
            failures = []
            def capture(name, stage=None):
                label = stage or ('Port' if name == 'Mix' else name)
                result = page.evaluate(audit, dict(name=name, topInset=top, bottomInset=bottom,
                                                   phone=phone, stage=stage))
                failures.extend(result)
                print(engine, w, label, result or 'OK', flush=True)
                if shots:
                    path = Path(shots) / f'{engine}-{w}-{label}.png'
                    page.screenshot(path=str(path), scale='css', timeout=10000)
            for name in ['Today', 'Plan', 'Flow', 'Watch', 'Journal', 'Mix']:
                print('Checking', name, flush=True)
                page.locator('#tabBtn'+name).click()
                page.locator('#tab'+name).wait_for(state='visible')
                page.evaluate('window.scrollTo(0,0)')
                page.wait_for_timeout(400)
                capture(name)
                check_new_plan(page, phone, name)
                if name in ('Journal','Mix'):
                    scope = 'journal' if name == 'Journal' else 'port'
                    for choice in ('both','main'):
                        control = page.locator(f'[data-lr-sw="{scope}"] [data-lr-sw-v="{choice}"]:visible')
                        control.click()
                        assert control.get_attribute('aria-pressed') == 'true'
                        assert page.locator('#acSw [data-acsw="main"]').get_attribute('aria-pressed') == 'true'
                    print('PASS account filter round trip', scope)
                if name == 'Plan':
                    for account in ('fam','main'):
                        page.locator(f'#acSw [data-acsw="{account}"]').click()
                        page.locator(f'#acSw [data-acsw="{account}"][aria-pressed=true]').wait_for()
                        check_new_plan(page, phone, name)
                if name == 'Today':
                    check_momentum_jump(page, phone)
                    # Entry history is available in Manage Plans.
                    page.locator("#tabToday .ftManage").click()
                    btn = page.locator('#tabToday button.entryDots[data-entry-id="held"]:visible')
                    more = page.locator('[data-td6d-head="comp"]:visible')
                    if not btn.count() and more.count():
                        more.first.click()
                    if btn.count():
                        btn.first.evaluate("b=>b.scrollIntoView({block:'center'})")
                        page.wait_for_timeout(300)
                    capture(name, 'entries')
                    if btn.count():
                        btn.first.click()
                        page.wait_for_selector('.entrySheet[open]')
                        page.locator('.entrySheet[open]').evaluate('el=>Promise.all(el.getAnimations().map(a=>a.finished))')
                        capture(name, 'sheet')
                        page.locator('.entrySheet[open] header button').click()
                        page.locator('.entrySheet[open]').wait_for(state='detached')
            return failures + errors
        finally:
            browser.close()


if __name__ == '__main__':
    failures = []
    with sync_playwright() as pw:
        devices = [(430, 932, 59, 34), (390, 844, 47, 34), (375, 667, 0, 0)]
        if os.environ.get('CHECK_DESKTOP') == '1':
            devices += [(1440, 900, 0, 0, 'webkit'), (1280, 800, 0, 0, 'chromium')]
        for device in devices:
            failures.extend(run(pw, *device))
    if failures:
        raise AssertionError(failures)
    print('PASS six tabs across', len(devices), 'viewports')
