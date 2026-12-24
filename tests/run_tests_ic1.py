#!/usr/bin/env python3
"""IC1 — My ideas: Confirm / Invalidate checkboxes · linked stocks (both ways).
A  edit sheet (criteria rows, max 6, empty dropped, Stocks picker + 'Add to Watchlist first', save → persists, old idea saves unchanged)
B  idea page (box n of m, tick/untick from the page stores/clears the date, Stocks chips → Watch with the stock selected, scenarios panel untouched)
C  invalidate pending (title pill · list pill · Today row + priority · Keep · tick again · Drop)
D  stock side (Watch right panel both lists · Homework header · dropped ideas hidden)
E  layout: no document scroll at 1440×900 with 6+6 criteria · 390/360 no overflow · no "…"
Run: python3 tests/run_tests_ic1.py   (IC1_SHOTS=1 → docs/screenshots/ic1-*.png)"""
from watch_restore import restore_watch
import lib_phase39 as _P39
if __name__ == "__main__": _P39.TD6B_LEGACY = True   # TD6c: this suite checks the pre-TD6 Daily layout (dev hook dash.td6bLegacy) — see tests/TD6_retired.md
import sys, os, re, json
from playwright.sync_api import sync_playwright
import nt1_common as N
from re1d_common import js, check, results

SH = bool(os.environ.get("IC1_SHOTS"))
SHD = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "docs", "screenshots")
TX = "(q)=>{ const e=document.querySelector(q); return e ? e.innerText.replace(/\\s+/g,' ').trim() : null; }"


def shot(page, name):
    if not SH: return
    os.makedirs(SHD, exist_ok=True)
    js(page, "()=>{ if(!document.getElementById('icshot')){ const s=document.createElement('style'); s.id='icshot'; s.textContent='@media (max-width:600px){#tabsMain{display:none!important}}'; document.head.appendChild(s); } }")
    page.wait_for_timeout(250); page.screenshot(path=os.path.join(SHD, "ic1-" + name + ".png"))


def put(page, id, d):
    page.evaluate("([i,d])=>firebase.firestore().collection('users').doc('testuid').collection('ideas_my').doc(i).set(d)", [id, d]); page.wait_for_timeout(450)


def get(page, id):
    return page.evaluate("(i)=>firebase.firestore().collection('users').doc('testuid').collection('ideas_my').doc(i).get().then(s=>s.data())", id)


def crit(i, kind, text, ticked=None): return {"id": "c%d" % i, "kind": kind, "text": text, "tickedAt": ticked}


def gold(**x):
    d = N.my(1, ("sat", "XAU"), "Opportunity to Buy Gold", "bull", None, {"tech": "Support 3,290–3,340", "fund": "Central banks keep buying"},
             scenarios=[{"id": "A", "kind": "pullback", "lo": 3290, "hi": 3340, "level": None, "note": "", "hitAt": None}], invLevel=3200, invDir="down", lastPx={"v": 3360, "at": "2026-11-19T05:00:00.000Z"}, side="buy", check="2026-12-06")
    d["criteria"] = [crit(1, "confirm", "Fear spreads on social media"), crit(2, "confirm", "Price enters 3,300 with an H4 reversal bar"),
                     crit(3, "invalidate", "Weekly close below 3,200"), crit(4, "invalidate", "Fed signals a rate hike")]
    d["syms"] = ["AAPL", "COST"]
    d.update(x); return d


def open_idea(page, id):
    js(page, "(i)=>{ nt1OpenMy(i); }", id); page.wait_for_timeout(500)


