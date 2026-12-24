#!/usr/bin/env python3
"""HW2 — A: one way into Homework (hwGo) · B: your thesis fitted to holding time (Momentum / Compounder, chips) · C: Edit chips.
Run: python3 tests/run_tests_hw2.py   (HW2_SHOTS=1 writes docs/screenshots/hw2-*.png)"""
from watch_restore import restore_watch
import sys, os, re, json
from playwright.sync_api import sync_playwright
import net_stub
from re1d_common import js, check, results, launch
import hw1_common as H
import run_tests_pc2 as P

HERE = os.path.dirname(os.path.abspath(__file__))
SHOTS = os.path.join(HERE, "..", "docs", "screenshots")
SHOTS_ON = bool(os.environ.get("HW2_SHOTS"))
ON_PAGE = "()=>{ const p = document.querySelector('[data-hw1-page]'); return p ? p.dataset.hw1Page : null; }"
FOCUS = "()=>{ const a = document.activeElement; const f = a && a.closest ? a.closest('[data-hw1-f]') : null; return f ? f.dataset.hw1F : null; }"
HL = "()=>{ const f = document.querySelector('[data-hw1-page] .hw2-hl'); return f ? f.dataset.hw1F : null; }"


def shot(page, name):
    if not SHOTS_ON: return
    os.makedirs(SHOTS, exist_ok=True)
    vp = page.viewport_size
    if vp["width"] >= 1024: page.set_viewport_size({"width": vp["width"], "height": 1150}); page.wait_for_timeout(250)
    page.screenshot(path=os.path.join(SHOTS, name + ".png"))
    if vp["width"] >= 1024: page.set_viewport_size(vp)


def click_and_check_landing(page, button, sym, first, narrow):
    """Sample all landing checks together 500 ms after the real click.

    The phone outline lasts 2.2 s. Waiting for the click to return and making
    several browser round trips can miss it under parallel regression load.
    """
    button.evaluate("""button => {
        window.__hw2Landing = null;
        button.addEventListener('click', () => setTimeout(() => {
            const pg = document.querySelector('[data-hw1-page]');
            const focused = document.activeElement?.closest('[data-hw1-f]');
            const outline = pg?.querySelector('.hw2-hl');
            window.__hw2Landing = {
                page: pg?.dataset.hw1Page, show: pg?.dataset.hw1Show,
                focus: focused?.dataset.hw1F, outline: outline?.dataset.hw1F,
                full: !!(wl5FullSym && !hwSym)
            };
        }, 500), {once: true, capture: true});
    }""")
    button.click()
    snapshot = page.wait_for_function("() => window.__hw2Landing", timeout=5000).json_value()
    on = snapshot.get("page") == sym
    f = snapshot.get("outline") if narrow else (snapshot.get("focus") or snapshot.get("outline"))
    mine = not narrow or snapshot.get("show") == "mine"
    return on and f == first and mine and not snapshot["full"], snapshot


