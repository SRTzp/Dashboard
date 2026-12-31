"""Offline WebKit test for the shared Today event inbox and highlight cards."""
from plan_handoff import webkit_fixture, fixture, doc_c, plan_card, sync_playwright


def check(pw, width):
    cards = {"p": plan_card("ABC", 70, 64, px=71, pxDate="2020-01-01", ready=True, track="ladder")}
    browser, _, page, _, errors, _ = fixture.launch(
        webkit_fixture(pw, width < 760), width, 844 if width < 760 else 960,
        doc=doc_c(), cards=cards, clean=True)
    try:
        page.set_default_timeout(4500)
        page.evaluate("""()=>{
          wcMarketData=()=>['AAA','BBB','CCC','DDD','XLK'].map((sym,i)=>({
            id:'test|'+sym,day:'2026-12-29',sym,name:sym,kind:i===4?'flow':'b',
            title:'Test '+sym,why:'Reason '+sym,values:i===4?[[99,99],[101,102]]:[80,91]}));
          switchTab('today');td3SetMode('d');
        }""")
        page.wait_for_timeout(650)
        page.evaluate("todayChanges.sync()")
        find = page.locator
        events = find('.tm-event')
        badge = find('.wcTrigger b')
        dialog = find('#todayChangesDialog')
        assert events.count() == 4, page.evaluate("()=>[typeof uid,document.querySelectorAll('[data-wc-busy]').length,document.querySelectorAll('[data-tm-highlights]').length,document.querySelector('.dailyTools')?.innerText]")
        assert badge.inner_text() == '4'
        events.first.click()
        assert dialog.is_visible() and 'Reason AAA' in dialog.inner_text()
        assert dialog.locator('.wcChart svg').count() == 1
        assert badge.inner_text() == '3'
        dialog.locator('.x').click()
        find('.wcTrigger').click()
        assert 'AAA' not in dialog.inner_text()
        dialog.locator('.wcRowBtn').first.click()
        assert 'Reason BBB' in dialog.inner_text()
        assert find('.tm-event.seen').count() == 2
        dialog.locator('[data-read]').click()
        assert dialog.locator('.wcRowBtn').count() == 2
        dialog.locator('[data-clear]').click()
        dialog.locator('[data-done]').click()
        page.evaluate('()=>{todayChanges.reset();todayChanges.sync()}')
        assert badge.count() == 0 and find('.tm-event.seen').count() == 4
        events.last.click()
        assert 'Reason XLK' in dialog.inner_text() and 'Open Flow' in dialog.inner_text()
        assert dialog.locator('.wcChart svg').count() == 1
        assert dialog.evaluate('el=>el.scrollWidth<=el.clientWidth+1')
        dialog.locator('.x').click()
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
        assert not errors, errors
        print('PASS', width, flush=True)
    finally:
        browser.close()


if __name__ == '__main__':
    with sync_playwright() as pw:
        for width in (390, 1440, 375, 1024):
            check(pw, width)