def run(pw, w):
    tag = "[%d]" % w
    ph = w < 600
    b, page, pe = N.open_nt1(pw, w, 900 if w > 600 else 844)
    restore_watch(page, 'stockTable', 'myIdeaSheet')
    js(page, "(flags)=>flags.forEach(flag=>v491Parking.set(flag, true))", ['watch.ideaRowDetails', 'watch.ideaReviewBadge'])
    try:
        put(page, "g1", gold())
        put(page, "g2", N.my(2, ("market", "US"), "Plain old idea", "neutral", None, {"tech": "x"}))
        js(page, "()=>{ switchTab('watch'); wlSetView('idea'); nt1SegSet('my', true); }"); page.wait_for_timeout(400)
        # ───────── old idea unchanged
        open_idea(page, "g2")
        check(f"{tag} B idea without the new fields: no criteria box, no Stocks line, no pill", js(page, "()=>!document.querySelector('[data-ic1-box],[data-ic1-stocks],[data-ic1-title-pill],[data-ic1-pill]')"))
        same = js(page, "()=>{ const m=myList.find(x=>x.id==='g2'); const h=document.querySelector('[data-nt1b-block]'); const N = t=>t.replace(/ data-h44=\"1\"/g, '').replace(/ ?h44[abr]\\b/g, '').replace(/class=\" \"/g, ''); return !!h && N(h.outerHTML)===N(document.createRange().createContextualFragment(nt1bDetailBlock(m)).firstElementChild.outerHTML); }   /* IPH1: ignore the phone hit-area markers (h44a/h44b/h44r · data-h44) */")
        check(f"{tag} B scenarios panel + ruler = nt1bDetailBlock unchanged", same)
        before = get(page, "g2")
        js(page, "()=>nt1SheetOpen({id:'g2'})"); page.wait_for_timeout(300)
        js(page, "()=>{ const t=document.getElementById('nt1fTitle'); t.value='Plain old idea'; nt1SheetSave(); }"); page.wait_for_timeout(600)
        after = get(page, "g2")
        check(f"{tag} A old idea saved through the sheet gets no criteria / syms / invReviewedAt keys", not any(k in after for k in ("criteria", "syms", "invReviewedAt")), list(after.keys()))
        # ───────── A · edit sheet
        open_idea(page, "g1")
        js(page, "()=>nt1SheetOpen({id:'g1'})"); page.wait_for_timeout(400)
        page.locator("details.editFold:has(#ic1Blk) > summary").click()
        sec = js(page, "()=>[...document.querySelectorAll('[data-ic1-sec]')].map(e=>e.innerText.trim())")
        check(f"{tag} A sheet sections: CONFIRM · TICK WHEN IT HAPPENS / INVALIDATE · TICK WHEN IT HAPPENS / STOCKS · optional", sec == ["CONFIRM · TICK WHEN IT HAPPENS", "INVALIDATE · TICK WHEN IT HAPPENS"] and "STOCKS · optional" in (js(page, TX, "[data-ic1-blk]") or ""), sec)
        order = js(page, """()=>{
          const sheet=document.querySelector('[data-nt1-sheet]');
          const nodes=[sheet.querySelector('#nt1fCheck'),sheet.querySelector('.editNotes'),
                       ...sheet.querySelectorAll('#ic1Blk .nt1d-sec')];
          return nodes.map(n=>n && n.getClientRects().length ? [...sheet.querySelectorAll('*')].indexOf(n) : -1);
        }""")
        check(f"{tag} A order: Review date → Notes → Confirm → Invalidate → Stocks",
              len(order)==5 and min(order)>=0 and order==sorted(set(order)),order)
        rows = js(page, "()=>[...document.querySelectorAll('[data-ic1-in]')].map(i=>[i.dataset.ic1In, i.value])")
        check(f"{tag} A existing criteria load into rows (2 confirm + 2 invalidate)", [r[0] for r in rows] == ["confirm", "confirm", "invalidate", "invalidate"] and rows[0][1] == "Fear spreads on social media", rows)
        # add until max 6 (empty rows) then the button disappears
        for _ in range(4): page.click("[data-ic1-add=confirm]")
        n = js(page, "()=>document.querySelectorAll('[data-ic1-in=confirm]').length")
        check(f"{tag} A max 6 confirm rows → '+ Add confirm' gone", n == 6 and js(page, "()=>!document.querySelector('[data-ic1-add=confirm]')"), n)
        js(page, "()=>{ document.querySelectorAll('[data-ic1-in=confirm]')[2].value='Third confirm'; ic1FIn('confirm',2,'Third confirm'); }")
        page.click("[data-ic1-r='confirm:5'] [data-ic1-rm]"); page.wait_for_timeout(150)
        check(f"{tag} A remove × drops a row and '+ Add confirm' is back", js(page, "()=>document.querySelectorAll('[data-ic1-in=confirm]').length") == 5 and js(page, "()=>!!document.querySelector('[data-ic1-add=confirm]')"))
        page.click("[data-ic1-add=invalidate]"); js(page, "()=>{ ic1FIn('invalidate',2,'Dollar spikes'); }")
        # stocks picker
        page.click("[data-ic1-symadd]"); page.fill("#ic1SymQ", "ZZ"); page.wait_for_timeout(150)
        check(f"{tag} A Stocks: a ticker not in Watchlist → 'Add to Watchlist first' (no auto-add)", (js(page, TX, "[data-ic1-res]") or "") == "Add to Watchlist first" and js(page, "()=>!wlItemOf('ZZ')"))
        page.fill("#ic1SymQ", "AV"); page.wait_for_timeout(150)
        opts = js(page, "()=>[...document.querySelectorAll('[data-ic1-opt]')].map(b=>b.dataset.ic1Opt)")
        check(f"{tag} A Stocks: type-to-search lists Watchlist stocks (AVGO for 'AV')", opts == ["AVGO"], opts)
        page.click("[data-ic1-opt=AVGO]"); page.wait_for_timeout(150)
        chips = js(page, "()=>[...document.querySelectorAll('[data-ic1-sym]')].map(c=>c.dataset.ic1Sym)")
        check(f"{tag} A picking adds a chip (AAPL COST AVGO)", chips == ["AAPL", "COST", "AVGO"], chips)
        page.click("[data-ic1-sym=COST] [data-ic1-symx]"); page.wait_for_timeout(100)
        if w == 1440: shot(page, "sheet-1440")
        if ph: shot(page, "sheet-390")
        # tick one confirm from the sheet, then save
        page.click("[data-ic1-r='confirm:0'] [data-ic1-ftick]")
        page.click("[data-nt1-save]"); page.wait_for_timeout(700)
        d = get(page, "g1")
        cc = d.get("criteria") or []
        check(f"{tag} A save: empty rows dropped → 3 confirm + 3 invalidate persisted", [c["kind"] for c in cc] == ["confirm"] * 3 + ["invalidate"] * 3, [(c["kind"], c["text"][:12]) for c in cc])
        check(f"{tag} A save: syms persisted (AAPL, AVGO) · invReviewedAt untouched", d.get("syms") == ["AAPL", "AVGO"] and "invReviewedAt" not in d, [d.get("syms"), d.get("invReviewedAt")])
        check(f"{tag} A ticked row keeps tickedAt (ISO)", bool(cc and cc[0]["tickedAt"] and re.match(r"\d{4}-\d{2}-\d{2}T", cc[0]["tickedAt"])), cc[:1])
        # reset to the clean fixture
        put(page, "g1", gold()); open_idea(page, "g1")
        # ───────── B · page
        hd = js(page, TX, "[data-ic1-box] [data-ic1-gh=confirm]"), js(page, TX, "[data-ic1-box] [data-ic1-gh=invalidate]")
        check(f"{tag} B box headers 'CONFIRM · 0 of 2' / 'INVALIDATE · 0 of 2'", hd == ("CONFIRM · 0 of 2", "INVALIDATE · 0 of 2"), hd)
        order = js(page, "()=>{ const side=document.querySelector('[data-nt1-side]'); const k=[...side.children].map(e=>e.hasAttribute('data-nt1b-block')?'sc':e.hasAttribute('data-ic1-box')?'box':'x'); return k; }")
        check(f"{tag} B the criteria box sits under the Scenarios panel", order[:2] == ["sc", "box"], order)
        stk = js(page, "()=>[...document.querySelectorAll('[data-ic1-stocks] [data-ic1-chip]')].map(c=>c.innerText.trim())")
        check(f"{tag} B Stocks line under the title: chips 'AAPL ›' 'COST ›'", stk == ["AAPL ›", "COST ›"], stk)
        page.click("[data-ic1-crit=c1]"); page.wait_for_timeout(500)
        st = js(page, "()=>{ const r=document.querySelector('[data-ic1-crit=c1]'); return {on:r.classList.contains('on'), dt:r.querySelector('[data-ic1-dt]').innerText.trim(), h:document.querySelector('[data-ic1-gh=confirm]').innerText.trim(), bg:getComputedStyle(r.querySelector('.ic1-bx')).backgroundColor, tick:myList.find(x=>x.id==='g1').criteria[0].tickedAt}; }")
        check(f"{tag} B tick on the page: stores tickedAt, short date right-aligned, 'CONFIRM · 1 of 2', green box", st["on"] and re.match(r"^\d{1,2} [A-Z][a-z]{2}$", st["dt"]) and st["h"] == "CONFIRM · 1 of 2" and st["bg"] == "rgb(31, 157, 107)" and st["tick"], st)
        check(f"{tag} B a confirm tick creates no pill and no Today row", js(page, "()=>!document.querySelector('[data-ic1-title-pill],[data-ic1-pill]') && !nt1bDueAll().some(x=>x.key==='my:g1' && x.rank===0.5)"))
        page.click("[data-ic1-crit=c1]"); page.wait_for_timeout(500)
        check(f"{tag} B untick clears the date", js(page, "()=>myList.find(x=>x.id==='g1').criteria[0].tickedAt") is None and js(page, TX, "[data-ic1-gh=confirm]") == "CONFIRM · 0 of 2")
        if w == 1440: shot(page, "page-1440")
        # chip → Watch with that stock selected (Momentum AAPL)
        page.click("[data-ic1-chip=AAPL]"); page.wait_for_timeout(700)
        sel = js(page, "()=>({view:wlView, sel:wlSel, trk:wl1Trk, panel:!!document.querySelector('[data-lr5-det]'), tab:activeTab})")
        check(f"{tag} B chip opens Watch › the stock's list with AAPL selected and its panel open", sel["tab"] == "watch" and sel["view"] == "wl" and sel["sel"] == "AAPL" and sel["trk"] == "winner" and sel["panel"], sel)
        js(page, "()=>{ wlSetView('idea'); nt1SegSet('my', true); }"); page.wait_for_timeout(300)
        page.click("[data-nt1-my=g1]") if not ph else None
        open_idea(page, "g1")
        # ───────── C · invalidate pending
        page.click("[data-ic1-crit=c3]"); page.wait_for_timeout(600)
        pill = js(page, TX, "[data-ic1-title-pill]")
        check(f"{tag} C invalidate ticked → title pill 'invalidate ticked · review' after the Bull pill", pill == "invalidate ticked · review" and js(page, "()=>{ const h=document.querySelector('[data-sh-hd]'); const k=[...h.querySelectorAll('*')].map(e=>e.className);   /* HF10: the header now has line wrappers → document order of all descendants */ return k.findIndex(c=>/nt1-vw/.test(c)) < k.findIndex(c=>/ic1-tp/.test(c)); }"))
        rv = js(page, "()=>({t:document.querySelector('[data-ic1-review]').innerText.replace(/\\s+/g,' ').trim(), dark:[...document.querySelectorAll('[data-ic1-review] .btn')].filter(b=>getComputedStyle(b).backgroundColor==='rgb(20, 22, 26)').map(b=>b.innerText.trim())})")
        check(f"{tag} C 'Review: Keep idea · Drop idea' with Drop idea the one dark button", rv["t"] == "Review: Keep idea Drop idea" and rv["dark"] == ["Drop idea"], rv)
        if not ph:
            lp = js(page, "()=>{ const r=document.querySelector('[data-nt1-my=g1]'); return r ? r.innerText.replace(/\\s+/g,' ') : ''; }")
            check(f"{tag} C list row shows the amber pill 'invalidate ticked'", "invalidate ticked" in lp, lp)
        js(page, "()=>{ switchTab('today'); todayRefresh(true); }"); page.wait_for_timeout(600)
        tr = js(page, "()=>{ const r=document.querySelector('[data-nt1b-it=\"my:g1\"]'); return r ? {t:r.innerText.replace(/\\s+/g,' ').trim(), rank:r.dataset.nt1bRank, btn:r.querySelector('[data-nt1b-btn]').innerText.trim(), pill:r.querySelector('[data-nt1b-pill]').innerText.trim()} : null; }")
        check(f"{tag} C Today: one amber row 'XAU · title · invalidate ticked · Review ›' + '<criterion> · ticked <date>'", tr and tr["btn"] == "Review ›" and tr["pill"] == "invalidate ticked" and "Weekly close below 3,200 · ticked" in tr["t"] and tr["t"].startswith("XAU"), tr)
        if w == 1440: shot(page, "today-1440")
        if ph: shot(page, "today-390")
        # priority: price wrong beats invalidate ticked
        put(page, "g1", gold(criteria=[crit(1, "confirm", "A"), crit(3, "invalidate", "Weekly close below 3,200", "2026-11-19T05:00:00.000Z")], lastPx={"v": 3150, "at": "2026-11-19T05:00:00.000Z"}))
        js(page, "()=>{ nt1bHitSweep(); todayRefresh(true); }"); page.wait_for_timeout(500)
        pr = js(page, "()=>nt1bDueAll().filter(x=>x.key==='my:g1').map(x=>[x.rank, x.pill])")
        check(f"{tag} C priority: wrong (price) > invalidate ticked → ONE row, rank 0 '✕ idea wrong'", pr == [[0, "✕ idea wrong"]], pr)
        put(page, "g1", gold(criteria=[crit(1, "confirm", "A"), crit(3, "invalidate", "Weekly close below 3,200", "2026-11-19T05:00:00.000Z")], scenarios=[{"id": "A", "kind": "pullback", "lo": 3290, "hi": 3340, "level": None, "note": "", "hitAt": "2026-11-18T05:00:00.000Z"}], lastPx={"v": 3300, "at": "2026-11-19T05:00:00.000Z"}))
        js(page, "()=>{ todayRefresh(true); }"); page.wait_for_timeout(400)
        pr = js(page, "()=>nt1bDueAll().filter(x=>x.key==='my:g1').map(x=>[x.rank, x.pill])")
        check(f"{tag} C priority: invalidate ticked > level hit → ONE row, rank 0.5", pr == [[0.5, "invalidate ticked"]], pr)
        put(page, "g1", gold(criteria=[crit(1, "confirm", "A"), crit(3, "invalidate", "Weekly close below 3,200", "2026-11-19T05:00:00.000Z")]))
        # Keep
        open_idea(page, "g1")
        page.click("[data-ic1-keep]"); page.wait_for_timeout(600)
        gone = js(page, "()=>({title:!document.querySelector('[data-ic1-title-pill]'), rev:!document.querySelector('[data-ic1-review]'), today:!nt1bDueAll().some(x=>x.key==='my:g1' && x.rank===0.5), list:!/invalidate ticked/.test((document.querySelector('[data-nt1-my=g1]')||{innerText:''}).innerText), rv:!!myList.find(x=>x.id==='g1').invReviewedAt})")
        check(f"{tag} C Keep idea → title pill, Review row, list pill and Today row all disappear (invReviewedAt set)", all(gone.values()), gone)
        js(page, "()=>{ const m=myList.find(x=>x.id==='g1'); const c=m.criteria.slice(); c.push({id:'c9', kind:'invalidate', text:'Another bad sign', tickedAt:new Date(Date.now()+60000).toISOString()}); nt1bPatchMy(m, {criteria:c}); nt1Refresh(); }"); page.wait_for_timeout(500)
        check(f"{tag} C ticking another invalidate brings pill + Today row back", js(page, "()=>!!document.querySelector('[data-ic1-title-pill]') && nt1bDueAll().some(x=>x.key==='my:g1' && x.rank===0.5)"))
        page.click("[data-ic1-drop]"); page.wait_for_timeout(600)
        check(f"{tag} C Drop idea uses the existing drop flow (dropped + Undo toast)", js(page, "()=>myList.find(x=>x.id==='g1').dropped===true && !!document.querySelector('[data-nt1b-undo]')"))
        js(page, "()=>nt1bUndoDo()"); page.wait_for_timeout(400)
        check(f"{tag} C Undo restores it", js(page, "()=>myList.find(x=>x.id==='g1').dropped!==true"))
        # ───────── D · stock side
        put(page, "g1", gold())
        if not ph:
            for sym, trk in (("AAPL", "winner"), ("COST", "ladder")):
                js(page, "([s,t])=>{ switchTab('watch'); wlSetView('wl'); wl1TrkSet(t); wlSel=s; renderWatchlist(); }", [sym, trk]); page.wait_for_timeout(500)
                ln = js(page, TX, "[data-lr5-det] [data-ic1-sl]")
                want = "Ideas · Opportunity to Buy Gold · Bull · confirm 0/2 ›" if trk == "winner" else "Idea · Opportunity to Buy Gold · Bull · 6 Dec ›"   # WC2 B: Compounder panel = one idea row
                check(f"{tag} D {sym} Watch right panel ({trk}): '{want}'", ln == want, ln)
            js(page, "()=>{ const m=myList.find(x=>x.id==='g1'); const c=m.criteria.slice(); c[0]=Object.assign({}, c[0], {tickedAt:'2026-11-18T05:00:00.000Z'}); c[2]=Object.assign({}, c[2], {tickedAt:'2026-11-19T05:00:00.000Z'}); nt1bPatchMy(m, {criteria:c}); nt1Refresh(); }"); page.wait_for_timeout(500)
            js(page, "()=>{ wl1TrkSet('winner'); wlSel='AAPL'; renderWatchlist(); }"); page.wait_for_timeout(400)   # WC2: the confirm / invalidate counts stay on the Momentum panel
            ln = js(page, TX, "[data-lr5-det] [data-ic1-sl]")
            check(f"{tag} D line shows 'confirm 1/2' and amber 'invalidate 1' while pending", ln == "Ideas · Opportunity to Buy Gold · Bull · confirm 1/2 invalidate 1 ›", ln)
            if w == 1440: shot(page, "panel-1440")
            js(page, "()=>hwGo('COST')"); page.wait_for_timeout(600)
            check(f"{tag} D Homework header carries the same line", js(page, TX, "[data-hw1-page] [data-ic1-sl]") is not None, js(page, TX, "[data-hw1-page] [data-ic1-sl]"))
            page.click("[data-hw1-page] [data-ic1-sl]"); page.wait_for_timeout(600)
            check(f"{tag} D tap opens the idea page", js(page, "()=>activeTab==='watch' && wlView==='idea' && mySel==='g1' && !!document.querySelector('[data-nt1-detail=g1]')"))
            put(page, "g1", gold(dropped=True))
            js(page, "()=>{ switchTab('watch'); wlSetView('wl'); wl1TrkSet('winner'); wlSel='AAPL'; renderWatchlist(); }"); page.wait_for_timeout(500)
            check(f"{tag} D a dropped idea is not shown on the stock", js(page, "()=>!document.querySelector('[data-ic1-sl]')"))
            put(page, "g1", gold())
        # ───────── E · layout
        full = gold(criteria=[crit(i, "confirm", "Confirm number %d — something long enough to wrap onto a second line on the phone" % i) for i in range(1, 7)] + [crit(i + 10, "invalidate", "Invalidate number %d — something long enough to wrap onto a second line on the phone" % i, "2026-11-18T05:00:00.000Z" if i == 1 else None) for i in range(1, 7)])
        put(page, "g1", full); js(page, "()=>{ switchTab('watch'); wlSetView('idea'); nt1SegSet('my', true); }"); page.wait_for_timeout(300); open_idea(page, "g1")
        if not ph:
            sc = js(page, "()=>({doc:document.documentElement.scrollHeight - innerHeight, body:document.body.scrollHeight - innerHeight})")
            check(f"{tag} E no document scroll at 1440×900 on the idea page with 6+6 criteria", sc["doc"] <= 1 and sc["body"] <= 1, sc)
        else:
            check(f"{tag} E no horizontal overflow on the idea sheet (6+6 criteria)", js(page, "()=>document.documentElement.scrollWidth<=innerWidth+1"))
            hs = js(page, "()=>[...document.querySelectorAll('[data-ic1-crit]')].map(r=>Math.round(r.getBoundingClientRect().height))")
            check(f"{tag} E every criterion row is ≥ 44px tall (whole row = tap target)", min(hs) >= 44, hs)
        check(f"{tag} E no '…' in the criteria box · text wraps (not clipped)", js(page, "()=>{ const b=document.querySelector('[data-ic1-box]'); return !/…/.test(b.innerText) && [...b.querySelectorAll('.ic1-tx')].every(t=>t.scrollWidth<=t.clientWidth+1); }"))
        shot(page, "page-full-%d" % w)
        check(f"{tag} no console errors", not pe, pe[:3] if pe else "")
    finally:
        b.close()


if __name__ == "__main__":
    with sync_playwright() as pw:
        for w in (1440, 390, 360):
            try: run(pw, w)
            except Exception as ex:
                import traceback; traceback.print_exc(); check(f"[{w}] suite crashed: {ex}", False)
    bad = [r for r in results if not r[1]]
    print("\nIC1: %d checks · %d fail" % (len(results), len(bad)))
    sys.exit(1 if bad else 0)
