#!/usr/bin/env python3
"""LR1 — top bar (tabs · ⋯ menu) · New plan actions · Main/Family pills · confirm-sheet account band · per-account defaults · no overflow 1440 / 1280 / 390.
Screenshots (tests/screenshots, git add -f): lr1-top-1440 · lr1-top-390 · lr1-menu-1440 · lr1-sheet-account-390 · lr1-family-form-390
Run: python3 tests/run_tests_lr1.py"""
import os, sys, re
from playwright.sync_api import sync_playwright
import net_stub  # no real network in tests
import re1d_common as K
from re1d_common import js, launch, check, results, plan_card

SHOTS = K.SHOTS
TABS = ["Today", "Plan", "Flow", "Watch", "Journal", "Port"]
TAB_IDS = [("tabBtnToday", "today"), ("tabBtnPlan", "plan"), ("tabBtnFlow", "flow"), ("tabBtnWatch", "watch"), ("tabBtnJournal", "journal"), ("tabBtnMix", "mix")]


def cards():
    cs = {"pA": plan_card("NVDA", 100, 92, px=99, ready=True), "pF": plan_card("BBB.BK", 100, 92, px=99, ready=True)}
    cs["pF"]["acct"] = "fam"; cs["pF"]["market"] = "TH"
    cs["mF"] = plan_card("MMF", 50, 45, px=49, ready=True); cs["mF"]["acct"] = "fam"   # a Momentum plan that already lives in Family
    return cs


def ovf(page): return js(page, "()=>document.documentElement.scrollWidth - innerWidth")
def sp(t): return re.sub(r"\s+", " ", t or "").strip()


