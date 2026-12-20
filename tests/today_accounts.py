"""Offline checks for shared Today and Watch navigation."""
from playwright.sync_api import sync_playwright, expect

import lib_phase39 as fixture
from re1c_common import doc_c
from re1d_common import no_overflow, plan_card


def check(pw, width):
    cards = {key: plan_card("ABC", entry, entry - 6, px=entry, ready=True,
                            acct=key, track="ladder") for key, entry in (("main", 70), ("fam", 80))}
    browser, _, page, _, errors, dialogs = fixture.launch(
        pw, width, 900 if width >= 1024 else 844, doc=doc_c(), cards=cards, clean=True)
    try:
        page.set_default_timeout(4000)
        today = page.locator("#tabToday")
        expect(today).to_be_visible()
        actions = today.locator("[data-focus-do] [data-today-owner]")
        expect(actions).to_have_count(2)
        risk = today.locator(".today-risk-pair")
        expect(risk).to_have_count(1)
        expect(risk.locator("[data-mp-for]")).to_have_count(2)
        assert risk.evaluate("""el=>el.scrollWidth <= el.clientWidth + 1 &&
            [...el.querySelectorAll('[data-mp-for]')].every(row=>
              row.scrollWidth <= row.clientWidth + 1)""")
        before = actions.all_inner_texts()
        assert actions.evaluate_all("""rows=>rows.every(row=>{
            const box = row.getBoundingClientRect();
            return [...row.querySelectorAll('.routeInfo, small, button')].every(el=>
                el.getBoundingClientRect().right <= box.right + 1);
        })""")
        # A refused account switch must never open the other book's ticket.
        page.evaluate("serverConfirmed = false")
        today.locator('[data-focus-do] [data-today-owner="fam"] [data-td6c-doact]').click()
        assert dialogs and "Not synced" in dialogs[0]
        assert page.evaluate("acctActive") == "main"
        expect(page.locator("#bdPop")).to_have_count(0)
        page.evaluate("serverConfirmed = true")

        for key, name in (("fam", "Family"), ("main", "Main")):
            row = today.locator(f'[data-focus-do] [data-today-owner="{key}"]')
            expect(row.locator(".today-account")).to_have_text(name)
            expect(today.locator(f'[data-td6b-cards] [data-today-owner="{key}"]:visible .today-account')).to_be_visible()
            expect(today.locator(f'[data-mp-for="{key}"]')).to_be_visible()
            assert no_overflow(page)
            row.locator("[data-td6c-doact]").click()
            expect(page.locator("#bdPop")).to_be_visible()
            expect(page.locator("#bdPop")).to_contain_text(f"records to {name} only")
            expect(page.locator("#bdPop")).to_contain_text("80" if key == "fam" else "70")
            assert page.evaluate("acctActive") == key
            page.locator("#bdPop .uX").click()
            assert actions.all_inner_texts() == before
            assert page.evaluate("['main','fam'].map(id=>bdById(id).status)") == ["plan", "plan"]
        for key in ("fam", "main"):
            today.locator(f'[data-mp-for="{key}"] .v491-risk-link').click()
            expect(page.locator(".v491-risk-sheet-context b")).to_have_text(
                "Momentum · Family" if key == "fam" else "Momentum · Main")
            page.locator("[data-td4-rsheet-x]").click()
            assert page.evaluate("acctActive") == "main"

        page.evaluate("()=>{switchTab('watch');wlSetView('screen')}")
        def tab_box():
            return page.wait_for_function("""()=>{
                const el = document.querySelector('#tabWatch [data-wl1-segs]');
                return el?.offsetWidth && el.getBoundingClientRect().toJSON();
            }""").json_value()
        baseline = tab_box()
        for seg in ("my", "ai"):
            page.evaluate("s=>{wlSetView('idea');nt1SegSet(s)}", seg)
            pos = tab_box()
            assert all(abs(pos[k]-baseline[k]) < 1 for k in ("x", "y", "height")), (baseline, pos)
            assert no_overflow(page)
        assert not errors, errors
        print("PASS", width)
    finally:
        browser.close()


if __name__ == "__main__":
    with sync_playwright() as playwright:
        for w in (1440, 1024, 390):
            check(playwright, w)
