"""Cancel an accidental HTF setup using isolated, synthetic accounts."""
from plan_handoff import webkit_fixture, fixture, sync_playwright, no_overflow, doc_c
from playwright.sync_api import expect


def check(pw, width):
    b, _, p, _, errors, _ = fixture.launch(webkit_fixture(pw, width < 760), width,
        844 if width < 760 else 960, doc=doc_c(), cards={}, clean=True)
    try:
        p.set_default_timeout(4000)
        js = p.evaluate
        js("()=>{switchTab('today');td3SetMode('d')}")
        for acct in ['main', 'fam']:
            js("acct=>{todayBookSelect(acct);pb2OpenType()}", acct)
            f = p.locator('#deDraft')
            f.locator('[name=asset]').select_option('XAUUSD')
            f.locator('[name=htTrend]').check()
            f.locator('[name=htPrice]').fill('2342.5')
            f.locator('.primary').click()
            expect(p.locator('[data-lev-cancel]')).to_be_visible()
            js("()=>{window.pid=SX1.id}")
            p.locator('[data-lev-cancel]').click()
            expect(p.locator('[data-sx2-q]')).to_contain_text('Main' if acct=='main' else 'Family')
            assert no_overflow(p)
            p.locator('[data-sx2-keep]').click()
            assert js('()=>!!bdById(pid)')
            p.locator('.ftPick:visible').first.click()
            focus = p.locator('.tfPage').nth(1)
            if acct=='main':
                focus.locator('.tfAction').click()
                p.locator('[data-lev-cancel]').click()
            else:
                focus.locator('.tfSymbol').click()
                p.locator('[data-sx2-m-cancel]:visible').first.click()
            js("()=>{window.origWrite=tdCanWrite;tdCanWrite=()=>false}")
            p.locator('[data-sx2-cancel-ok]').click()
            expect(p.locator('[data-sx2-error]')).to_contain_text('Sync')
            assert js('()=>!!bdById(pid)')
            js("()=>{tdCanWrite=window.origWrite}")
            p.locator('[data-sx2-cancel-ok]').click()
            p.wait_for_function("()=>!bdById(pid)&&sat7dIdea(pid)?.status==='cancelled'")
            expect(p.locator('[data-sx2-cancel-ok]')).to_be_hidden()
            assert js("()=>!pb2ExistingIdea('XAUUSD',acctActive)&&!levLive.priority().some(h=>h.p.id===pid)")
            assert not errors, errors
            print('PASS', width, acct, 'Keep, sync guard, cancel and release')
    finally:
        b.close()


if __name__ == '__main__':
    with sync_playwright() as pw:
        for w in (390,1440):
            check(pw,w)