def part_a(pw, w, h):
    tag = "[%s]" % w; narrow = w < 1024
    # ---- Watch row + Watch detail (Momentum AAPL, Compounder COST)
    b, page, pe = H.open_hw(pw, w, h)
    restore_watch(page, 'stockTable')
    try:
        for sym in ("AAPL", "COST"):
            first = js(page, "(s)=>{ const it = wlItemOf(s); return hw1Prog(it, hw1Vals(it)).miss[0]; }", sym)
            js(page, "()=>{ wlSetView('wl'); wlBack && wlBack(); }"); page.wait_for_timeout(200)
            js(page, "(s)=>{ wl1SegGo(wl1TrkOf(wlItemOf(s))); wlOpen(s); }", sym); page.wait_for_timeout(300)
            # detail button (Do homework ›)
            btn = page.locator('[data-lr5-main]').first
            check(f"{tag} A {sym} detail main button is the homework entry", btn.count() == 1 and "omework" in btn.inner_text(), btn.inner_text() if btn.count() else None)
            ok, d = click_and_check_landing(page, btn, sym, first, narrow); check(f"{tag} A {sym} Watch detail › Homework page, first missing field ({first})", ok, d)
            js(page, "()=>hwBack()"); page.wait_for_timeout(300)
            # list row Homework › (desktop table only has it as a cell button)
            row = page.locator(f'[data-lr5-row][data-sym="{sym}"] [onclick*="wl5Hw"], [data-sym="{sym}"] [data-lr5-hw]').first
            if row.count() and row.is_visible():
                ok, d = click_and_check_landing(page, row, sym, first, narrow); check(f"{tag} A {sym} Watch row Homework › lands on {first}", ok, d)
                js(page, "()=>hwBack()"); page.wait_for_timeout(300)
        # no entry reaches wlOpen(sym, sub) / wl5Full: instrument and press the remaining entry functions
        js(page, "()=>{ window.__wo = []; const o = window.wlOpen; window.wlOpen = function(s, sub){ window.__wo.push([s, sub || '']); return o.apply(this, arguments); }; const f = window.wl5Full; window.wl5Full = function(){ window.__wo.push(['FULL']); return f.apply(this, arguments); }; }")
        for sym in ("AAPL", "COST"):
            for fn in ("hwGo('%s')", "wl5Hw('%s')", "wl1Fill('%s')", "td3HwGo('%s','W','why')", "td3HwGo('%s','C','')", "bdAddThesis('%s')", "ftGo('%s')"):
                js(page, "()=>{ window.__wo = []; }"); js(page, "(c)=>{ switchTab('today'); }", None); page.wait_for_timeout(100)
                js(page, "(c)=>eval(c)", fn % sym); page.wait_for_timeout(350)
                wo = js(page, "()=>window.__wo")
                check(f"{tag} A {fn % sym} → Homework page, no wlOpen(sym, sub) / wl5Full", js(page, ON_PAGE) == sym and all(x[0] != 'FULL' and not x[1] for x in wo), [js(page, ON_PAGE), wo])
        if SHOTS_ON and narrow:   # hw2-from-today (390): landed on the first missing field of My thesis
            js(page, "()=>{ switchTab('today'); hwGo('COST'); }"); page.wait_for_timeout(700); shot(page, "hw2-from-today-390")
            js(page, "()=>hwBack()"); page.wait_for_timeout(300)
        # old full-thesis view only from ⋯
        js(page, "()=>{ hwGo('COST'); hwBack(); wlOpen('COST'); wlMenu = 'COST'; renderWatchlist(); }"); page.wait_for_timeout(300)
        mi = js(page, "()=>[...document.querySelectorAll('[role=menuitem]')].map(x=>x.innerText.trim())") or []
        check(f"{tag} A ⋯ keeps Full thesis + News & catalysts", "Full thesis" in mi and "News & catalysts" in mi, mi)
        # Back from Today → Today, same scroll
        js(page, "()=>{ wlMenu=''; hwBack(); switchTab('today'); }"); page.wait_for_timeout(300)
        js(page, "()=>{ document.body.style.minHeight='3000px'; window.scrollTo(0, 400); }"); page.wait_for_timeout(150)
        y0 = js(page, "()=>Math.round(window.scrollY)")
        js(page, "()=>hwGo('COST')"); page.wait_for_timeout(500)
        check(f"{tag} A hwGo from Today opens the Homework page on the Watch tab", js(page, ON_PAGE) == "COST" and js(page, "()=>activeTab") == "watch")
        js(page, "()=>hwBack()"); page.wait_for_timeout(700)
        y1 = js(page, "()=>Math.round(window.scrollY)")
        check(f"{tag} A Back → Today tab, same scroll ({y0})", js(page, "()=>activeTab") == "today" and abs(y1 - y0) <= 2, [js(page, "()=>activeTab"), y0, y1])
        js(page, "()=>{ switchTab('watch'); hwGo('COST'); }"); page.wait_for_timeout(400); js(page, "()=>hwBack()"); page.wait_for_timeout(300)
        check(f"{tag} A Back from Watch → Watch list", js(page, "()=>activeTab") == "watch" and js(page, ON_PAGE) is None)
    finally:
        b.close()
    # ---- Today Manage row · Plan card fix · Place-order ADDON_THESIS fix · drawer Open ›
    trades = [P.tr_held("MOMH", 40, 100, 90, "hm1"), P.tr_held("CMPH", 10, 100, 90, "hc1")]
    def cards(cs):
        cs["hMOMH"] = P.held_card("MOMH", 40, 100, 90, "hm1", [{"px": 100, "qty": 40}, {"px": 110, "qty": 12, "createdAt": "2026-11-18T00:00:00.000Z"}], price=102, lots_date="2026-09-01")
        cs["cmh"] = P.held_card("CMPH", 10, 100, 90, "hc1", [{"px": 100, "qty": 10}], track="ladder", price=101)
    b, page, ce, pe = P.run_with(pw, w, h, cards, trades, tab="today")
    page.evaluate("flags=>{flags.forEach(k=>v491Parking.set(k));todayRefresh(true)}", ['orders.legacy'])
    restore_watch(page, 'stockTable')
    try:
        for t in ("CMPH", "MOMH"): P.hw(page, t, False)
        js(page, "()=>{ switchTab('today'); re1Cache = {}; td6bOpen = {comp:true, mom:true, sat:true}; todayRefresh(true); }"); page.wait_for_timeout(500)   # TD6: phone Today cards fold their sections — open them
        btn = page.locator('[data-re2-btn=hw]').first
        if btn.count():
            rs = js(page, "()=>document.querySelector('[data-re2-btn=hw]').closest('[data-re2-row]').dataset.re2Row")
            btn.click(); page.wait_for_timeout(500)
            check(f"{tag} A Today Manage row `Homework → unlocks adds ›` → Homework page ({rs})", js(page, ON_PAGE) and js(page, ON_PAGE) in str(rs), [rs, js(page, ON_PAGE)])
        else: check(f"{tag} A Today Manage row button exists", False, "no [data-re2-btn=hw]")
        js(page, "()=>{ if(hwSym) hwBack(); switchTab('plan'); bdRender(); }"); page.wait_for_timeout(400)
        g = js(page, "()=>{ const x = pc2Gate(bdById('hMOMH')); return x && x.fix ? x.fix.fn : null; }")
        check(f"{tag} A Place order ADDON_THESIS fix is hwGo", bool(g) and g.startswith("hwGo("), g)
        if g:
            js(page, "(c)=>eval(c)", g); page.wait_for_timeout(500)
            check(f"{tag} A ADDON_THESIS fix → Homework page", js(page, ON_PAGE) == "MOMH", js(page, ON_PAGE))
        js(page, "()=>{ if(hwSym) hwBack(); switchTab('plan'); bdRender(); }"); page.wait_for_timeout(300)
        src = js(page, "()=>[pc2Hw.toString(), (typeof bdCardHtml!=='undefined'?bdCardHtml.toString():'')].join('\\n')") or ""
        check(f"{tag} A no td3HwGo left in the Plan board / drawer markup", "td3HwGo" not in src)
        js(page, "(k)=>bdOpen(k)", "hMOMH"); page.wait_for_timeout(400)
        ob = page.locator("[data-pc2-hwopen]").first
        if ob.count():
            ob.click(); page.wait_for_timeout(500)
            check(f"{tag} A Plan drawer HOMEWORK Open › → Homework page", js(page, ON_PAGE) == "MOMH", js(page, ON_PAGE))
        js(page, "()=>{ try{ bdClose(); }catch(e){} }")
    finally:
        b.close()


TXT = "(s)=>{ const e = document.querySelector(s); return e ? e.innerText.replace(/\\s+/g,' ').trim() : null; }"
PILLS = "()=>[...document.querySelectorAll('[data-hw2-pill]')].map(p=>({k:p.dataset.hw2Pill, t:p.innerText.replace(/\\s+/g,' ').trim(), cls:p.className}))"
SCR = """([rows])=>{ rs2.rows = rows; rs2.state = 'ok'; rs2.at = Date.now(); }"""


