#!/usr/bin/env python3
"""NG1 — Nudge pop-up on open (overlay only; Today layout unchanged). phaseNG1
Run: python3 tests/run_tests_ng1.py   (NG1_SHOTS=1 writes docs/screenshots/ng1-{1440,390}.png)
Automated browsers skip the nudge unless localStorage dash.nudgeTest = '1' — every older suite therefore never sees it."""
import sys, os
from playwright.sync_api import sync_playwright
from re1d_common import js, check, results
import hf5_common as H

SHOT = os.environ.get("NG1_SHOTS"); SHOTS = H.SHOTS


def pop(page): return js(page, "()=>{ const o = document.querySelector('[data-ng1]'); if(!o) return null; const c = o.querySelector('[data-ng1-card]'); const r = c.getBoundingClientRect(); return {title:o.querySelector('[data-ng1-title]').innerText, hint:o.querySelector('.ng1-h').innerText, rows:[...o.querySelectorAll('[data-ng1-row]')].map(x=>({sym:x.dataset.ng1Row, why:x.querySelector('[data-ng1-why]').innerText, act:(x.querySelector('[data-ng1-act]')||{}).innerText || '', h:Math.round(x.getBoundingClientRect().height), ah:x.querySelector('[data-ng1-act]') ? Math.round(x.querySelector('[data-ng1-act]').getBoundingClientRect().height) : 0})), more:(o.querySelector('[data-ng1-more]')||{}).innerText || '', w:Math.round(r.width), l:Math.round(r.left), r:Math.round(r.right), role:c.getAttribute('role'), live:c.getAttribute('aria-live'), focus:document.activeElement === c, bar:!!o.querySelector('.ng1-bar i'), txt:o.innerText}; }")
def sheet(page): return js(page, "()=>{ const s = document.querySelector('[data-ex2-sheet]'); return s ? s.dataset.ex2Sheet : null; }")
def set_card(page, sym, patch):
    # A Firestore snapshot rebuilds the card lists from the stored document.
    assert js(page, "([s, p])=>coreWrite(coreCardsRaw.find(c=>c.ticker === s).id, p)", [sym, patch])
    page.wait_for_function("([s, p])=>coreCardsList.some(c=>c.ticker === s && Object.entries(p).every(([k, v])=>c[k] === v))", arg=[sym, patch])


def reset_hits(page):
    js(page, "()=>{ EX2.hitSent = {}; ln4Write(o=>{ o.ex2 = o.ex2 || {}; o.ex2.hit = {}; }); }")
    page.wait_for_timeout(500)
def fresh(page, ago_h=None, ids=None, first=True):
    """reset the nudge state: no pop-up on screen, stored lastAt = now − ago_h hours (None = never shown), session 'first' flag"""
    js(page, "([a, ids, f])=>{ ng1Close(true); document.querySelectorAll('[data-ng1]').forEach(n=>n.remove()); clearTimeout(NG1.t); NG1.t = 0; NG1.first = f; if(a == null) localStorage.removeItem('dash.nudge'); else localStorage.setItem('dash.nudge', JSON.stringify({lastAt:Date.now() - a * 3600000, ids:ids || []})); }", [ago_h, ids, first])
def run_now(page): js(page, "()=>ng1Run()"); page.wait_for_timeout(150)
def store(page): return js(page, "()=>JSON.parse(localStorage.getItem('dash.nudge') || 'null')")
def gone(page, ms=300): page.wait_for_timeout(ms); return js(page, "()=>!document.querySelector('[data-ng1]')")
def mock(page, n):
    js(page, "(n)=>{ if(!window.__ng1i) window.__ng1i = ng1Items; const ids = td6bItems().filter(x=>x.it).map(x=>x.it.id); const all = [{key:'m1', port:'comp', sym:'NVDA', reason:'near stop 110 · 0.3R', label:'Manage ›', fn:`bdOpen('${ids[0]}')`}, {key:'m2', port:'mom', sym:'TCAP.BK', reason:'not placed 2 d', label:'Decide ›', fn:''}, {key:'m3', port:'sat', sym:'BTC', reason:'order waiting 2 d', label:'Filled? ›', fn:''}, {key:'m4', port:'comp', sym:'AAPL', reason:'move stop', label:'Move stop ›', fn:''}, {key:'m5', port:'mom', sym:'MSFT', reason:'TP1 hit', label:'Exit 50% ›', fn:''}]; ng1Items = ()=>all.slice(0, n); }", n)
