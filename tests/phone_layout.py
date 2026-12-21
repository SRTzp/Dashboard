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
                if name == 'Today':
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
                        page.locator('.entrySheet[open]').evaluate('el=>el.close()')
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