def run(pw, w, h):
    tag = "[%s]" % w
    b, page, ce, pe = launch(pw, w, h, c=cards())
    page.evaluate("flags=>{flags.forEach(k=>v491Parking.set(k));todayRefresh(true)}", ['nav.planTab', 'orders.legacy'])
    try:
        page.wait_for_timeout(300)
        # ── B · tabs
        labels = js(page, "()=>[...document.querySelectorAll('#tabsMain .tabbtn')].map(b=>b.childNodes[0].textContent.trim())")
        check(f"{tag} B: six English tabs in order Today · Plan · Flow · Watch · Journal · Port", labels == TABS, labels)
        ok = True; bad = []
        for bid, tab in TAB_IDS:
            page.locator("#" + bid).click(); page.wait_for_timeout(120)
            at = js(page, "()=>activeTab")
            if at != tab: ok = False; bad.append((bid, at))
        check(f"{tag} B: every tab button reaches its handler (switchTab)", ok, bad)
        js(page, "()=>switchTab('today')"); page.wait_for_timeout(200)
        on = js(page, "()=>[...document.querySelectorAll('#tabsMain .tabbtn.on')].length")
        check(f"{tag} B: exactly one active tab marked", on == 1, on)
        if w == 390:
            pos = js(page, "()=>getComputedStyle(document.getElementById('tabsMain')).position")
            check(f"{tag} B: phone — the same six labels sit in the bottom bar", pos == "fixed", pos)
            hb = [page.locator(selector).is_visible() for selector in
                  (".topbar .brandMark", ".topbar .brandName", ".topbar #acSw", "#hdrMoreBtn")]
            check(f"{tag} B: phone header shows Trading, the account switch and More", all(hb), hb)
        page.locator("#hdrMoreBtn").click()
        menu_plan = page.locator("#moreMenu .v491-new-plan")
        menu_label = sp(menu_plan.inner_text())
        check(f"{tag} B: More offers ＋ New plan", menu_plan.is_visible() and menu_label == "＋ New plan", menu_label)
        menu_plan.click()
        check(f"{tag} B: New plan from More opens the chooser",
              page.locator("#bdPop [data-pb2-step=type]").is_visible())
        js(page, "()=>bdPopClose()")
        page.locator("#tabBtnPlan").click()
        new_plan = page.locator("#bdBoard .bd-head .v491-page-pill")
        label = sp(new_plan.inner_text())
        check(f"{tag} B: Plan primary button reads ＋ Plan", new_plan.is_visible() and label == "＋ Plan", label)
        bg = new_plan.evaluate("(button)=>getComputedStyle(button).backgroundColor")
        check(f"{tag} B: Plan primary button uses the approved blue", bg == "rgb(9, 105, 213)", bg)
        new_plan.click()
        check(f"{tag} B: ＋ Plan opens the same new-plan chooser",
              page.locator("#bdPop [data-pb2-step=type]").is_visible())
        js(page, "()=>bdPopClose()")
        page.locator("#tabBtnToday").click()
        # ── B · ⋯ menu: moved buttons reach the same handlers
        js(page, "()=>{ window.__h = []; ['openSettings','openIndustryManager','openSystemSettings'].forEach(n=>{ window[n] = ()=>window.__h.push(n); }); }")
        if w == 1440: page.screenshot(path=os.path.join(SHOTS, "lr1-top-1440.png"))
        if w == 390: page.screenshot(path=os.path.join(SHOTS, "lr1-top-390.png"))
        js(page, "()=>document.getElementById('hdrMoreBtn').click()"); page.wait_for_timeout(200)
        items = js(page, "()=>[...document.querySelectorAll('#moreMenu .lrMiLbl')].filter(b=>b.offsetParent!==null).map(b=>b.textContent.trim())")
        check(f"{tag} B: ⋯ menu lists Portfolio settings · Industries · System settings with text labels", all(x in items for x in ("Portfolio settings", "Industries", "System settings")), items)
        if w == 1440: page.screenshot(path=os.path.join(SHOTS, "lr1-menu-1440.png"))
        called = []
        for lab, fn in (("Portfolio settings", "openSettings"), ("Industries", "openIndustryManager"), ("System settings", "openSystemSettings")):
            js(page, "()=>document.getElementById('hdrMoreBtn').getAttribute('aria-expanded')!=='true' && document.getElementById('hdrMoreBtn').click()"); page.wait_for_timeout(120)
            js(page, "(l)=>[...document.querySelectorAll('#moreMenu .lrMiLbl')].find(b=>b.innerText.trim()===l).closest('button').click()", lab); page.wait_for_timeout(120)
        called = js(page, "()=>window.__h")
        check(f"{tag} B: menu items call openSettings / openIndustryManager / openSystemSettings", called == ["openSettings", "openIndustryManager", "openSystemSettings"], called)
        actions = js(page, "()=>[...document.querySelectorAll('.hbtns > button')].filter(b=>b.getClientRects().length).map(b=>b.id)")
        check(f"{tag} B: the header shows More", actions == ["hdrMoreBtn"], actions)
        # ── B · ⋯ menu closes: after a choice · outside click · Esc · when a sheet opens
        shown = "()=>document.getElementById('moreMenu').classList.contains('show')"
        opn = "()=>{ if(!document.getElementById('moreMenu').classList.contains('show')) document.getElementById('hdrMoreBtn').click(); }"
        js(page, opn); page.wait_for_timeout(100)
        page.get_by_role("menuitem", name="Portfolio settings", exact=True).click(); page.wait_for_timeout(200)
        check(f"{tag} B: ⋯ menu closes after an item is chosen", not js(page, shown))
        js(page, opn); page.wait_for_timeout(100)
        page.mouse.click(w // 2, h - 150); page.wait_for_timeout(200)
        check(f"{tag} B: ⋯ menu closes on outside click", not js(page, shown))
        js(page, opn); page.wait_for_timeout(100)
        page.keyboard.press("Escape"); page.wait_for_timeout(150)
        check(f"{tag} B: ⋯ menu closes on Esc", not js(page, shown))
        js(page, opn); page.wait_for_timeout(100)
        js(page, "()=>coreNewOpen()"); page.wait_for_timeout(300)
        check(f"{tag} B: ⋯ menu closes when a sheet opens", not js(page, shown))
        js(page, "()=>coreSheetClose()")
        js(page, opn); page.wait_for_timeout(100)
        js(page, "()=>pb2OpenType()"); page.wait_for_timeout(300)
        check(f"{tag} B: ⋯ menu closes when the New-plan chooser opens", not js(page, shown))
        js(page, "()=>bdPopClose()")
        # ── C · pills
        pills = js(page, """()=>[...document.querySelectorAll('#acSw .acSwB')].map(b=>{
          const label = b.querySelector('.acSwL.m');
          return {id:b.dataset.acsw, name:b.getAttribute('aria-label'), text:label.innerText.trim(),
                  visible:label.getClientRects().length > 0, selected:b.getAttribute('aria-pressed'),
                  width:b.getBoundingClientRect().width};
        })""")
        check(f"{tag} C: account pills show full names and expose full accessible names",
              [p["id"] for p in pills] == ["main", "fam"] and sum(p["selected"] == "true" for p in pills) == 1
              and all(p["visible"] and p["width"] >= 44 and p["name"].startswith(name)
                      and p["text"] == name
                      for p, name in zip(pills, ("Main", "Family"))), pills)
        # ── C · confirm sheet account band (Main, then Family)
        js(page, "()=>{ switchTab('today'); todayRefresh(true); efCorePlaceOpen('pA'); }"); page.wait_for_timeout(500)
        bd = js(page, "()=>{const b=document.querySelector('[data-lr-band]');if(!b)return null;const n=b.querySelector('[data-lr-band-name]'),d=b.querySelector('[data-lr-band-detail]'),p=b.querySelector('.lr-acc'),r=e=>e.getBoundingClientRect();return {pill:p.innerText.trim(),name:n.innerText.trim(),bold:+getComputedStyle(n).fontWeight>=600,det:d.innerText.trim(),sameRow:Math.abs(r(p).top-r(n).top)<12,below:r(d).top>=r(n).bottom-1,fits:r(b).right<=innerWidth+1&&r(d).right<=r(b).right+1,text:b.innerText}}")
        check(f"{tag} C: Main band — row 1 = M pill + bold 'Main account'; row 2 = 'IBKR · US · USD · records to Main only'; no leading ·", bd and bd["pill"] == "M" and bd["name"] == "Main account" and bd["bold"] and bd["det"] == "IBKR · US · USD · records to Main only" and bd["sameRow"] and bd["below"] and bd["fits"] and "·" != sp(bd["text"])[1:2] and not sp(bd["text"]).startswith("·") and not bd["det"].startswith("·"), bd)
        if w == 390: page.screenshot(path=os.path.join(SHOTS, "lr1-sheet-account-390.png"))
        check(f"{tag} C: sheet band is above the order summary", js(page, "()=>{const b=document.querySelector('[data-lr-band]'),s=document.querySelector('[data-pb2-summary]');return !!b&&!!s&&(b.compareDocumentPosition(s)&4)!==0}"))
        js(page, "()=>bdPopClose()")
        js(page, "()=>efCorePlaceOpen('pF')"); page.wait_for_timeout(400)
        bd = js(page, "()=>{const b=document.querySelector('[data-lr-band]');return b?{pill:b.querySelector('.lr-acc').innerText.trim(),name:b.querySelector('[data-lr-band-name]').innerText.trim(),det:b.querySelector('[data-lr-band-detail]').innerText.trim(),fits:b.getBoundingClientRect().right<=innerWidth+1}:null}")
        check(f"{tag} C: Family band — F pill + 'Family account' / 'TH · THB · records to Family only'", bd and bd["pill"] == "F" and bd["name"] == "Family account" and bd["det"] == "TH · THB · records to Family only" and bd["fits"], bd)
        fc = js(page, "()=>getComputedStyle(document.querySelector('[data-lr-band] .lr-acc')).backgroundColor")
        check(f"{tag} C: Family band pill is magenta", fc == "rgb(180, 56, 122)", fc)
        js(page, "()=>bdPopClose()")
        # ── C · Main new-plan form: defaults US/USD, MMT present
        js(page, "()=>{ acctSwitch('main'); }"); page.wait_for_timeout(500)
        js(page, "()=>coreNewOpen()"); page.wait_for_timeout(400)
        st = js(page, "()=>({w:!!document.querySelector('[data-ps1-port=winner]'), l:!!document.querySelector('[data-ps1-port=ladder]'), mk:[...document.querySelectorAll('[data-lr-mkt].on')].map(b=>b.textContent.trim())})")
        check(f"{tag} C: Main form — Momentum + Compounder, market defaults to US · USD", st["w"] and st["l"] and st["mk"] == ["US · USD"], st)
        # switching market in the form works (a Thai Compounder in Main)
        js(page, "()=>{ const t=document.getElementById('cnTicker'); t.value='PTT'; t.dispatchEvent(new Event('input')); }")
        js(page, "()=>document.querySelector('[data-lr-mkt=TH]').click()"); page.wait_for_timeout(200)
        st = js(page, "()=>({t:document.getElementById('cnTicker').value, mk:[...document.querySelectorAll('[data-lr-mkt].on')].map(b=>b.textContent.trim()), acct:coreNew.acct})")
        check(f"{tag} C: Main can switch to TH in the form → ticker PTT.BK, THB, still Main", st["t"] == "PTT.BK" and st["mk"] == ["TH · THB"] and st["acct"] == "main", st)
        js(page, "()=>document.querySelector('[data-lr-mkt=US]').click()"); page.wait_for_timeout(150)
        check(f"{tag} C: switching back to US removes .BK", js(page, "()=>document.getElementById('cnTicker').value") == "PTT")
        js(page, "()=>coreSheetClose()")
        # ── C · Family form
        js(page, "()=>{ acctSwitch('fam'); }"); page.wait_for_timeout(500)
        js(page, "()=>coreNewOpen()"); page.wait_for_timeout(400)
        st = js(page, "()=>({w:!!document.querySelector('[data-ps1-port=winner]'), l:!!document.querySelector('[data-ps1-port=ladder]'), mk:[...document.querySelectorAll('[data-lr-mkt].on')].map(b=>b.textContent.trim()), track:coreNew.track, txt:document.querySelector('.ps1Frm').innerText})")
        check(f"{tag} C: Family form — no Momentum/MMT, Compounder only, defaults to TH · THB", (not st["w"]) and st["l"] and st["mk"] == ["TH · THB"] and st["track"] == "ladder" and "Momentum" not in st["txt"], st)
        if w == 390: page.screenshot(path=os.path.join(SHOTS, "lr1-family-form-390.png"))
        check(f"{tag} C: Family form fits the width", ovf(page) <= 0, ovf(page))
        js(page, "()=>document.querySelector('[data-lr-mkt=US]').click()"); page.wait_for_timeout(150)
        check(f"{tag} C: Family can still pick US (default, not a lock)", js(page, "()=>[...document.querySelectorAll('[data-lr-mkt].on')].map(b=>b.dataset.lrMkt)") == ["US"])
        js(page, "()=>coreSheetClose()")
        # A new plan starts on Main even when the dashboard is on Family.
        js(page, "()=>pb2OpenType()"); page.wait_for_timeout(250)
        check(f"{tag} C: Main selected without changing active Family", js(page, "()=>acctActive==='fam' && lrNewAcct0()==='main' && !!document.querySelector('[data-lr-nacct=main].on')"))
        page.locator('[data-lr-nacct=fam]').click()
        check(f"{tag} C: choosing Family leaves dashboard on Family", js(page, "()=>acctActive==='fam' && lrNewAcct0()==='fam'"))
        opts = js(page, "()=>[...document.querySelectorAll('[data-pb2-step=type] [data-bd-opt]')].map(b=>b.dataset.bdOpt)")
        check(f"{tag} C: Family new-plan chooser hides Momentum (S), keeps Compounder + Satellite", opts == ["D", "F"], opts)
        js(page, "()=>bdNewPick('S')"); page.wait_for_timeout(350)
        check(f"{tag} C: shortcut S in Family falls through to Compounder", js(page, "()=>!!coreNew && coreNew.track==='ladder'"))
        js(page, "()=>coreSheetClose()")
        # ── 3 · New-plan chooser: account row · ports follow acctDefaults · account passed into the form
        js(page, "()=>{ acctSwitch('main'); }"); page.wait_for_timeout(450)
        js(page, "()=>pb2OpenType()"); page.wait_for_timeout(250)
        st = js(page, "()=>({row:[...document.querySelectorAll('[data-lr-nacct]')].map(b=>b.dataset.lrNacct+':'+b.classList.contains('on')+':'+b.innerText.replace(/\\s+/g,' ').trim()), opts:[...document.querySelectorAll('[data-pb2-step=type] [data-bd-opt]')].map(b=>b.dataset.bdOpt), sat:(document.querySelector('[data-pb2-step=type] [data-bd-opt=F] .bd-m')||{}).innerText})")
        expected = ["main:true:Main", "fam:false:Family"] if w == 390 else ["main:true:M Main 1", "fam:false:F Family 2"]
        check(f"{tag} 3: New plan shows Main selected and Family, shortcut hints on desktop", st["row"] == expected, st)
        hints = js(page, "()=>[...document.querySelectorAll('[data-lr-nacct]')].map(b=>[b.querySelector('[data-lr-acc]').textContent.trim(),b.querySelector('kbd').textContent.trim()])")
        check(f"{tag} 3: account initials and shortcut mapping", hints == [["M","1"],["F","2"]], hints)
        check(f"{tag} 3: Main → 3 ports (Momentum · Compounder · Satellite) with Main's SAT products", st["opts"] == ["S", "D", "F"] and st["sat"].startswith("XAU · BTC · S50 · Brent"), st)
        first = js(page, "()=>{ const r=document.querySelector('[data-lr-nacct-row]').getBoundingClientRect(), o=document.querySelector('[data-pb2-step=type] [data-bd-opt]').getBoundingClientRect(); return r.bottom<=o.top+1 && r.width>0; }")
        check(f"{tag} 3: account row sits at the top, above the port list", first)
        page.keyboard.press("2"); page.wait_for_timeout(250)
        st = js(page, "()=>({on:[...document.querySelectorAll('[data-lr-nacct].on')].map(b=>b.dataset.lrNacct), opts:[...document.querySelectorAll('[data-pb2-step=type] [data-bd-opt]')].map(b=>b.dataset.bdOpt), sat:(document.querySelector('[data-pb2-step=type] [data-bd-opt=F] .bd-m')||{}).innerText, act:acctActive})")
        check(f"{tag} 3: key 2 → Family; port list = Compounder + Satellite only (Family's S50 · GO); active account unchanged", st["on"] == ["fam"] and st["opts"] == ["D", "F"] and st["sat"].startswith("S50 · GO") and st["act"] == "main", st)
        if w == 390: page.screenshot(path=os.path.join(SHOTS, "lr1-chooser-390.png"))
        page.keyboard.press("1"); page.wait_for_timeout(200)
        check(f"{tag} 3: key 1 → back to Main (3 ports)", js(page, "()=>[...document.querySelectorAll('[data-pb2-step=type] [data-bd-opt]')].length") == 3)
        # pick F + Compounder from the Main view → form opens with Family / TH / THB
        js(page, "()=>document.querySelector('[data-lr-nacct=fam]').click()"); page.wait_for_timeout(200)
        js(page, "()=>document.querySelector('[data-bd-opt=D]').click()"); page.wait_for_timeout(500)
        st = js(page, "()=>({acct:coreNew.acct, active:acctActive, track:coreNew.track, mk:[...document.querySelectorAll('[data-lr-mkt].on')].map(b=>b.dataset.lrMkt), ccy:[...document.querySelectorAll('[data-lr-mkt].on')].map(b=>b.textContent.trim()), pill:(document.querySelector('[data-lr-acct-pill]')||{innerText:''}).innerText.replace(/\\s+/g,' ').trim(), sel:(document.getElementById('cnAcct')||{}).value, w:!!document.querySelector('[data-ps1-port=winner]')})")
        check(f"{tag} 3: F + Compounder picked in the Main view → form opens with Family / TH / THB (Compounder, no Momentum)", st["acct"] == "fam" and st["active"] == "main" and st["track"] == "ladder" and st["mk"] == ["TH"] and "THB" in st["ccy"][0] and not st["w"], st)
        check(f"{tag} 3: form account = pill 'F Family' with the #cnAcct select behind it (hook kept)", st["pill"].startswith("F Family") and st["sel"] == "fam" and js(page, "()=>{const s=document.getElementById('cnAcct'),p=document.querySelector('[data-lr-acct-pick]');return !!s&&!!p&&p.contains(s)&&!document.querySelector('#cnAcctBox').innerText.includes('บัญชี')}"), st)
        if w == 390: page.screenshot(path=os.path.join(SHOTS, "lr1-form-account-390.png"))
        check(f"{tag} 3: form fits the width", ovf(page) <= 0, ovf(page))
        js(page, "()=>coreSheetClose()")
        # Main + Momentum → Main / US / USD
        js(page, "()=>pb2OpenType()"); page.wait_for_timeout(200)
        js(page, "()=>document.querySelector('[data-bd-opt=S]').click()"); page.wait_for_timeout(450)
        st = js(page, "()=>({acct:pb2.acct, stock:!!pb2.stock, on:[...document.querySelectorAll('[data-pb2-acct].on')].map(b=>b.dataset.pb2Acct)})")
        check(f"{tag} 3: Main + Momentum → the Stage 1 stock sheet opens with Main selected (MP3)", st["acct"] == "main" and st["stock"] and st["on"] == ["main"], st)
        js(page, "()=>{ bdPopClose(); coreSheetClose(); }")
        # Satellite opens with the chosen account's slot
        js(page, "()=>pb2OpenType()"); page.wait_for_timeout(200)
        js(page, "()=>document.querySelector('[data-lr-nacct=fam]').click()"); page.wait_for_timeout(150)
        js(page, "()=>document.querySelector('[data-bd-opt=F]').click()"); page.wait_for_timeout(300)
        js(page, "()=>{ const b=document.querySelector('[data-pb2-asset]'); if(b) b.click(); }"); page.wait_for_timeout(350)
        sa = js(page, "()=>pb2 ? [pb2.step, pb2.acct, pb2.nacct||null] : null")
        check(f"{tag} 3: Satellite from the chooser opens its form with Family's slot", sa and sa[0] == 2 and sa[1] == "fam", sa)
        js(page, "()=>bdPopClose()")
        js(page, "()=>{ acctSwitch('fam'); }"); page.wait_for_timeout(450)
        # Sat product order
        js(page, "()=>{ pb2OpenType(); lrNewAcct('fam'); bdNewPick('F'); }"); page.wait_for_timeout(250)
        # hidden port line
        hp = sp(js(page, "()=>{const e=document.querySelector('[data-lr-hidden-port]');return e&&e.style.display!=='none'?e.innerText:''}"))
        js(page, "()=>bdPopClose()")
        check(f"{tag} C: Family shows 'Hidden port: MMT (2)' for its two existing Momentum plans (data not lost)", hp.startswith("Hidden port: MMT (2)"), hp)
        js(page, "()=>{ acctSwitch('main'); }"); page.wait_for_timeout(400)
        check(f"{tag} C: Main shows no hidden-port line", js(page, "()=>document.querySelector('[data-lr-hidden-port]').style.display==='none'"))
        # defaults editor (Settings › Accounts) writes settings.acctDefaults on that account only
        js(page, "()=>{ renderAcctMgr(); }")
        n = js(page, "()=>document.querySelectorAll('[data-lr-defaults]').length")
        check(f"{tag} C: Settings › Accounts has a defaults editor per account", n == 2, n)
        defaults = js(page, """()=>{
          const stored = firebase.__mockDb.__getDoc(['users','testuid']);
          return ['main','fam'].map(id=>[
            getBook(id).settings.acctDefaults ?? null,
            stored.books[id].settings.acctDefaults ?? null
          ]);
        }""")
        check(f"{tag} C: nothing is written until the user edits (migrate nothing)",
              defaults == [[None, None], [None, None]], defaults)
        js(page, "()=>{ const d=document.querySelector('[data-lr-defaults=fam]'); d.open=true; const m=d.querySelector('[data-lr-def-mkt][value=US]'); m.checked=true; m.dispatchEvent(new Event('change')); }"); page.wait_for_timeout(300)
        st = js(page, "()=>({fam:getBook('fam').settings.acctDefaults, main:getBook('main').settings.acctDefaults||null})")
        check(f"{tag} C: editing Family defaults writes book.settings.acctDefaults (Family only; Main untouched)", st["fam"] and st["fam"]["markets"] == ["US", "TH"] and st["fam"]["ports"] == ["COMP", "SAT"] and st["main"] is None, st)
        # overflow
        for tab in ("today", "plan", "flow", "watch", "journal", "mix"):
            js(page, "(t)=>switchTab(t)", tab); page.wait_for_timeout(250)
            o = ovf(page)
            check(f"{tag} no horizontal overflow on {tab}", o <= 0, o)
        check(f"{tag} no console / page errors", not ce and not pe, [ce[:2], pe[:2]])
    finally:
        b.close()


def main():
    with sync_playwright() as pw:
        for w, h in ((1440, 900), (1280, 800), (390, 844)): run(pw, w, h)
    bad = [r for r in results if not r[1]]
    print("SUMMARY: %d pass / %d fail" % (len(results) - len(bad), len(bad)))
    sys.exit(1 if bad else 0)


if __name__ == "__main__": main()