def plus_days(page, n):
    return js(page, "(n)=>{ const d = new Date(thaiToday() + 'T00:00:00Z'); d.setUTCDate(d.getUTCDate() + n); return d.toISOString().slice(0, 10); }", n)


def box(page, k): return js(page, "(k)=>document.querySelector('[data-hw1-ta=\"'+k+'\"]').value", k)
def chip(page, k, txt):
    return page.locator('[data-hw2-chip="%s"][data-txt="%s"]' % (k, txt)).first
def chip_on(page, k, txt):
    return js(page, "([k,t])=>{ const c = [...document.querySelectorAll('[data-hw2-chip=\"'+k+'\"]')].find(x=>x.dataset.txt===t); return c ? c.classList.contains('on') : null; }", [k, txt])


def part_b(pw, w, h):
    tag = "[%s]" % w; narrow = w < 1024
    b, page, pe = H.open_hw(pw, w, h)
    restore_watch(page, 'stockTable')
    try:
        # ---- header + hold text + size cap per type
        H.go(page, "AAPL", "winner")
        top = js(page, TXT, ".hw1-top") or ""
        check(f"{tag} B Momentum header: ‹ · AAPL · MMT · 0 of 3", top.startswith("‹") and "AAPL" in top and "MMT" in top and "0 of 3" in top, top)
        line = js(page, TXT, "[data-hw2-line]") if narrow else top
        check(f"{tag} B Momentum: Hold 2 wk – 3 m · size 70% until done (engine hwFactor.mom)", "Hold 2 wk – 3 m" in line and "size 70% until done" in line and js(page, "()=>RiskEngine.POLICY.hwFactor.mom") == 0.7, line)
        check(f"{tag} B size text is amber", js(page, "()=>{ const e = [...document.querySelectorAll('[data-hw2-size]')].find(x=>x.offsetParent); return e ? getComputedStyle(e).color : null; }") not in (None, "rgb(95, 102, 114)"))
        H.go(page, "COST", "ladder")
        top = js(page, TXT, ".hw1-top") or ""
        line = js(page, TXT, "[data-hw2-line]") if narrow else top
        check(f"{tag} B Compounder: COMP · Hold 6 m – 3 y · size 50% until done", "COMP" in top and "Hold 6 m – 3 y" in line and "size 50% until done" in line, [top, line])
        # ---- Momentum: pills from a mocked Screen row
        d8, d40 = plus_days(page, 8), plus_days(page, 40)
        js(page, SCR, [[{"t": "AAPL", "r": 94, "s": "SMH", "o": -0.06, "nx": d8, "i": "Semis"}, {"t": "PLTR", "r": 70, "s": "IGV", "o": -0.2, "nx": d40}]])
        H.go(page, "AAPL", "winner")
        pl = js(page, PILLS)
        ks = [x["k"] for x in pl]
        check(f"{tag} B Momentum: 4 pills RS · sector · earnings · from high (Screen row)", ks == ["rs", "sector", "earn", "high"], pl)
        txt = {x["k"]: x["t"] for x in pl}
        check(f"{tag} B pill texts: `RS 94` · `… vs SPY` · `−6% from high`", txt.get("rs", "").startswith("RS 94") and txt.get("sector", "").endswith("vs SPY") and txt.get("high") == "−6% from high", txt)
        ea = [x for x in pl if x["k"] == "earn"]
        check(f"{tag} B earnings in 8 d (≤ 30): amber + `inside your hold`", ea and "in 8d" in ea[0]["t"] and ea[0]["t"].endswith("· inside your hold") and " pa" in " " + ea[0]["cls"], ea)
        check(f"{tag} B pills sit above the Fact Sheet tabs (left column)", js(page, "()=>{ const p = document.querySelector('[data-hw2-ctx]'), s = document.querySelector('.hw2-seg'); return !!p && !!s && !!p.closest('.hw1-facts') && p.compareDocumentPosition(s) & Node.DOCUMENT_POSITION_FOLLOWING; }"))
        check(f"{tag} B Fact Sheet opens on Results (Momentum)", js(page, "()=>document.querySelector('[data-hw1-page]').dataset.hw2Tab") == "results")
        H.go(page, "PLTR", "winner")
        ea = [x for x in js(page, PILLS) if x["k"] == "earn"]
        check(f"{tag} B earnings in 40 d: grey, no `inside your hold`", ea and "in 40d" in ea[0]["t"] and "inside" not in ea[0]["t"] and " pa" not in " " + ea[0]["cls"], ea)
        H.go(page, "SRC1", "winner")
        check(f"{tag} B stock not in Screen → no pills, no placeholder row", js(page, "()=>!document.querySelector('[data-hw2-ctx]') && !document.querySelector('[data-hw2-pill]')"))
        H.go(page, "COST", "ladder")
        check(f"{tag} B Compounder has no context pills", js(page, "()=>!document.querySelector('[data-hw2-ctx]')"))
        check(f"{tag} B Compounder Fact Sheet opens on Business", js(page, "()=>document.querySelector('[data-hw1-page]').dataset.hw2Tab") == "business")
        # ---- Momentum: fields + chips
        H.go(page, "AAPL", "winner")
        if narrow: js(page, "()=>hw1SegSet('AAPL','mine')")
        f = js(page, "()=>[...document.querySelectorAll('[data-hw1-mine] .hw2-f')].map(x=>[x.dataset.hw1F, x.querySelector('.hw1-fl').innerText.replace(/\\s+/g,' ').trim(), (x.querySelector('.hw1-hint')||{}).innerText])")
        check(f"{tag} B Momentum: 1 Catalyst & setup · 2 Trigger · 3 What would change my thesis?", [x[0] for x in f] == ["catalyst", "trigger", "exit"] and f[0][1].startswith("1 · Catalyst & setup") and f[1][1].startswith("2 · Trigger") and f[2][1].startswith("3 · What would change my thesis?"), f)
        check(f"{tag} B Momentum hints (incl. the corrected 'Not the stop' hint)", f[0][2] == "Why should it move in the next few weeks? Chart and/or news" and f[1][2] == "When do you buy? One line" and f[2][2] == "Not the stop (that's in the plan) — what makes the idea wrong", [x[2] for x in f])
        rows = js(page, "()=>[...document.querySelectorAll('[data-hw1-f=catalyst] .hw2-grp')].map(g=>[g.querySelector('.gl').innerText, [...g.querySelectorAll('.hw2-chip')].map(c=>c.dataset.txt)])")
        check(f"{tag} B Catalyst chip rows: CHART (4) · NEWS · BUSINESS (4)", rows == [["CHART", ["Base breakout", "Pullback to EMA50", "New high", "Sector leading"]], ["NEWS · BUSINESS", ["Earnings beat", "Guide raised", "New product / deal", "Analyst upgrade"]]], rows)
        check(f"{tag} B Trigger chips + Exit chips (defaults)", js(page, "()=>[...document.querySelectorAll('[data-hw1-f=trigger] .hw2-chip')].map(c=>c.dataset.txt)") == ["Close above base high", "+ volume ≥ 1.5×", "Bounce off EMA50"] and js(page, "()=>[...document.querySelectorAll('[data-hw1-f=exit] .hw2-chip')].map(c=>c.dataset.txt)") == ["RS below 70", "Close below EMA50", "Sector turns lagging", "Earnings miss", "No progress in 3 weeks"])
        if narrow:
            vis = js(page, "()=>[...document.querySelectorAll('[data-hw1-f=exit] .hw2-chip')].filter(c=>c.offsetParent).length")
            more = js(page, "()=>{ const m = document.querySelector('[data-hw1-f=exit] [data-hw2-more]'); return m && m.offsetParent ? m.innerText : null; }")
            check(f"{tag} B phone: first 2 chips + `+3`, wraps (no ellipsis)", vis == 2 and more == "+3", [vis, more])
            page.locator('[data-hw1-f=exit] [data-hw2-more]').first.click(); page.wait_for_timeout(120)
            check(f"{tag} B phone: `+3` opens the rest in place", js(page, "()=>[...document.querySelectorAll('[data-hw1-f=exit] .hw2-chip')].filter(c=>c.offsetParent).length") == 5)
        chip(page, "catalyst", "Base breakout").click(); page.wait_for_timeout(100)
        chip(page, "catalyst", "Earnings beat").click(); page.wait_for_timeout(100)
        check(f"{tag} B chip tap adds text joined with ' · ' and turns blue", box(page, "catalyst") == "Base breakout · Earnings beat" and chip_on(page, "catalyst", "Base breakout") and chip_on(page, "catalyst", "Earnings beat") and js(page, "()=>getComputedStyle(document.querySelector('[data-hw2-chip=catalyst].on')).color") == "rgb(59, 79, 196)", box(page, "catalyst"))
        page.fill('[data-hw1-ta="catalyst"]', box(page, "catalyst") + " · my own words"); page.wait_for_timeout(100)
        chip(page, "catalyst", "Base breakout").click(); page.wait_for_timeout(100)
        check(f"{tag} B tap again removes only that text · box stays free text", box(page, "catalyst") == "Earnings beat · my own words" and not chip_on(page, "catalyst", "Base breakout") and chip_on(page, "catalyst", "Earnings beat"), box(page, "catalyst"))
        page.fill('[data-hw1-ta="catalyst"]', ""); page.wait_for_timeout(100)
        check(f"{tag} B clearing the box un-selects the chips · field back to required", not chip_on(page, "catalyst", "Earnings beat") and js(page, TXT, '[data-hw1-chip="catalyst"]') == "required")
        # ---- done needs all 3 · Mark done grey until then
        dn = lambda: js(page, "()=>document.querySelector('[data-hw1-done]').disabled")
        grey = lambda: js(page, "()=>{ const b = document.querySelector('[data-hw1-done]'); return [getComputedStyle(b).backgroundColor, getComputedStyle(b).opacity]; }")
        chip(page, "catalyst", "Pullback to EMA50").click(); chip(page, "trigger", "Close above base high").click(); page.wait_for_timeout(100)
        check(f"{tag} B 2 of 3 → `Save · mark done` still disabled · header `2 of 3`", dn() is True and "2 of 3" in js(page, TXT, "[data-hw1-prog]"), [dn(), js(page, TXT, "[data-hw1-prog]")])
        check(f"{tag} B filled fields show green `done` · the empty one amber `required`", js(page, TXT, '[data-hw1-chip="catalyst"]') == "done" and js(page, TXT, '[data-hw1-chip="exit"]') == "required")
        chip(page, "exit", "RS below 70").click(); page.wait_for_timeout(100)
        check(f"{tag} B 3 of 3 → enabled", dn() is False)
        js(page, "()=>{ window.__t = null; }")
        page.click("[data-hw1-done]"); page.wait_for_timeout(600)
        st = js(page, "()=>{ const it = wlItemOf('AAPL'); return {done:wl1HwDone(it), cat:it.hw.catalyst, trig:it.hw.trigger, exit:it.my_thesis.exit, req:it.hw.catReq, cap:wl1CapPct(it)}; }")
        check(f"{tag} B Save · mark done → done, catalyst stored in the existing `hw.catalyst`, cap 100%", st["done"] and st["cat"] == "Pullback to EMA50" and st["trig"] == "Close above base high" and st["exit"] == "RS below 70" and st["cap"] == 100, st)
        check(f"{tag} B after done: header `✓ Done` · `full size`, no `until done`", js(page, TXT, "[data-hw1-prog]") == "✓ Done" and "until done" not in js(page, "()=>[...document.querySelectorAll('[data-hw2-size]')].filter(x=>x.offsetParent).map(x=>x.innerText).join(' ')") and "full size" in js(page, "()=>[...document.querySelectorAll('[data-hw2-size]')].filter(x=>x.offsetParent).map(x=>x.innerText).join(' ')"))
        # ---- a Momentum stock marked done before HW2 stays done
        js(page, "()=>{ const it = wlItemOf('AVGO'); it.hw = {trigger:'Break of the 4-week base', confirmedAt:'2026-11-12T03:00:00Z', doneAt:'2026-11-12T03:00:00Z'}; it.my_thesis = {why:'x', exit:'Hyperscaler capex cut'}; }")
        st = js(page, "()=>{ const it = wlItemOf('AVGO'); return {done:wl1HwDone(it), cap:wl1CapPct(it), req:wl1HwReq(it).map(x=>x.k), pc:pc2Hw({ticker:'AVGO', track:'winner'})}; }")
        check(f"{tag} B old done Momentum without catalyst stays done · cap 100% · catalyst not asked", st["done"] and st["cap"] == 100 and "catalyst" not in st["req"], st)
        H.go(page, "AVGO", "winner")
        if narrow: js(page, "()=>hw1SegSet('AVGO','mine')")
        add = js(page, "()=>{ const c = document.querySelector('[data-hw1-chip=\"catalyst\"]'); return c ? [c.innerText, c.className, getComputedStyle(c).color] : null; }")
        check(f"{tag} B revisit: empty Catalyst shows a small amber `add` label only · header ✓ Done", add and add[0] == "add" and js(page, TXT, "[data-hw1-prog]") == "✓ Done" and add[2] != "rgb(14, 107, 76)", add)
        check(f"{tag} B legacy stock: Save · mark done enabled without catalyst", js(page, "()=>document.querySelector('[data-hw1-done]').disabled") is False)
        # ---- Compounder
        H.go(page, "COST", "ladder")
        if narrow: js(page, "()=>hw1SegSet('COST','mine')")
        f = js(page, "()=>[...document.querySelectorAll('[data-hw1-mine] .hw2-f')].map(x=>[x.dataset.hw1F, x.querySelector('.hw1-fl').innerText.replace(/\\s+/g,' ').trim(), (x.querySelector('.hw1-hint')||{}).innerText])")
        check(f"{tag} B Compounder: 1 I believe… · 2 My evidence is… · 3 What would change my thesis?", [x[0] for x in f] == ["why", "evidence", "exit"] and f[0][1].startswith("1 · I believe…") and f[1][1].startswith("2 · My evidence is…") and f[2][1].startswith("3 · What would change my thesis?"), f)
        check(f"{tag} B Compounder hints", f[0][2] == "What will happen in the business over the next 1–3 years?" and f[1][2] == "Facts from the left that support it — tap to add" and f[2][2] == "A business result, not a price · number + within how many quarters (checked each earnings)", [x[2] for x in f])
        check(f"{tag} B I believe… / change-my-thesis chips (defaults)", js(page, "()=>[...document.querySelectorAll('[data-hw1-f=why] .hw2-chip')].map(c=>c.dataset.txt)") == ["Pricing power", "Earnings growth speeding up", "New product / segment ramp", "Margin expansion", "Market share gains", "Recurring revenue"] and js(page, "()=>[...document.querySelectorAll('[data-hw1-f=exit] .hw2-chip')].map(c=>c.dataset.txt)") == ["Growth below X% for 2 qtrs", "Key milestone missed", "Margin falls 2 qtrs", "Lose key customer / renewal drops", "Management changes course", "Share count rises"])
        ev = js(page, "()=>[...document.querySelectorAll('[data-hw1-f=evidence] .hw2-chip')].map(c=>[c.dataset.txt, c.classList.contains('fact'), getComputedStyle(c).borderStyle])")
        want = ["Revenue +8% YoY", "EPS +14% vs revenue +8%", "Op margin 3.8%", "Shares −0.2% YoY"]
        check(f"{tag} B evidence chips = this Fact Sheet's numbers (max 4, dashed, FROM FACT SHEET)", [x[0] for x in ev] == want and all(x[1] and x[2] == "dashed" for x in ev) and js(page, TXT, "[data-hw1-f=evidence] .gl") == "FROM FACT SHEET", ev)
        fs = js(page, "()=>{ const f = ltFacts(wlItemOf('COST')); return f.q.rows.filter(r=>['rev_yoy','eps_yoy','op_margin','shares_yoy'].includes(r.k)).map(r=>[r.k, r.v[3]]); }")
        check(f"{tag} B …same values as the Fact Sheet rows (rev 8 · eps 14 · margin 3.8 · shares −0.2)", fs == [["rev_yoy", 8], ["eps_yoy", 14], ["op_margin", 3.8], ["shares_yoy", -0.2]], fs)
        chip(page, "evidence", "Revenue +8% YoY").click(); chip(page, "evidence", "EPS +14% vs revenue +8%").click(); page.wait_for_timeout(100)
        check(f"{tag} B evidence chip tap adds to the box (dashed chip turns blue)", box(page, "evidence") == "Revenue +8% YoY · EPS +14% vs revenue +8%" and chip_on(page, "evidence", "EPS +14% vs revenue +8%"), box(page, "evidence"))
        check(f"{tag} B Not proven yet stays, folded", js(page, "()=>{ const d = document.querySelector('[data-hw1-opt]'); return !d.open && d.innerText.includes('+ Not proven yet (optional)') && !!d.querySelector('[data-hw1-ta=unproven]'); }"))
        # no Fact Sheet
        H.go(page, "WHSE", "ladder")
        if narrow: js(page, "()=>hw1SegSet('WHSE','mine')")
        nf = js(page, "()=>{ const n = document.querySelector('[data-hw2-nofacts]'); return n ? [n.innerText.replace(/\\s+/g,' ').trim(), !!n.querySelector('button'), document.querySelectorAll('[data-hw1-f=evidence] .hw2-chip').length] : null; }")
        check(f"{tag} B no Fact Sheet → `No Fact Sheet yet · Import ›`, no evidence chips", nf and nf[0] == "No Fact Sheet yet · Import ›" and nf[1] and nf[2] == 0, nf)
        # ---- next check auto-filled from the earnings date
        nx = plus_days(page, 25)
        js(page, SCR, [[{"t": "ZZ", "r": 60, "s": "XLK", "o": -0.1, "nx": nx}]])
        js(page, "()=>{ const it = wlItemOf('ZZ'); it.next_check_date = ''; it.next_check_note = ''; }")
        H.go(page, "ZZ", "ladder"); page.wait_for_timeout(500)
        st = js(page, "()=>{ const it = wlItemOf('ZZ'); return [it.next_check_date, it.next_check_note]; }")
        fb = js(page, "()=>{ const d = wlCol().doc('ZZ'); return null; }")
        check(f"{tag} B Compounder: next check = next earnings date, filled automatically into the existing field", st[0] == nx and st[1] == "Q results", st)
        hd = js(page, TXT, "[data-hw2-next]") if not narrow else js(page, TXT, "[data-hw2-line]")
        check(f"{tag} B header shows `next check <date> (Q results)`", "next check" in (hd or "") and "(Q results)" in (hd or ""), hd)
        H.go(page, "WHSE", "ladder")
        check(f"{tag} B no earnings date known → no next-check text", js(page, "()=>{ const it = wlItemOf('WHSE'); return !it.next_check_date; }") and "next check" not in (js(page, TXT, ".hw1-top") or "") and "next check" not in (js(page, TXT, "[data-hw2-line]") or ""))
        # ---- review fixes: ONE source of truth for done · landing on the FIRST MISSING field · Edit chips on every page
        VIEW = "(sel)=>{ const f = document.querySelector(sel); if(!f) return null; const r = f.getBoundingClientRect(), ft = document.querySelector('.hw1-btns'), fr = ft ? ft.getBoundingClientRect() : null; return {top:Math.round(r.top), bottom:Math.round(r.bottom), vh:innerHeight, footTop:fr ? Math.round(fr.top) : null}; }"
        HEAD = "()=>{ const t = document.querySelector('.hw1-top'), l = document.querySelector('[data-hw2-line]'); const vis = e=>e && e.offsetParent ? e.innerText.replace(/\\s+/g,' ').trim() : ''; return vis(t) + ' | ' + vis(l); }"
        js(page, "()=>{ const it = wlItemOf('AVGO'); it.hw = {trigger:'Break of the 4-week base', confirmedAt:'2026-11-12T03:00:00Z', doneAt:'2026-11-12T03:00:00Z'}; it.my_thesis = {why:'x', exit:'Hyperscaler capex cut'}; wlMtMsg['AVGO'] = ''; }")
        H.go(page, "AVGO", "winner")
        if narrow: js(page, "()=>hw1SegSet('AVGO','mine')")
        hd = js(page, HEAD); mine = js(page, "()=>document.querySelector('[data-hw1-mine]').innerText.replace(/\\s+/g,' ')")
        check(f"{tag} R1 grandfathered done Momentum: header `✓ Done` + `full size`, never `size 70% until done`", "✓ Done" in hd and "full size" in hd and "until done" not in hd, hd)
        check(f"{tag} R1 …size line says Done · size cap 100% · Mark done enabled · amber `add` only on the empty Catalyst", "Done · size cap 100%" in mine and js(page, "()=>document.querySelector('[data-hw1-done]').disabled") is False and js(page, TXT, '[data-hw1-chip="catalyst"]') == "add", mine[-200:])
        js(page, "()=>{ wlMtMsg['AAPL'] = 'Homework done'; const it = wlItemOf('AAPL'); it.hw = {}; it.my_thesis = {}; delete wlMtDraft['AAPL']; }")
        H.go(page, "AAPL", "winner")
        if narrow: js(page, "()=>hw1SegSet('AAPL','mine')")
        hd = js(page, HEAD); msg = js(page, TXT, "[data-wl-mt-msg]") or ""
        check(f"{tag} R1 not-done stock: header `size 70% until done` and the page never says `Homework done` (stale message dropped)", "size 70% until done" in hd and "Homework done" not in msg and "✓ Done" not in hd, [hd, msg])
        # live flip: a done stock whose required field is emptied is not done on the page (header · size line · Mark done agree)
        js(page, "()=>{ wlMtMsg['AVGO'] = 'Homework done'; }")
        H.go(page, "AVGO", "winner")
        if narrow: js(page, "()=>hw1SegSet('AVGO','mine')")
        page.fill('[data-hw1-ta="exit"]', ""); page.wait_for_timeout(150)
        hd = js(page, HEAD); mine = js(page, "()=>document.querySelector('[data-hw1-mine]').innerText.replace(/\\s+/g,' ')")
        check(f"{tag} R1 emptying a required field of a done stock flips header + size line + Mark done + message together", "size 70% until done" in hd and "✓ Done" not in hd and "After done" in mine and "Homework done" not in mine and js(page, "()=>document.querySelector('[data-hw1-done]').disabled") is True, [hd, mine[-160:]])
        page.fill('[data-hw1-ta="exit"]', "Hyperscaler capex cut"); page.wait_for_timeout(150)
        check(f"{tag} R1 …and back to done when refilled", "✓ Done" in js(page, HEAD) and "full size" in js(page, HEAD))
        js(page, "()=>{ delete wlMtDraft['AVGO']; wlMtClearLs('AVGO'); }")
        # landing on the FIRST MISSING field (catalyst filled → Trigger), from Today and from Watch, and the page scrolls to it
        js(page, "()=>{ const it = wlItemOf('AAPL'); it.hw = {catalyst:'Beat and raise'}; it.my_thesis = {}; wlMtMsg['AAPL'] = ''; delete wlMtDraft['AAPL']; wlMtClearLs('AAPL'); }")
        for how in ("today", "watch"):
            js(page, "(h)=>{ switchTab(h === 'today' ? 'today' : 'watch'); hwGo('AAPL'); }", how); page.wait_for_timeout(700)
            hl = js(page, HL); fo = js(page, FOCUS); vw = js(page, VIEW, '[data-hw1-page] [data-hw1-f="trigger"]')
            show = js(page, "()=>document.querySelector('[data-hw1-page]').dataset.hw1Show")
            inview = vw and vw["top"] >= 0 and vw["bottom"] <= vw["vh"] and (vw["footTop"] is None or vw["bottom"] <= vw["footTop"] + 1)
            check(f"{tag} R2 from {how}: amber outline on Trigger (first MISSING), not on the done Catalyst", hl == "trigger" and js(page, "()=>!document.querySelector('[data-hw1-f=catalyst]').classList.contains('hw2-hl')") and (narrow or fo == "trigger"), [hl, fo])
            check(f"{tag} R2 from {how}: the page is scrolled so Trigger is in view (above the footer){' · opens on My thesis' if narrow else ''}", inview and (not narrow or show == "mine"), [vw, show])
            if how == "watch": js(page, "()=>hwBack()"); page.wait_for_timeout(200)
        js(page, "()=>hwGo('AAPL')"); page.wait_for_timeout(500)
        if narrow: js(page, "()=>hw1SegSet('AAPL','mine')")
        page.fill('[data-hw1-ta="trigger"]', "Close above 142"); page.wait_for_timeout(120)
        check(f"{tag} R2 outline leaves the field as soon as it is filled", js(page, "()=>!document.querySelector('[data-hw1-page] .hw2-hl')"))
        js(page, "()=>{ switchTab('watch'); hwGo('COST'); }"); page.wait_for_timeout(500)
        check(f"{tag} R2 Compounder: outline on its first missing field (I believe)", js(page, HL) == "why", js(page, HL))
        # Edit chips: on every Homework page, both types, fully on screen
        for sym, trk in (("AAPL", "winner"), ("COST", "ladder"), ("AVGO", "winner"), ("WHSE", "ladder")):
            H.go(page, sym, trk)
            if narrow: js(page, "()=>hw1SegSet('%s','mine')" % sym)
            page.wait_for_timeout(150)
            r = js(page, "()=>{ const b = document.querySelector('[data-hw2-editchips]'); if(!b || !b.offsetParent) return null; const x = b.getBoundingClientRect(); return {l:Math.round(x.left), r:Math.round(x.right), t:Math.round(x.top), b:Math.round(x.bottom), w:innerWidth, h:innerHeight, txt:b.innerText.trim()}; }")
            check(f"{tag} R3 `Edit chips` visible on {sym} ({'Momentum' if trk == 'winner' else 'Compounder'}), inside the viewport", r and r["txt"] == "Edit chips" and r["l"] >= 0 and r["r"] <= r["w"] and r["t"] >= 0 and r["b"] <= r["h"], r)
        check(f"{tag} B no console / page errors", not pe, pe[:2])
        if SHOTS_ON:
            js(page, "()=>{ const c = wlItemOf('COST'); c.my_thesis = {}; c.hw = {}; delete wlMtDraft['COST']; wlMtClearLs('COST'); wlMtMsg['COST'] = ''; wlMtMsg['AAPL'] = ''; }")
            js(page, "()=>{ switchTab('watch'); hwGo('COST'); }"); page.wait_for_timeout(700); shot(page, "hw2-comp-%d" % w)
            js(page, SCR, [[{"t": "AAPL", "r": 94, "s": "SMH", "o": -0.06, "nx": d8}]])
            js(page, "()=>{ const it = wlItemOf('AAPL'); it.hw = {catalyst:'Base breakout · Earnings beat'}; it.my_thesis = {}; delete wlMtDraft['AAPL']; wlMtClearLs('AAPL'); }")
            js(page, "()=>{ switchTab('watch'); hwGo('AAPL'); }"); page.wait_for_timeout(700); shot(page, "hw2-mmt-%d" % w)
            if narrow:
                H.go(page, "WHSE", "ladder"); js(page, "()=>hw1SegSet('WHSE','facts')"); page.wait_for_timeout(200); js(page, "()=>hw1SegSet('WHSE','mine')"); page.wait_for_timeout(300); shot(page, "hw2-nofacts-390")
    finally:
        b.close()