def unmock(page): js(page, "()=>{ if(window.__ng1i) ng1Items = window.__ng1i; }")


def run(pw, w):
    t = "[%d]" % w
    b, page, ce, pe = H.start(pw, w, 900 if w > 600 else 844)
    try:
        js(page, "()=>{ const s = document.createElement('style'); s.textContent = '#tabsMain{display:none!important}'; document.head.appendChild(s); window.prompt = (m, d)=>String(d); }")
        H.mk(page, "s1", "XAUUSD", "Short", created_at="2026-10-02T01:00:00Z"); page.wait_for_timeout(300)
        # two Planned rows that need a decision: KO (plan 4 d old) · CCC (entry hit on a past close)
        set_card(page, "CCC", {"pxDate": "2026-10-01"})
        reset_hits(page)
        set_card(page, "KO", {"created_at": "2026-09-28T01:00:00Z"})
        due = js(page, "()=>ng1Items().map(r=>[r.sym, r.reason, r.label])")
        check(f"{t} due list = the two Planned rows that need a decision (KO · CCC), nothing else", sorted(x[0] for x in due) == ["CCC", "KO"] and all(x[2] == "Decide ›" for x in due), due)
        check(f"{t} reasons read 'not placed n d'", all(x[1].startswith("not placed ") and x[1].endswith(" d") for x in due), due)
        # ---------- automated browsers: off by default
        js(page, "()=>localStorage.removeItem('dash.nudgeTest')"); fresh(page); run_now(page)
        check(f"{t} automated browser without dash.nudgeTest → never shows (older suites unaffected)", pop(page) is None)
        js(page, "()=>localStorage.setItem('dash.nudgeTest', '1')")
        # V2 leaves actionable rows in Today and never interrupts a launch or resume.
        fresh(page)
        js(page, "()=>{ todayRefresh(true); ng1Run(); NG1.hiddenAt=Date.now()-360001; ng1Resume('visible'); }")
        page.wait_for_timeout(1250)
        check(f"{t} no default nudge on load, refresh or resume with due rows",
              pop(page) is None and store(page) is None and js(page, "()=>!NG1.t && ng1Items().length===2"))
        js(page, "()=>v491Parking.set('today.nudge',true)")
        # ---------- shows through the normal path (todayRefresh → debounced check)
        before = js(page, "()=>document.getElementById('tabToday').innerHTML")
        fresh(page); js(page, "()=>todayRefresh(true)"); page.wait_for_timeout(1500)
        p = pop(page)
        check(f"{t} first open + something due → pop-up appears by itself (title, hint)", p and p["title"] == "2 things need you" and p["hint"] == "tap an item to act · tap anywhere or press any key to close", p and [p["title"], p["hint"]])
        check(f"{t} rows: ticker · short reason · amber 'Decide ›' link, ≥ 44px tall", p and len(p["rows"]) == 2 and all(r["act"] == "Decide ›" and r["why"].startswith("not placed") and r["h"] >= 44 and r["ah"] >= 44 for r in p["rows"]), p and p["rows"])
        check(f"{t} role=dialog · aria-live=polite · focus on the card · countdown bar", p and p["role"] == "dialog" and p["live"] == "polite" and p["focus"] and p["bar"], p and [p["role"], p["live"], p["focus"], p["bar"]])
        col = js(page, "()=>getComputedStyle(document.querySelector('[data-ng1-act]')).color")
        check(f"{t} action link is amber", col == "rgb(154, 91, 0)", col)
        want = 440 if w > 600 else 350
        check(f"{t} card width {want}px, inside the screen", p and p["w"] == want and p["l"] >= 0 and p["r"] <= w, p and [p["w"], p["l"], p["r"]])
        ov = js(page, "()=>{ const t = document.querySelector('.ng1-card'); return {doc:document.documentElement.scrollWidth <= innerWidth + 1, card:t.scrollWidth <= t.clientWidth + 1, ell:[...t.querySelectorAll('*')].some(e=>getComputedStyle(e).textOverflow === 'ellipsis') || /…|\\.\\.\\./.test(t.innerText), backdrop:getComputedStyle(document.querySelector('[data-ng1]')).backgroundColor}; }")
        check(f"{t} no overflow, no '…', dimmed backdrop", ov["doc"] and ov["card"] and not ov["ell"] and ov["backdrop"] != "rgba(0, 0, 0, 0)", ov)
        st = store(page)
        check(f"{t} stores nudge.lastAt + shown item ids in localStorage", st and abs(st["lastAt"] - js(page, "()=>Date.now()")) < 5000 and len(st["ids"]) == 2, st)
        if SHOT: page.screenshot(path=os.path.join(SHOTS, f"ng1-{w}.png"))
        # ---------- tap an action → closes + opens that exact sheet
        first = js(page, "()=>document.querySelector('[data-ng1-row]').dataset.ng1Row")
        js(page, "()=>document.querySelector('[data-ng1-act=\"0\"]').click()"); page.wait_for_timeout(350)
        check(f"{t} tap 'Decide ›' → pop-up closes and the Decide sheet opens", gone(page, 50) and sheet(page) == "decide" and first in js(page, "()=>document.querySelector('[data-ex2-sheet]').innerText"), [sheet(page), first])
        js(page, "()=>ex2Close()")
        # ---------- not again within 2 h · new item inside 2 h · after 2 h
        fresh(page, 1, ["b:x"], first=True); run_now(page)
        check(f"{t} a load / resume ('first') shows even inside the 2 h gap", pop(page) is not None)
        js(page, "()=>ng1Close(true)")
        fresh(page, 1, [], first=False); run_now(page)
        check(f"{t} a NEW due item inside the 2 h gap waits", pop(page) is None)
        fresh(page, 3, [], first=False); run_now(page)
        check(f"{t} after 2 h a new due item shows the pop-up", pop(page) is not None)
        keys = js(page, "()=>ng1Items().map(r=>r.key)")
        fresh(page, 3, keys, first=False); run_now(page)
        check(f"{t} after 2 h but nothing new and not the first open → stays quiet", pop(page) is None)
        fresh(page, 3, keys[:1], first=False); run_now(page)
        check(f"{t} one of two items already shown earlier → the other one counts as new", pop(page) is not None)
        fresh(page, 3, keys, first=True); run_now(page)
        check(f"{t} first app open of a session shows again after 2 h", pop(page) is not None)
        js(page, "()=>ng1Close(true)")
        # ---------- UP1b — when it opens: reload · resume after >= 5 min · never on a tab switch
        def resume(ago_min):
            js(page, "(m)=>{ NG1.hiddenAt = Date.now() - m * 60000; document.dispatchEvent(new Event('visibilitychange')); }", ago_min); page.wait_for_timeout(1700)
        fresh(page, 1, [], first=False); resume(6)
        check(f"{t} app back after 6 min hidden (inside the 2 h gap) → pop-up shows", pop(page) is not None)
        js(page, "()=>ng1Close(true)")
        fresh(page, 1, [], first=False); resume(1)
        check(f"{t} app back after 1 min hidden → no pop-up", pop(page) is None)
        fresh(page, 1, [], first=False); resume(5)
        check(f"{t} app back after exactly 5 min hidden → pop-up shows", pop(page) is not None)
        js(page, "()=>ng1Close(true)")
        fresh(page, 3, js(page, "()=>ng1Items().map(r=>r.key)"), first=False); resume(30)
        check(f"{t} resume with nothing due-new still shows the items that are due (every resume)", pop(page) is not None)
        js(page, "()=>ng1Close(true)")
        fresh(page, 1, [], first=True)
        js(page, "()=>{ switchTab('plan'); }"); page.wait_for_timeout(300); js(page, "()=>{ switchTab('today'); }"); page.wait_for_timeout(1800)
        check(f"{t} switching tabs (Plan → Today) never opens it, even right after a load", pop(page) is None and js(page, "()=>NG1.first === false"))
        # ---------- never when …
        fresh(page); js(page, "()=>ex2DecideOpen(td6bItems().find(x=>x.sym==='KO').it.id)"); page.wait_for_timeout(200); run_now(page)
        check(f"{t} never while a sheet is open", pop(page) is None and sheet(page) == "decide")
        js(page, "()=>ex2Close()")
        fresh(page); js(page, "()=>{ td3Mode = 'w'; }"); run_now(page)
        check(f"{t} never on the Weekend view", pop(page) is None)
        js(page, "()=>{ td3Mode = 'd'; }")
        set_card(page, "KO", {"created_at": "2026-10-02T01:00:00Z"}); set_card(page, "CCC", {"pxDate": "2026-10-02"})
        reset_hits(page)
        fresh(page); run_now(page)
        check(f"{t} nothing due → never shows (empty list: {js(page, '()=>ng1Items().length')})", pop(page) is None and js(page, "()=>ng1Items().length") == 0)
        # ---------- closing ways (back to two due rows)
        set_card(page, "CCC", {"pxDate": "2026-10-01"})
        reset_hits(page)
        set_card(page, "KO", {"created_at": "2026-09-28T01:00:00Z"})
        def show():
            fresh(page); run_now(page); return pop(page)
        show(); page.keyboard.press("a")
        check(f"{t} any key closes — nothing opens", gone(page, 350) and sheet(page) is None and not js(page, "()=>!!document.getElementById('bdDrawer')"))
        show(); page.keyboard.press("Escape")
        check(f"{t} Esc closes — nothing opens", gone(page, 350) and sheet(page) is None)
        show(); js(page, "()=>document.querySelector('[data-ng1]').click()")
        check(f"{t} tap the backdrop closes only", gone(page, 350) and sheet(page) is None)
        show(); js(page, "()=>document.querySelector('[data-ng1-title]').click()")
        check(f"{t} tap the card (not a link) closes only", gone(page, 350) and sheet(page) is None)
        # ---------- auto-close after 5 s + reduced motion
        show(); page.wait_for_timeout(4000)
        check(f"{t} still open at 4 s", pop(page) is not None)
        page.wait_for_timeout(1500)
        check(f"{t} closes by itself at 5 s (fade 150 ms)", js(page, "()=>!document.querySelector('[data-ng1]')"))
        if w == 1440:
            page.emulate_media(reduced_motion="reduce"); show()
            an = js(page, "()=>[getComputedStyle(document.querySelector('.ng1-bar i')).animationName, getComputedStyle(document.querySelector('[data-ng1]')).transitionDuration]")
            page.keyboard.press("a")
            check(f"{t} prefers-reduced-motion: no bar animation, no fade — closes at once", an[0] == "none" and an[1] in ("0s", "") and js(page, "()=>!document.querySelector('[data-ng1]')"), an)
            page.emulate_media(reduced_motion="no-preference")
        # ---------- more than 3 · Manage opens the position sheet
        mock(page, 5); fresh(page); run_now(page); p = pop(page)
        check(f"{t} 5 due → '5 things need you' · 3 rows · '+2 more in Do now'", p and p["title"] == "5 things need you" and len(p["rows"]) == 3 and p["more"] == "+2 more in Do now", p and [p["title"], len(p["rows"]), p["more"]])
        check(f"{t} 3 rows + '+n' row: no overflow, no '…', fits the screen", p and p["r"] <= w and js(page, "()=>document.documentElement.scrollWidth <= innerWidth + 1") and "…" not in p["txt"], p and [p["r"], p["txt"][:80]])
        check(f"{t} rows keep the Do now text: 'near stop 110 · 0.3R' · 'not placed 2 d' · 'order waiting 2 d'", p and [r["why"] for r in p["rows"]] == ["near stop 110 · 0.3R", "not placed 2 d", "order waiting 2 d"] and [r["act"] for r in p["rows"]] == ["Manage ›", "Decide ›", "Filled? ›"], p and p["rows"])
        js(page, "()=>document.querySelector('[data-ng1-more]').click()")
        check(f"{t} tap '+n more' closes only", gone(page, 350) and not js(page, "()=>!!document.getElementById('bdDrawer')"))
        mock(page, 5); fresh(page); run_now(page)
        js(page, "()=>document.querySelector('[data-ng1-act=\"0\"]').click()"); page.wait_for_timeout(500)
        check(f"{t} tap 'Manage ›' → pop-up closes and the position drawer opens", gone(page, 50) and js(page, "()=>!!document.getElementById('bdDrawer')"))
        js(page, "()=>{ try{ bdClose(); }catch(e){} }"); unmock(page)
        mock(page, 1); fresh(page); run_now(page); p = pop(page)
        check(f"{t} one item → '1 thing needs you'", p and p["title"] == "1 thing needs you" and len(p["rows"]) == 1 and not p["more"], p and p["title"])
        js(page, "()=>ng1Close(true)"); unmock(page)
        # ---------- order / ranking
        rk = js(page, "()=>[{dn:12,k:'stop'},{dn:10,k:'stop-near'},{dn:28,ex2:'decide'},{dn:20,k:'fill'},{dn:25,k:'cancel'},{dn:30,k:'place'},{dn:50,k:'hw'},{dn:null,k:'manage'},{dn:20,k:'x'}].map(ng1Rank)")
        check(f"{t} ranking: protect money 0 · decide 1 · order waiting 2 · everything else (place, missed, homework, manage, check broker) out", rk == [0, 0, 1, 2, -1, -1, -1, -1, -1], rk)
        check(f"{t} Check broker never appears", not js(page, "()=>ng1Items().some(r=>/broker/i.test(r.sym) || /^ex2:/.test(r.key))"))
        # ---------- Today unchanged
        show(); js(page, "()=>ng1Close(true)")
        after = js(page, "()=>document.getElementById('tabToday').innerHTML")
        before2 = js(page, "()=>{ todayRefresh(true); return document.getElementById('tabToday').innerHTML; }")
        check(f"{t} Today HTML identical with the overlay closed (overlay only, no layout change)", after == before2 and not js(page, "()=>!!document.querySelector('#tabToday [data-ng1]')"), len(after))
        check(f"{t} no page errors", not pe, pe[:3])
        # ---------- UP1b — real reload (runs last). The test harness injects its data after launch, so after a bare reload there is no data to
        # show; what a reload must give is a fresh 'first' flag (= shows if due, gap ignored) — the show itself is covered above with first=True.
        js(page, "()=>localStorage.setItem('dash.nudge', JSON.stringify({lastAt: Date.now() - 3600000, ids: []}))")
        page.reload(); page.wait_for_timeout(1200)
        check(f"{t} full reload → a fresh load starts with first = true (stored 'shown 1 h ago' is ignored for a load)", js(page, "()=>NG1.first === true && NG1.hiddenAt === 0"))
    finally:
        b.close()


def main():
    with sync_playwright() as pw:
        for w in (1440, 390, 375): run(pw, w)
    bad = [r for r in results if not r[1]]
    print(f"SUMMARY ng1: {len(results)} checks, {len(bad)} failing")
    for r in bad: print("FAIL", r[0])
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
