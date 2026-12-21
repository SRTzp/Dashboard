"""Current six-tab iPhone audit with simulated safe insets and mock account data."""
import os
from pathlib import Path
import re
import tempfile

from playwright.sync_api import sync_playwright
import lib_phase39 as fixture
from run_tests_phase363 import make_pw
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


def run(pw, w, h, top, bottom):
    html = (HERE.parent / 'index.html').read_text()
    # Mobile emulation otherwise returns zero for CSS env() even with an iPhone UA.
    for edge, px in [('top', top), ('bottom', bottom)]:
        html = re.sub(r'env\(safe-area-inset-' + edge + r'[^)]*\)', f'{px}px', html)
    doc, cards = seed()
    device = make_pw(pw, 'webkit', w, h)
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
            if shots:
                Path(shots).mkdir(exist_ok=True, parents=True)
                page.expose_function('savePhoneView', lambda name: page.screenshot(
                    path=str(Path(shots) / f'{w}-{name}.png'), scale='css'))
            result = page.evaluate('(' + (HERE / 'phone_layout.js').read_text() + ')', top)
            print('WebKit', w, h, result)
            return result['failures'] + errors
        finally:
            browser.close()


if __name__ == '__main__':
    failures = []
    with sync_playwright() as pw:
        for device in [(430, 932, 59, 34), (390, 844, 47, 34), (375, 667, 0, 0)]:
            failures.extend(run(pw, *device))
    if failures:
        raise AssertionError(failures)
    print('PASS phone layout · six tabs · three viewports')
