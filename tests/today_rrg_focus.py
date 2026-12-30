"""Offline WebKit checks for Daily RRG sorting and plan levels."""
from plan_handoff import webkit_fixture, fixture, doc_c, plan_card, no_overflow, sync_playwright


def check(pw, width):
    cards = {"p": plan_card("ABC", 70, 64, px=71, pxDate="2020-01-01", ready=True, track="ladder")}
    browser, _, page, _, errors, _ = fixture.launch(
        webkit_fixture(pw, width < 760), width, 844 if width < 760 else 960,
        doc=doc_c(), cards=cards, clean=True)
    try:
        page.set_default_timeout(4500)
        page.evaluate("()=>{switchTab('today');td3SetMode('d')}")
        page.wait_for_timeout(650)
        page.locator(".ftPick").first.click()
        focus = page.locator(".tfPage").nth(1)
        print(width, focus.inner_text(), flush=True)
        assert focus.locator(".tfRail i").count() >= 2
        assert focus.locator(".tfNow").count() == 0 and "Manual · 2020-01-01 · Stale" in focus.inner_text() and "$71.00" in focus.inner_text()
        page.evaluate("""()=>{
          const node=document.createElement('div');
          renderTodayFocus(node,{rows:[{id:'a',symbol:'ABC',entry:70,sl:64,last:71,stage:'holding'}],queue:[],phone:innerWidth<760});
          if(node.querySelectorAll('.tfPage:nth-child(2) .tfNow').length!==1)throw Error('missing Now');
          flowRrgView=(r,k)=>({rows:(k==='D'?['XLU','XLB','XLC','XBI']:['XLF','XBI','XLU','XLB'])
            .map((sym,i)=>({sym,quad:'lead',relative5:3-i*2,date:'2026-12-28'}))});
          lr4ChartHtml=()=>'<div>preview</div>';
          fullToday.refresh(document.querySelector('#tabToday'));
        }""")
        box = page.locator('[data-today-rrg]')
        def symbols():
            return box.locator('[data-tm-sector]').evaluate_all('els=>els.map(x=>x.dataset.tmSector)')
        def click(selector):
            box.locator(selector).click()
        assert symbols() == ['XLU','XLB','XLC'], symbols()
        click('[data-tm-sort=W]')
        assert symbols() == ['XLF','XBI','XLU']
        assert not box.locator('details[open]').count()
        click('[data-tm-sort=W]')
        assert symbols() == ['XLB','XLU','XBI']
        click('[data-tm-expand]')
        assert len(set(symbols())) == page.evaluate('RRG_SYMS.length') == len(symbols())
        assert symbols()[:4] == ['XLB','XLU','XBI','XLF']
        assert '—' in box.locator('[data-tm-sector=XLF]').inner_text()
        assert no_overflow(page)
        click('summary')
        click('[data-tm-period=W]')
        click('[data-tm-sort=D]')
        assert symbols()[:4] == ['XLU','XLB','XLC','XBI']
        assert box.locator('details[open] [data-tm-period=W][aria-pressed=true]').count()==1
        click('[data-tm-expand]')
        click('[data-tm-sort=D]')
        assert symbols() == ['XBI','XLC','XLB']
        assert not errors, errors
        print("PASS", width, flush=True)
    finally:
        browser.close()


if __name__ == '__main__':
    with sync_playwright() as pw:
        for width in (390,1440,375,1024):
            check(pw,width)
