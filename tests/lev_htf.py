"""Offline Momentum Lev setup and ticket checks."""
from plan_handoff import webkit_fixture, fixture, sync_playwright, no_overflow, doc_c, seed
from playwright.sync_api import expect


def check(pw, width, short):
    doc = doc_c()
    for book in doc["books"].values():
        book["trades"] = []
        book["settings"].setdefault("psRisk", {})["minStop"] = {"XAUUSD": 0.3}
    b, _, p, _, errors, _ = fixture.launch(webkit_fixture(pw, width < 760), width,
        844 if width < 760 else 960, doc=doc, cards={}, clean=True, extra=seed)
    try:
        p.set_default_timeout(3500)
        js = p.evaluate
        js("()=>{switchTab('today');td3SetMode('d');acctSwitch('fam');pb2OpenType()}")
        f = p.locator('#deDraft')
        assert js("()=>acctActive==='fam'")
        expect(f.locator('[name=account]')).to_have_value('main')
        js("()=>{bdPopClose();todayBookSelect('fam');pb2OpenType()}")
        expect(f.locator('[name=account]')).to_have_value('fam')
        js("()=>{bdPopClose();switchTab('watch');deWatchPlan('ABC')}")
        expect(f.locator('[name=account]')).to_have_value('fam')
        expect(f.locator('[name=symbol]')).to_have_value('ABC')
        js("()=>{bdPopClose();switchTab('today');todayBookSelect('');pb2OpenType()}")
        expect(f.locator('[name=account]')).to_have_value('main')
        f.locator('[name=strategy]').select_option('S')
        expect(f.locator('[name=low]')).to_be_visible()
        expect(f.locator('[name=htTrend]')).to_be_hidden()
        f.locator('[name=strategy]').select_option('F')
        f.locator('[name=asset]').select_option('XAUUSD')
        f.locator('[data-side=Sell]' if short else '[data-side=Buy]').click()
        expect(f.locator('[name=low]')).to_be_hidden()
        expect(f.locator('[name=htTrend]')).not_to_be_checked()
        f.locator('[name=htTrend]').check()
        expect(f.locator('.primary')).to_be_disabled()
        if short:
            f.locator('[name=htPrice]').fill('2342.5')
        else:
            f.locator('[name=htKey]').check()
        f.locator('.primary').click()
        expect(f).to_be_hidden()
        p.wait_for_function("()=>document.querySelector('.dailyDE')?._full?.rows.some(r=>r.htf)")
        js("()=>{window.pid=document.querySelector('.dailyDE')._full.rows.find(r=>r.htf).planId}")
        assert js('()=>sat7dIdea(pid).setup.keyLevel') == (2342.5 if short else None)
        assert not js('()=>focusInZone(pid)')
        expect(p.locator('[data-lev-edit]')).to_be_visible()
        p.locator('[data-lev-edit]').click()
        expect(p.locator('#sx1Tr [name=htTrend]')).to_be_checked()
        p.locator('[data-pb2-cancel]').click()
        p.locator('.ftPick:visible').first.click()
        focus = p.locator('.tfPage').nth(1)
        focus.locator('.tfSymbol').click()
        p.locator('[data-sx2-edit]:visible').first.click()
        expect(p.locator('#sx1Tr [name=htTrend]')).to_be_checked()
        expect(p.locator('[data-sx1-zone]')).to_have_count(0)
        expect(p.locator('#sx1Tr [name=htPrice]')).to_have_value('2342.5' if short else '')
        p.locator('[data-pb2-save]').click()
        expect(p.locator('[data-pb2-save]')).to_be_hidden()
        focus.locator('.tfAction').click()
        expect(p.locator('.sx1-ticket-help')).to_contain_text('วาง SL '+('เหนือ' if short else 'ใต้'))
        expect(p.locator('[data-sx1-ck]')).to_have_count(2)
        if short:
            p.locator('[data-sx1-ck="0"]').check()
        p.locator('[data-sx1-in=entry]').fill('2342')
        p.locator('[data-sx1-in=sl]').fill('2350' if short else '2334')
        ready = p.locator('[data-sx1-ready]')
        mark = p.locator('[data-sx1-mark]')
        expect(ready).to_be_disabled()
        if short:
            expect(p.locator('[data-sx1-ck="0"]')).to_be_checked()
        else:
            p.locator('[data-sx1-ck="0"]').check()
        expect(ready).to_be_disabled()
        expect(mark).to_be_disabled()
        js('()=>sx1Commit(false)')
        assert not js('()=>sat7dIdea(pid).entry')
        p.locator('[data-sx1-ck="1"]').check()
        expect(ready).to_be_enabled()
        expect(mark).to_be_enabled()
        assert no_overflow(p)
        if short:
            ready.click()
            p.wait_for_function('()=>sat7dIdea(pid).ready')
        else:
            mark.click()
            p.wait_for_function('()=>sat7dIdea(pid).ln4?.placedAt')
        assert js('()=>sat7dIdea(pid).structure_ok && sat7dIdea(pid).ema50_ok')
        expect(p.locator('#sx1Ticket')).to_be_hidden()
        js("()=>pb2OpenEdit(pid,'',true)")
        if short:
            p.locator('[data-lev-edit-cancel]').click()
            expect(p.locator('[data-re4-reason]')).to_be_visible()
            p.locator('[data-re4-keep]').click()
        else:
            expect(p.locator('[data-lev-edit-cancel]')).to_have_count(0)
            js("()=>bdPopClose()")
        js("()=>focusOrder(pid)")
        expect(p.locator('#sx1Ticket')).to_be_visible()
        if short:
            p.locator('[data-lev-cancel]').click()
            expect(p.locator('[data-re4-reason]')).to_be_visible()
            p.locator('[data-re4-keep]').click()
            assert js('()=>sat7dIdea(pid).ready')
        else:
            expect(p.locator('[data-lev-cancel]')).to_have_count(0)
        assert not errors, errors
        print('PASS', width, 'Short' if short else 'Long')
    except Exception:
        print(errors, p.locator('body').inner_text()[-500:])
        raise
    finally:
        b.close()


if __name__ == '__main__':
    with sync_playwright() as pw:
        for w in (390, 1440):
            for short in (True, False):
                check(pw, w, short)
