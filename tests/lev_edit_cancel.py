"""Exercise Edit Plan on synthetic old Zone and new HTF records only."""
from plan_handoff import webkit_fixture, fixture, sync_playwright, no_overflow, doc_c
from playwright.sync_api import expect


def check(pw, width):
    browser, _, page, _, errors, _ = fixture.launch(
        webkit_fixture(pw, width < 760), width, 844 if width < 760 else 960,
        doc=doc_c(), cards={}, clean=True)
    try:
        page.set_default_timeout(4500)
        js, loc = page.evaluate, page.locator
        assert js('()=>!!window.firebase.__mockDb')
        js("()=>{switchTab('today');td3SetMode('d')}")
        focus = loc('.tfPage').nth(1)
        cancel = loc('[data-lev-edit-cancel]')
        def press(button):
            if width < 760:
                button.tap()
            else:
                button.click()

        for legacy, account in [(True, 'fam'), (False, 'main')]:
            js("""async ([legacy,account])=>{
              todayBookSelect(account);
              window.pid='mock-edit-'+account;
              await sat7dWrite('satIdeas',pid,{asset:'XAUUSD',pb_acct:account,
                bias:'Short',v3:true,v2:true,sleeve:'main',week:wpWeekKey(),
                status:'active',accts:{},sx1:true,sx1_zone:legacy?'4500–4550':null,
                setup:legacy?{trend:true,acts:['range']}:{htf:true,trend:true,keyLevel:4500,acts:['htfKey']},
                ema50_ok:legacy,structure_ok:legacy});
              todayRefresh(true)
            }""", [legacy, account])
            press(loc('.ftPick:visible').first)

            def edit():
                press(focus.locator('.tfAction'))
                if not legacy:
                    press(loc('[data-lev-edit]'))
                expect(cancel).to_be_visible()
                expect(loc('[data-sx1-zone]' if legacy else '#sx1Tr [name=htPrice]')).to_be_visible()
                assert no_overflow(page)

            edit()
            press(loc('[data-pb2-cancel]'))
            assert js("()=>sat7dIdea(pid).status==='active'")
            edit()
            press(cancel)
            expect(loc('[data-sx2-q]')).to_contain_text('Family' if legacy else 'Main')
            press(loc('[data-sx2-keep]'))
            assert js("()=>sat7dIdea(pid).status==='active'")
            edit()
            press(cancel)
            press(loc('[data-sx2-cancel-ok]'))
            page.wait_for_function("()=>!bdById(pid)&&sat7dIdea(pid)?.status==='cancelled'")
            expect(loc('[data-sx2-cancel-ok]')).to_be_hidden()
            assert not errors, errors
            print('PASS Edit Plan', width, account, 'Zone' if legacy else 'HTF', 'close, keep, confirm')
    finally:
        browser.close()


if __name__ == '__main__':
    with sync_playwright() as pw:
        for w in (390, 1440):
            check(pw, w)
