#!/usr/bin/env python3
"""Exercise the default Focus workflow with offline fixtures on phone and desktop.

Run with python3 tests/focus_v2.py.
"""
import re
import traceback

from playwright.sync_api import expect, sync_playwright

import lib_phase39 as fixture
from re1c_common import doc_c
from re1d_common import no_overflow, plan_card, width_evidence


def observe_startup(page):
    # Observe before sign-in so a short-lived startup overlay still counts.
    page.evaluate("""() => {
        localStorage.setItem('dash.nudgeTest', '1');
        window.focusTestNudges = 0;
        new MutationObserver(records => {
            for (const record of records) {
                for (const node of record.addedNodes) {
                    if (node.nodeType === 1 &&
                        (node.matches('[data-ng1]') || node.querySelector('[data-ng1]'))) {
                        window.focusTestNudges++;
                    }
                }
            }
        }).observe(document.body, {childList: true, subtree: true});
    }""")


def open_plan(page, asset, zone, *, target="main"):
    new = page.locator("#tabToday .dailyTools .newPlanDE:visible, #hdrPlanBtn:visible").first
    if new.is_visible():
        new.click()
    else:
        page.locator("#hdrMoreBtn").click()
        page.locator("#moreMenu").get_by_role("menuitem", name="New plan").click()
    # New plans start in Main even when viewing Family.
    picker = page.locator('#bdPop [data-pb2-step="type"]')
    selected = picker.locator('[data-lr-nacct][aria-pressed="true"]')
    expect(selected).to_have_attribute("data-lr-nacct", "main")
    if target != "main":
        picker.locator(f'[data-lr-nacct="{target}"]').click()
        expect(selected).to_have_attribute("data-lr-nacct", target)
    expect(page.locator(f'#acSw [data-acsw="{target}"]')).to_have_attribute("aria-pressed", "true")
    page.locator('#bdPop [data-bd-opt="F"]').click()
    page.locator(f'#bdPop [data-pb2-asset="{asset}"]').click()
    form = page.locator("[data-sx1-form]")
    form.locator('[data-pb2-tg="ema"][data-v="1"]').click()
    form.locator('[data-mp3-act="range"]').click()
    save = form.locator("[data-sx1-save]")
    expect(save).to_be_disabled()
    form.locator("[data-sx1-zone]").fill(zone)
    expect(save).to_be_enabled()
    assert no_overflow(page), ("Stage 1 form overflows horizontally", width_evidence(page))
    save.click()
    expect(form).to_be_hidden()
    idea = page.wait_for_function(
        """asset => satIdeasList.find(i => i.asset === asset && i.sx1)?.id""",
        arg=asset,
    )
    return idea.json_value()


def go(page, name):
    page.locator(f"#tabBtn{name}").click()


def account(page, key):
    tools = page.locator("#tabToday .dailyTools")
    if tools.is_visible():
        # Switch the active book, then restore Both for the cross-account pin checks.
        picker = tools.locator("select.compactBook")
        for value in (key, ""):
            if picker.is_visible():
                picker.select_option(value=value)
                expect(picker).to_have_value(value)
            else:
                choice = tools.locator(f'.today-books button[value="{value}"]')
                choice.click()
                expect(choice).to_have_attribute("aria-pressed", "true")
            assert page.evaluate("()=>acctActive") == key
        return
    button = page.locator(f'[data-acsw="{key}"]')
    button.click()
    expect(button).to_have_attribute("aria-pressed", "true")


def setup(page, plan_id, top=False):
    selector = f'#tabToday [data-focus-setup="{plan_id}"]'
    suffix = "[data-focus-top]" if top else ":not([data-focus-top])"
    return page.locator(f"{selector}{suffix}:visible")


def idea(page, plan_id):
    return page.evaluate("id => sat7dIdea(id)", plan_id)


def trades_for(page, asset):
    return page.evaluate(
        """asset => Object.fromEntries(['main', 'fam'].map(acct =>
            [acct, (getBook(acct).trades || []).filter(t => t.sym === asset)]))""",
        asset,
    )


def holdings(page, asset):
    return page.locator(f'#tabMix [data-lr5c-row="{asset}"]')


def stage(page, key):
    segment = page.locator(f'[data-bd-segbtn="{key}"]')
    if segment.is_visible():
        segment.click()