def part_c(pw, w, h):
    import lib_phase44 as P44
    tag = "[%s]" % w; narrow = w < 1024
    b, page, pe = H.open_hw(pw, w, h)
    restore_watch(page, 'stockTable')
    texts = lambda k: js(page, "(k)=>[...document.querySelectorAll('[data-hw1-page] [data-hw2-chips=\"'+k+'\"] .hw2-chip')].map(c=>c.dataset.txt)", k)
    rowsN = lambda k: js(page, "(k)=>document.querySelectorAll('[data-hw1-page] [data-hw1-f=\"'+k+'\"] .hw2-grp').length", k)
    def to_mine(sym):
        if narrow: js(page, "(s)=>hw1SegSet(s,'mine')", sym)
        page.wait_for_timeout(120)
    try:
        # ---- the sheet: Momentum = 4 lists · Compounder = 2 lists (evidence chips are not editable)
        H.go(page, "AAPL", "winner"); to_mine("AAPL")
        check(f"{tag} C `Edit chips` link in the footer (small, right)", js(page, "()=>{ const b = document.querySelector('[data-hw2-editchips]'); return !!b && b.offsetParent !== null && b.innerText.trim() === 'Edit chips'; }"))
        page.click("[data-hw2-editchips]"); page.wait_for_timeout(250)
        labs = js(page, "()=>[...document.querySelectorAll('.hw2-sheet .hw2-ek')].map(x=>x.textContent.trim())")
        check(f"{tag} C Momentum sheet: 4 lists (Catalyst · chart, Catalyst · news / business, Trigger, Change my thesis)", labs == ["Catalyst · chart", "Catalyst · news / business", "Trigger", "Change my thesis"], labs)
        shot(page, "hw2-edit-chips-%d" % w) if narrow else None
        check(f"{tag} C each list = one chip per line (defaults prefilled)", js(page, "()=>document.querySelector('[data-hw2-edit-list=trigger]').value") == "Close above base high\n+ volume ≥ 1.5×\nBounce off EMA50")
        js(page, "()=>hw2EditClose()")
        H.go(page, "COST", "ladder"); to_mine("COST")
        page.click("[data-hw2-editchips]"); page.wait_for_timeout(250)
        labs = js(page, "()=>[...document.querySelectorAll('.hw2-sheet .hw2-ek')].map(x=>x.textContent.trim())")
        check(f"{tag} C Compounder sheet: 2 lists (I believe, Change my thesis) — no evidence list", labs == ["I believe", "Change my thesis"], labs)
        page.click("[data-hw2-edit-cancel]"); page.wait_for_timeout(150)
        check(f"{tag} C Cancel closes without saving", js(page, "()=>!document.querySelector('.hw2-sheet') && !(tdSettings().hwChips)"))
        # ---- edit Momentum: trigger → 2 own chips (· split + lines), exit → empty (row hidden), chart → 1 chip
        H.go(page, "AAPL", "winner"); to_mine("AAPL")
        page.click("[data-hw2-editchips]"); page.wait_for_timeout(250)
        page.fill('[data-hw2-edit-list="trigger"]', "Alpha break\nBeta retest · Gamma gap\nalpha break")
        page.fill('[data-hw2-edit-list="exit"]', "")
        page.fill('[data-hw2-edit-list="chart"]', "Only chart chip")
        page.click("[data-hw2-edit-save]"); page.wait_for_timeout(500)
        check(f"{tag} C Save → the Momentum page shows the new chips (de-duplicated, · splits)", texts("trigger") == ["Alpha break", "Beta retest", "Gamma gap"] and texts("catalyst")[:1] == ["Only chart chip"], [texts("trigger"), texts("catalyst")])
        check(f"{tag} C empty list → that chip row is hidden · the field still works as free text", texts("exit") == [] and js(page, "()=>!!document.querySelector('[data-hw1-ta=exit]')"))
        page.fill('[data-hw1-ta="exit"]', "my own exit words"); page.wait_for_timeout(100)
        check(f"{tag} C …free text still counts as done", js(page, TXT, '[data-hw1-chip="exit"]') == "done")
        st = js(page, "()=>JSON.stringify(tdSettings().hwChips)")
        check(f"{tag} C stored once in settings.hwChips = {{mmt:{{…}}}}", json.loads(st).get("mmt", {}).get("trigger") == ["Alpha break", "Beta retest", "Gamma gap"] and json.loads(st)["mmt"]["exit"] == [] and "comp" not in json.loads(st), st)
        H.go(page, "COST", "ladder"); to_mine("COST")
        check(f"{tag} C the other type is unchanged (Compounder still has its defaults)", texts("why") == ["Pricing power", "Earnings growth speeding up", "New product / segment ramp", "Margin expansion", "Market share gains", "Recurring revenue"])
        # ---- edit Compounder
        page.click("[data-hw2-editchips]"); page.wait_for_timeout(250)
        page.fill('[data-hw2-edit-list="why"]', "Moat widens\nPricing power"); page.click("[data-hw2-edit-save]"); page.wait_for_timeout(400)
        check(f"{tag} C Compounder chips change on its page", texts("why") == ["Moat widens", "Pricing power"], texts("why"))
        # ---- reload → both types' pages show the edits (all devices = stored in settings)
        P44.reload_keep(page)
        js(page, "()=>{ switchTab('watch'); }"); page.wait_for_timeout(300)
        H.go(page, "AAPL", "winner"); to_mine("AAPL")
        check(f"{tag} C after reload: Momentum chips are the edited ones (trigger · chart) and exit row is hidden", texts("trigger") == ["Alpha break", "Beta retest", "Gamma gap"] and texts("catalyst")[:1] == ["Only chart chip"] and texts("exit") == [] and rowsN("exit") == 0, [texts("trigger"), texts("exit")])
        H.go(page, "COST", "ladder"); to_mine("COST")
        check(f"{tag} C after reload: Compounder chips are the edited ones", texts("why") == ["Moat widens", "Pricing power"], texts("why"))
        # ---- Reset to default (per type)
        H.go(page, "AAPL", "winner"); to_mine("AAPL")
        page.click("[data-hw2-editchips]"); page.wait_for_timeout(250)
        page.click("[data-hw2-edit-reset]"); page.wait_for_timeout(400)
        page.click("[data-hw2-edit-cancel]"); page.wait_for_timeout(200)
        check(f"{tag} C Reset to default restores Momentum's defaults (exit row is back)", texts("trigger") == ["Close above base high", "+ volume ≥ 1.5×", "Bounce off EMA50"] and texts("exit") == ["RS below 70", "Close below EMA50", "Sector turns lagging", "Earnings miss", "No progress in 3 weeks"] and texts("catalyst")[:1] == ["Base breakout"], [texts("trigger"), texts("exit")])
        st = js(page, "()=>tdSettings().hwChips")
        check(f"{tag} C Reset touches only that type (Compounder edit kept)", "mmt" not in (st or {}) and (st or {}).get("comp", {}).get("why") == ["Moat widens", "Pricing power"], st)
        H.go(page, "COST", "ladder"); to_mine("COST")
        page.click("[data-hw2-editchips]"); page.wait_for_timeout(250); page.click("[data-hw2-edit-reset]"); page.wait_for_timeout(300); page.click("[data-hw2-edit-save]"); page.wait_for_timeout(300)
        check(f"{tag} C Reset to default restores Compounder's defaults", texts("why")[:2] == ["Pricing power", "Earnings growth speeding up"] and len(texts("why")) == 6, texts("why"))
        js(page, "()=>{ document.activeElement && document.activeElement.blur(); }")
        check(f"{tag} C Esc closes the sheet", (page.click("[data-hw2-editchips]") or True) and (page.wait_for_timeout(200) or True) and (page.keyboard.press("Escape") or True) and (page.wait_for_timeout(200) or True) and js(page, "()=>!document.querySelector('.hw2-sheet')"))
        check(f"{tag} C no console / page errors", not pe, pe[:2])
    finally:
        b.close()


def main():
    only = os.environ.get("HW2_ONLY", "")
    with sync_playwright() as pw:
        for w, h in ((1440, 900), (390, 844)):
            if not only or "A" in only: part_a(pw, w, h)
            if not only or "B" in only: part_b(pw, w, h)
            if not only or "C" in only: part_c(pw, w, h)
    n = len(results); bad = [r for r in results if not r[1]]
    print(f"\nHW2: {n - len(bad)}/{n} passed"); sys.exit(1 if bad else 0)


if __name__ == "__main__": main()