def order_dialog(row, method):
    choice = row.locator(f'[data-focus-method="{method}"]')
    expect(choice).to_have_text(re.compile(method))
    choice.click()
    dialog = row.page.locator("[data-focus-order]")
    expect(dialog).to_be_visible()
    return dialog


def run(playwright, width):
    doc = doc_c()
    for book in doc["books"].values():
        book["trades"] = []
        book["settings"].setdefault("psRisk", {})["minStop"] = {"XAUUSD": 0.3, "BTCUSD": 0.5}
    # A working order from earlier in the week is due for a broker check on startup.
    overdue = plan_card(
        "KO", 60, 55, px=61, ready=True, created_at="2026-09-28T01:00:00Z",
        ln4={"placedLv": {"0": "2026-09-29T01:00:00Z"}},
    )
    browser, _, page, console, errors, _ = fixture.launch(
        playwright, width, 844 if width == 390 else 900,
        doc=doc, cards={"overdue": overdue, "ready": plan_card("ABC", 70, 64, px=70.5, ready=True, track="ladder")}, clean=True, extra=observe_startup,
    )
    try:
        page.set_default_timeout(5000)
        page.evaluate("()=>{v491Parking.set('plan.fullPicker');v491Parking.set('nav.planTab')}")
        expect(page.locator("#tabToday")).to_be_visible()
        assert page.evaluate("() => ng1Items().some(row => row.sym === 'KO')"), "fixture must be due"
        assert page.evaluate("() => localStorage.getItem('dash.nudgeTest') === '1'")
        assert page.evaluate("() => window.focusTestNudges") == 0
        expect(page.locator("[data-ng1]")).to_have_count(0)

        # A keyboard dismissal must never mark a planned order as placed.
        ready = page.locator('[data-focus-do] [data-td6b-di="b:ready"] [data-td6c-doact]')
        for action in (".uX", "[data-pb2-no]"):
            ready.click()
            place = page.locator("#bdPop")
            expect(place.locator(".uX")).to_be_focused()
            place.locator(action).focus()
            page.keyboard.press("Enter")
            expect(place).to_have_count(0)
            expect(ready).to_be_focused()
            assert page.evaluate("() => bdById('ready').status") == "plan"

        # Opening and leaving Fill / Edit must never change an existing order.
        row = page.locator('[data-focus-do] [data-td6b-di="b:overdue"]')
        expect(row.locator(".taskSymbol .today-account")).to_have_text("Main")
        expect(row).to_have_class(re.compile(r"\bmom\b"))
        before = page.evaluate("() => bdById('overdue').ref.plan")
        row.locator("[data-td6c-doact]").click()
        expect(page.locator(".core-sheet .uTitle")).to_have_text("บันทึก Fill")
        page.locator("#cbPx").fill("61.25")
        page.locator(".core-sheet .rEdit").click()
        expect(page.locator("[data-fill-keep]")).to_be_focused()
        page.keyboard.press("Escape")
        expect(page.locator("#cbPx")).to_have_value("61.25")
        page.locator(".core-sheet .rEdit").click()
        page.locator("[data-fill-drop]").click()
        drawer = page.locator("#bdDr .review")
        expect(drawer.locator(".uTitle")).to_have_text("จัดการคำสั่ง")
        expect(drawer.locator("[data-bd-cancel]")).to_be_visible()
        close = drawer.locator("[data-bd-x]")
        expect(close).to_be_focused()
        page.keyboard.press("Shift+Tab")
        expect(drawer.locator(".rActions button:visible").last).to_be_focused()
        page.keyboard.press("Tab")
        expect(close).to_be_focused()
        page.keyboard.press("2")
        expect(page.locator("#tabToday")).to_be_visible()
        page.keyboard.press("Escape")
        expect(drawer).to_have_count(0)
        expect(row.locator("[data-td6c-doact]")).to_be_focused()
        page.keyboard.press("Enter")
        page.locator(".core-sheet .rEdit").click()
        drawer.locator("[data-bd-update]").click()
        expect(page.locator(".core-sheet .uTitle")).to_have_text("แก้ไขคำสั่ง")
        expect(page.locator("#cnEntry")).to_have_value("60")
        expect(page.locator("#cnStop")).to_have_value("55")
        page.locator("[data-lf-x]").click()
        if drawer.is_visible():
            drawer.locator("[data-bd-x]").click()
        assert page.evaluate("() => bdById('overdue').status") == "ord"
        assert page.evaluate("() => bdById('overdue').ref.plan") == before
        assert trades_for(page, "KO") == {"main": [], "fam": []}

        main_id = open_plan(page, "XAUUSD", "2330–2350")
        go(page, "Today")
        fold = page.locator('#tabToday .portblock.sat .fold[aria-expanded="false"]')
        if fold.is_visible():
            fold.click()
        main = setup(page, main_id)
        expect(main).to_contain_text(re.compile(r"XAU", re.I))
        expect(main).to_contain_text(re.compile(r"2,?330\s*[–-]\s*2,?350"))
        expect(main.locator("[data-focus-method]")).to_have_count(0)
        assert not idea(page, main_id).get("entry")
        page.evaluate("""() => firebase.__mockDb.collection('users').doc('testuid')
            .collection('tvAlerts').doc('focus-v2-quote').set({
                sym: 'OANDA:XAUUSD', side: 'long', price: 2342, tf: '1H',
                raw: '{}', at: new Date(Date.now() + 5000).toISOString(),
            })""")
        page.wait_for_function(
            """id => sat7dIdea(id)?.alertLog?.some(row => row.alertId === 'focus-v2-quote')""",
            arg=main_id,
        )
        expect(main.locator("[data-focus-method]")).to_have_count(0)
        assert not idea(page, main_id).get("sx1_in_zone")

        # Pin and zone controls are in Manage Plans, behind the default Matrix.
        page.locator("#tabToday .ftManage").click()
        main.locator("[data-focus-pin]").click()
        focus = setup(page, main_id, top=True)
        expect(focus).to_be_visible()
        expect(focus).to_contain_text(re.compile(r"XAU", re.I))
        expect(focus.locator(".today-account")).to_have_text("Main")
        expect(focus).to_have_class(re.compile(r"\bsat\b"))
        expect(focus.locator(".event")).to_have_text("Waiting zone")
        if width == 1440:
            heights = page.locator("#tabToday .matrix .portblock").evaluate_all(
                "nodes => nodes.map(n => [...n.querySelectorAll('.day-stage')].map(c => c.offsetHeight))"
            )
            assert len(heights) == 3 and all(len(row) == 3 and min(row) > 0 and len(set(row)) == 1 for row in heights), heights
        assert no_overflow(page), "Today Focus overflows horizontally"
        account(page, "fam")
        expect(focus).to_be_visible()
        expect(focus).to_have_attribute("data-today-owner", "main")
        account(page, "main")
        expect(focus).to_be_visible()

        focus.locator("[data-focus-zone]").click()
        expect(focus.locator('[data-focus-method="Signal"]')).to_be_visible()
        expect(focus.locator('[data-focus-method="Pivot"]')).to_be_visible()
        assert idea(page, main_id)["sx1_in_zone"] is True
        assert trades_for(page, "XAUUSD") == {"main": [], "fam": []}

        ticket = order_dialog(focus, "Signal")
        expect(ticket.locator(".uTitle")).to_have_text("เตรียมคำสั่ง")
        mark = ticket.locator("[data-sx1-mark]")
        ready = ticket.locator("[data-sx1-ready]")
        expect(mark).to_have_text(re.compile(r"place", re.I))
        expect(ready).to_have_text(re.compile(r"ready", re.I))
        expect(mark).to_be_disabled()
        ticket.locator('[data-sx1-in="entry"]').fill("2342")
        ticket.locator('[data-sx1-in="sl"]').fill("2350")
        expect(mark).to_be_disabled()
        expect(ticket.locator("[data-sx1-msg]")).to_contain_text(re.compile(r"below", re.I))
        ticket.locator('[data-sx1-in="sl"]').fill("2334")
        expect(mark).to_be_disabled()
        for name in ("0", "1"):
            ticket.locator(f'[data-sx1-ck="{name}"]').click()
        expect(mark).to_be_enabled()
        expect(ready).to_be_enabled()
        assert no_overflow(page), "Signal order dialog overflows horizontally"
        ready.click()
        expect(ticket).to_be_hidden()
        state = idea(page, main_id)
        assert (state.get("entry"), state.get("sl")) == (2342, 2334), state
        assert state.get("sx1_method") == "Signal", state
        assert state.get("sx1_order_type") == "Limit", state
        assert not (state.get("ln4") or {}).get("placedAt"), state

        go(page, "Mix")
        expect(holdings(page, "XAUUSD")).to_have_count(0)
        go(page, "Plan")
        stage(page, "plan")
        card = page.locator(f'#bdBoard [data-bd-card="{main_id}"]')
        expect(card).to_be_visible()
        card.locator('[data-bd-pill="place"]').click()
        expect(ticket).to_be_visible()
        expect(ticket.locator('[data-sx1-in="entry"]')).to_have_value("2342")
        expect(ticket.locator('[data-sx1-method="Signal"]')).to_have_attribute("aria-pressed", "true")
        confirmation = ticket.locator("[data-sx1-mark]")
        expect(confirmation).to_be_enabled()
        confirmation.click()
        expect(confirmation).to_be_hidden()
        page.wait_for_function("id => !!sat7dIdea(id).ln4?.placedAt", arg=main_id)

        go(page, "Mix")
        expect(holdings(page, "XAUUSD")).to_have_count(0)
        assert all(trade["status"] != "open" for trade in trades_for(page, "XAUUSD")["main"])
        go(page, "Plan")
        stage(page, "ord")
        expect(card).to_be_visible()
        fill = card.locator('[data-bd-pill="fill"]')
        expect(fill).to_contain_text(re.compile(r"Fill", re.I))
        fill.click()
        price = page.locator("[data-cl2-fillpx]")
        expect(price).to_be_visible()
        price.fill("2343")
        page.locator("[data-cl2-fillsave]").click()
        expect(price).to_be_hidden()

        go(page, "Mix")
        expect(holdings(page, "XAUUSD")).to_be_visible()
        filled = trades_for(page, "XAUUSD")
        assert [(t["entry"], t["status"]) for t in filled["main"]] == [(2343, "open")], filled
        assert filled["fam"] == [], filled

        go(page, "Today")
        account(page, "fam")
        expect(focus).to_have_count(0)
        family_id = open_plan(page, "BTCUSD", "89500–90500", target="fam")
        go(page, "Plan")
        stage(page, "setup")
        family = page.locator(f'#bdBoard [data-sx2-row="{family_id}"]')
        expect(family).to_be_visible()
        expect(family.locator('[data-sx2-method="Pivot"]')).to_have_count(0)
        family.locator("[data-sx2-hit]").click()
        pivot = family.locator('[data-sx2-method="Pivot"]')
        expect(pivot).to_be_visible()
        pivot.click()
        ticket = page.locator("[data-focus-order]")
        expect(ticket).to_be_visible()
        expect(ticket).to_contain_text(re.compile(r"BTC"))
        expect(ticket).to_contain_text(re.compile(r"Pivot"))
        expect(ticket).to_contain_text(re.compile(r"Buy Stop", re.I))
        expect(ticket.locator("[data-sx1-mark]")).to_be_disabled()
        assert no_overflow(page), "Pivot order dialog overflows horizontally"
        ticket.locator("[data-ex2-close]").click()
        go(page, "Mix")
        expect(holdings(page, "XAUUSD")).to_have_count(0)
        expect(holdings(page, "BTCUSD")).to_have_count(0)
        account(page, "main")
        expect(holdings(page, "XAUUSD")).to_be_visible()
        assert trades_for(page, "BTCUSD") == {"main": [], "fam": []}
        assert page.evaluate("() => window.focusTestNudges") == 0
        assert not errors, errors
        print(f"PASS - Focus V2 journey at {width}px")
    except Exception:
        status = page.locator("[data-sx1-status]")
        if status.count():
            print(f"Order status at {width}px", status.inner_text())
        if errors or console:
            print(f"Browser errors at {width}px", (errors + console)[-5:])
        raise
    finally:
        browser.close()


def main():
    failures = 0
    with sync_playwright() as playwright:
        for width in (390, 1440):
            try:
                run(playwright, width)
            except Exception:
                print(f"FAIL - Focus V2 journey at {width}px")
                traceback.print_exc()
                failures += 1
    print(f"SUMMARY Focus V2: {2 - failures}/2 browser journeys passed")
    return int(bool(failures))


if __name__ == "__main__":
    raise SystemExit(main())
