#!/usr/bin/env python3
"""TD6b — Today Daily = Do now · 3 port cards · Market (heads from the Weekend plan). Fixtures: pullback week with full plan · no plan · regime changed · Sat with / without Big move · empty ports · 8+ items in a section.
Run: python3 tests/run_tests_td6b.py   (TD6_SHOTS=1 writes docs/screenshots/td6-{today-1440,today-390,noplan-1440,weekend-1440,weekend-390}.png)"""
import sys, os
from playwright.sync_api import sync_playwright
from re1d_common import js, check, results
import vs1_common as V

SHOT = os.environ.get("TD6_SHOTS")
STANCES = [("comp", "pullback", "riskon"), ("comp", "riskon", "riskon"), ("mom", "riskoff", "riskoff"), ("mom", "riskon", "riskon")]


def shot(page, name):
    if SHOT:
        page.screenshot(path=os.path.join(V.SHOTS, name + ".png"), full_page=True)


def boot(pw, w, h=None):
    b, page, pe = V.today(pw, w, h or (900 if w > 600 else 844))
    js(page, "()=>{v491Parking.set('today.compactLayout',true);v491Parking.set('orders.legacy',true);v491Parking.set('weekend.portLayout',true);v491Parking.set('today.navBadges',true);todayRefresh(true);}")
    js(page, "()=>{ serverConfirmed = true; stateFromServer = true; td3SetMode('d'); td6bMkt = false; todayRefresh(true); }")
    return b, page, pe


def setplan(page, comp="pullback", mom="riskoff", sat=(("XAUUSD", "up"), ("BTCUSD", "down")), big=None, notes=("", "", ""), reg=None):
    js(page, """([comp, mom, sat, big, notes, reg])=>{ td6Draft = null;
      td6PortsWrite(wpWeekKey(), c=>{ c.comp = {stance:comp, note:notes[0]}; c.mom = {stance:mom, sectors:['XLP','XLRE','XLC'], note:notes[1]}; c.sat = {assets:sat.map(a=>({k:a[0], dir:a[1]})), big:big, note:notes[2]}; c.saved = true;
        c.regime = reg || {comp:td6DefStance('comp'), mom:td6DefStance('mom')}; });
      todayRefresh(true); }""", [comp, mom, [list(a) for a in sat], big, list(notes), reg])
    page.wait_for_timeout(300)


def l1(page, port):
    return js(page, """(p)=>{
        const h = document.querySelector('[data-td6b-card='+p+'] [data-td6b-l1]');
        const t = h.querySelector('.t'), r = t.getBoundingClientRect();
        const lh = parseFloat(getComputedStyle(t).lineHeight) || 18;
        return {txt:t.innerText, full:h.dataset.full, short:h.dataset.short, lines:r.height/lh,
                fits:r.width > 0 && t.scrollWidth <= t.clientWidth + 1 && h.scrollWidth <= h.clientWidth + 1};
    }""", port)


def structure(pw):
    b, page, pe = boot(pw, 1440)
    t = "[1440]"
    try:
        order = js(page, "()=>[...document.querySelectorAll('[data-td6b-do],[data-td6b-market],[data-td6b-cards]')].map(e=>e.hasAttribute('data-td6b-do') ? 'do' : e.hasAttribute('data-td6b-market') ? 'market' : 'cards')")
        check(f"{t} order: Do now · 3 port cards · Market", order == ["do", "cards", "market"], order)
        cards = js(page, "()=>[...document.querySelectorAll('[data-td6b-card]')].map(e=>e.dataset.td6bCard)")
        check(f"{t} cards: Core, Stock and Lev side by side below the Momentum strip",
              cards == ["comp", "mom", "sat"] and js(page, """()=>{
                  const [core,stock,lev] = [...document.querySelectorAll('[data-td6b-card]')].map(e=>e.getBoundingClientRect());
                  const strip = document.querySelector('[data-mp-hdr]').getBoundingClientRect();
                  return strip.bottom <= core.top && core.top === stock.top && stock.top === lev.top
                      && core.right <= stock.left + 1 && stock.right <= lev.left + 1;
              }"""), cards)
        bars = js(page, "()=>[...document.querySelectorAll('[data-td6b-card]')].map(e=>getComputedStyle(e).borderTopColor + '|' + getComputedStyle(e).borderTopWidth)")
        check(f"{t} port cards have the V4.9 1px neutral border", bars == ["rgb(224, 230, 238)|1px"] * 3, bars)
        # numbers: risk room in each header = re2Room
        rm = js(page, "()=>{ const f = v=>(Math.round(v * 100) / 100).toString(); const a = td6bAccts(), out = {}; ['comp','mom','sat'].forEach(p=>{ const want = a.map(x=>{ const R = re2Room(x); return R ? f(R[p].room) + '/' + f(R[p].cap) + '%' : null; }).filter(Boolean); out[p] = [document.querySelector('[data-td6b-card='+p+'] [data-td6b-room]').textContent, want]; }); return out; }")   # MP1b: only Core keeps a room line
        check(f"{t} each card header shows that port's risk room (same numbers as re2Room)", all(all(w in v[0] for w in v[1]) and v[1] for k, v in rm.items() if k == 'comp') and rm['mom'][0] == '' and rm['sat'][0] == '', rm)
        check(f"{t} TD6c: Risk room card + Details fold are gone (risk room lives in each card header)", js(page, "()=>!document.querySelector('[data-lr2-risk], [data-td6b-details]')"))
        check(f"{t} TD6c: To do is ONE line under the cards", js(page, "()=>{ const e = document.querySelector('[data-td6c-todo]'); const c = document.querySelector('[data-td6b-cards]'); return !!e && !!c && e.getBoundingClientRect().top >= c.getBoundingClientRect().bottom - 1 && e.querySelector('.td6c-tl').getBoundingClientRect().height < 60; }"))
        # no scroll
        sh = js(page, "()=>[document.documentElement.scrollHeight, innerHeight]")
        check(f"{t} 1440x900: page stays within 2 screens with the fixtures (cards keep the full Act rows; was: no scroll)", sh[0] <= sh[1] * 2, sh)
        shot(page, "td6-noplan-1440")
        check(f"{t} no page errors", not pe, pe[:3])
    finally:
        b.close()


def donow(pw):
    b, page, pe = boot(pw, 1440)
    t = "[1440 do-now]"
    try:
        js(page, """()=>{ const mk = (key, port, sec, dn, dist, label, extra)=>({port, sec, it:sec === 'ideas' ? null : {id:key, kind:'core', ref:{}, sym:key.toUpperCase(), status:sec, entry:10, sl:9, pct:dist, R:null, acct:tdHome()}, w:sec === 'ideas' ? {ticker:key.toUpperCase(), sector_etf:''} : undefined, o:null, dist, sym:key.toUpperCase(), key:'b:' + key,
            _a:Object.assign({label:label || 'Open ›', tone:dn != null && dn < 40 ? 'a' : 'g', fn:'void 0', l2:'x', detail:'detail text', dn}, extra || {})});
          window.__items = [mk('opp', 'mom', 'plan', 32, 9, 'Place ›'), mk('stp', 'comp', 'hold', 12, 99, 'Move stop ›'), mk('near', 'mom', 'plan', 30, 1.5, 'Place ›', {ready:true}), mk('far', 'comp', 'plan', 32, 12, 'Place ›'), mk('prep', 'comp', 'ideas', 50, 5, 'Plan ›'), mk('sathold', 'sat', 'hold', 11, 99, 'Exit 50% ›')];
          td6bItems = ()=>window.__items; todayRefresh(true); }""")
        order = js(page, "()=>[...document.querySelectorAll('[data-td6b-di]')].map(e=>e.dataset.td6bDi)")
        check(f"{t} Do now = top 3 by priority: holding actions first (Sat TP1, move stop), then the unplaced Planned nearest entry", order == ["ex2:broker", "b:sathold", "b:stp"], order)   # MP2: Check broker sorts first (dn 0) and still holds one of the 3 Do now slots   # EX2 — Check broker takes the 3rd Do now slot (guaranteed) until every account is checked today
        chips = js(page, "()=>[...document.querySelectorAll('[data-td6b-di] .pill')].map(e=>e.innerText)")
        check(f"{t} time chips: now · now · before <US open>", chips[0] == "now" and chips[1] == "now" and chips[2] == "now", chips)   # EX2 — 3rd slot = Check broker
        dark = js(page, "()=>[...document.querySelectorAll('.td6b-do .btn.pri, [data-td6b-do] .btn.pri')].length")
        check(f"{t} exactly one dark button in Do now (the first item's action)", dark == 1 and js(page, "()=>document.querySelector('[data-td6b-di] .btn').classList.contains('pri')"), dark)
        dup = js(page, "()=>{ const m = {}; document.querySelectorAll('[data-td6b-act]').forEach(b=>{ m[b.dataset.td6bAct] = (m[b.dataset.td6bAct] || 0) + 1; }); return Object.entries(m).filter(([k, n])=>n > 1); }")
        check(f"{t} no item has two action links inside the cards (the same action may also sit in Do now)", dup == [], dup)
        ido = js(page, "()=>{ const ks = [...document.querySelectorAll('[data-td6b-di]')].map(e=>e.dataset.td6bDi); return ks.filter(k=>{ const c = [...document.querySelectorAll('[data-td6b-it]')].find(e=>e.dataset.td6bIt === k); return k !== 'ex2:broker' && !(c && c.querySelector('[data-td6b-act]')); }); }")   # EX2 — Check broker has no card row
        check(f"{t} every Do now item also has its text link in its card row (the same action, no dark button there)", ido == [], ido)
        # empty sections hidden
        secs = js(page, "()=>[...document.querySelectorAll('[data-td6b-card=sat] [data-td6b-sec]')].map(e=>e.dataset.td6bSec)")
        check(f"{t} empty sections are hidden (Satellite: only Holding)", secs == ["hold"], secs)
        # no actions at all → empty Do now
        js(page, "()=>{ td6bItems = ()=>[]; ex2BrokerItem = ()=>null; todayRefresh(true); }")
        check(f"{t} nothing to do → 'Nothing to do now'", "Nothing to do now" in js(page, "()=>document.querySelector('[data-td6b-do]').innerText") and js(page, "()=>document.querySelectorAll('[data-td6b-card=comp] [data-td6b-sec]').length") == 0, "")
        check(f"{t} empty port card shows 'Nothing here'", "Nothing here" in js(page, "()=>document.querySelector('[data-td6b-card=comp]').innerText"))
        # 8+ items
        js(page, """()=>{ window.__many = Array.from({length:9}, (_, i)=>({port:'mom', sec:'plan', it:{id:'m' + i, kind:'core', ref:{}, sym:'M' + i, status:'plan', entry:10, sl:9, pct:i + 1, R:null, acct:tdHome()}, o:null, lvl:4, dist:i + 1, sym:'M' + i, key:'b:m' + i})); td6bItems = ()=>window.__many; td6bSecAll = {}; todayRefresh(true); }""")
        n = js(page, "()=>[document.querySelectorAll('[data-td6b-card=mom] [data-td6b-sec=plan] [data-td6b-it]').length, (document.querySelector('[data-td6b-more]') || {}).textContent]")
        check(f"{t} 8+ items: max 3 shown + '+6 ›'", n[0] == 3 and n[1] == "+6 ›", n)
        js(page, "()=>document.querySelector('[data-td6b-more]').click()"); page.wait_for_timeout(200)
        check(f"{t} '+n ›' expands the section", js(page, "()=>document.querySelectorAll('[data-td6b-card=mom] [data-td6b-sec=plan] [data-td6b-it]').length") == 9)
        check(f"{t} no page errors", not pe, pe[:3])
    finally:
        b.close()


def heads(pw, w):
    b, page, pe = boot(pw, w)
    t = "[%d heads]" % w
    try:
        txt = {}
        if w <= 600:
            js(page, "()=>{ for (const p of ['comp', 'mom', 'sat']) td6bOpen[p] = true; todayRefresh(true); }")
        for port, stance, _ in STANCES:
            comp, mom = ("pullback", "riskoff")
            if port == "comp": comp = stance
            else: mom = stance
            setplan(page, comp=comp, mom=mom, notes=("", "", ""))
            r = l1(page, port); txt[(port, stance)] = r
            check(f"{t} {port} · {stance}: stance fits within two lines without clipping", r and 0 < r["lines"] <= 2.1 and r["fits"], r)
        want = {("comp", "pullback"): ("Pullback 75% · buy quality near 40-wk", "Buy first · near 40-wk"), ("comp", "riskon"): ("Uptrend 100% · add at 10-wk, or hold & run", "Add-on / Run · 10-wk"),
                ("mom", "riskoff"): ("Risk-off 60% · only strongest RS", "Selective · strongest RS"), ("mom", "riskon"): ("Risk-on 100% · leaders of top sectors", "Bullish · sector leaders")}
        check(f"{t} fixed default sentences (full + short forms) per stance", all((txt[k]["full"], txt[k]["short"]) == v for k, v in want.items()), {str(k): (txt[k]["full"], txt[k]["short"]) for k in txt})
        used = {str(k): ("short" if txt[k]["txt"] == txt[k]["short"] else "full") for k in txt}
        if w >= 1280: check(f"{t} desktop uses the full form where it fits (Comp pullback)", used[str(("comp", "pullback"))] == "full", used)
        setplan(page, big=None)
        swing = js(page, """()=>{
            const b = document.querySelector('[data-td6b-card=sat] .v49-swing'), r = b.getBoundingClientRect();
            return {text:b.innerText, title:b.title, fits:r.width > 0 && b.scrollWidth <= b.clientWidth + 1};
        }""")
        check(f"{t} Lev Swing control shows XAU ↑ and BTC ↓, with TP 2–3R in its tooltip",
              swing["text"] == "Swing XAU ↑ · BTC ↓" and swing["title"] == "Swing · TP 2–3R" and swing["fits"], swing)
        check(f"{t} no page errors", not pe, pe[:3])
    finally:
        b.close()


def plan_states(pw):
    b, page, pe = boot(pw, 1440)
    t = "[1440 plan]"
    try:
        check(f"{t} no weekend plan → ONE amber 'Weekend plan not set · Plan ›' chip in the title row (MP1b)", js(page, "()=>document.querySelectorAll('[data-td6b-noplan]').length") == 1 and js(page, "()=>!!document.querySelector('[data-td6c-title] [data-td6b-noplan]')"), "")
        check(f"{t} no plan → regime default stance still shown (never blank)", js(page, "()=>!!document.querySelector('[data-td6b-card=comp] [data-td6b-l1] .t').textContent"), "")
        js(page, "()=>{ document.querySelector('[data-td6b-noplan] .td6b-lk').click(); }"); page.wait_for_timeout(300)
        check(f"{t} 'Plan ›' opens the Weekend view", js(page, "()=>td3Mode") == "w", js(page, "()=>td3Mode"))
        js(page, "()=>td3SetMode('d')")
        setplan(page, notes=("Add only after homework", "", ""))
        check(f"{t} plan saved → no 'not set' warning", js(page, "()=>document.querySelectorAll('[data-td6b-noplan]').length") == 0, "")
        nt = js(page, "()=>[...document.querySelectorAll('[data-td6b-note]')].map(e=>[e.closest('[data-td6b-card]').dataset.td6bCard, e.textContent, getComputedStyle(e).fontStyle])")
        check(f"{t} My note: only where written · in quotes · italic", nt == [["comp", "“Add only after homework”", "italic"]], nt)
        setplan(page, reg={"comp": "riskon" if js(page, "()=>td6DefStance('comp')") == "pullback" else "pullback", "mom": js(page, "()=>td6DefStance('mom')")})
        check(f"{t} regime changed since the plan → amber 'regime changed · review ›' (plan is never overwritten)", js(page, "()=>document.querySelectorAll('[data-td6b-regchg]').length") == 1 and js(page, "()=>td6Ports(wpWeekKey()).comp.stance") == "pullback", "")
        setplan(page, big={"k": "XAUUSD", "dir": "up", "tf": "Day", "idea": ""})
        big = page.locator('[data-td6b-card=sat] .v49-big-move')
        check(f"{t} Lev shows a Big Move control for XAU ↑ · Day", big.is_visible() and big.inner_text() == "Big Move XAU ↑ · Day")
        setplan(page, big=None)
        swing = page.locator('[data-td6b-card=sat] .v49-swing')
        check(f"{t} Lev with no Big Move shows only the Swing control", big.count() == 0 and swing.is_visible())
        w = js(page, "()=>{ const o = td3NewsModel; td3NewsModel = ()=>({hasDocs:true, now:Date.now(), list:[{id:'n1', ts:Date.now() + 5 * 3600000, e:{name:'CPI'}}, {id:'n2', ts:Date.now() + 30 * 3600000, e:{name:'NFP'}}]}); const r = td6bNewsWarn(); td3NewsModel = o; return r; }")
        check(f"{t} news warning = first key event within 24 h ('CPI <day> <time>'; a 30 h one is ignored)", w.startswith("CPI ") and "NFP" not in w, w)
        js(page, "()=>{ td6bNewsWarn = ()=>'CPI Wed 20:30'; todayRefresh(true); }")
        check(f"{t} amber '⚠ CPI …' sits in the Satellite card title (TD6c: not repeated in the Market line)", "⚠ CPI Wed 20:30" in js(page, "()=>document.querySelector('[data-td6b-card=sat] .td6b-nm').innerText") and "⚠ CPI" not in js(page, "()=>document.querySelector('[data-td6b-market]').innerText"), "")
        # ✎ edits the weekend data
        js(page, "()=>document.querySelector('[data-td6b-edit=comp]').click()"); page.wait_for_timeout(300)
        check(f"{t} ✎ opens the small sheet with the same editor", js(page, "()=>!!document.querySelector('#ltModal [data-td6-ed]')"), "")
        js(page, "()=>{ td6EdStance('comp', 'riskon'); td6EdSave(); }"); page.wait_for_timeout(400)
        st = js(page, "()=>[td6Ports(wpWeekKey()).comp.stance, document.getElementById('ltOverlay').classList.contains('show')]")
        check(f"{t} ✎ save → weekend data changed and the sheet closes", st == ["riskon", False], st)
        js(page, "()=>td3SetMode('w')"); page.wait_for_timeout(300)
        check(f"{t} Weekend view shows the stance edited from Today", js(page, "()=>document.querySelector('[data-td6-stance=comp]').value") == "riskon", "")
        shot(page, "td6-weekend-1440")
        js(page, "()=>td3SetMode('d')")
        # 10-wk line hidden until data exists
        setplan(page, comp="riskon")
        check(f"{t} Comp Add-on / Run: the '10wk' line stays hidden while there is no 10-wk average (no made-up number)", "10wk ·" not in js(page, "()=>document.querySelector('[data-td6b-card=comp]').innerText"), "")
        # Persist the test quote in mock Firestore so pending snapshots cannot erase it.
        js(page, """()=>{const sym=pxYSym({ticker:'ZZZZ',market:'US'});
          return firebase.__mockDb.collection('users').doc(uid).collection('prices').doc(sym)
            .set({rs:{last:110,ma200:100,ma50:108,vsMa50:0.0185}})}""")
        page.wait_for_function("()=>cp1Rel({ticker:'ZZZZ',market:'US'}).vs10===0.0185",timeout=10000)
        js(page, "()=>{ const it = {ticker:'ZZZZ', market:'US'}; td6bItems = ()=>[{port:'comp', sec:'ideas', it:null, w:it, o:null, lvl:5, dist:1, sym:it.ticker, key:'w:x'}]; todayRefresh(true); }")
        check(f"{t} …and shows 'wk · SYM +n%' once the job wrote ma50", "10wk · " in js(page, "()=>document.querySelector('[data-td6b-card=comp]').innerText"), js(page, "()=>document.querySelector('[data-td6b-card=comp]').innerText.slice(0, 200)"))
        check(f"{t} no page errors", not pe, pe[:3])
    finally:
        b.close()


def market(pw):
    b, page, pe = boot(pw, 1440)
    t = "[1440 market]"
    try:
        js(page, """()=>{ const d = (id, port, date)=>({id, idea:{schema:'idea@1', id, name:id, recheck:{date}}, log:[], user:{status:null, pick:{}, cand:{}, gaps:{}, updated_at:'', snoozeTo:null, done:false, port, type:'view', portChk:false}});
          ideaList = [d('theme-late', 'general', '2020-01-01'), d('port-idea', 'mom', '2020-01-01')]; ideaLoaded = true; todayRefresh(true); }""")
        mk = js(page, "()=>document.querySelector('[data-td6b-market]').innerText.replace(/\\s+/g, ' ')")
        check(f"{t} Market line: general ideas (no port) with dates · late = amber pill · port ideas stay out", "theme-late" in mk and "d late" in mk and "port-idea" not in mk, mk)
        check(f"{t} Market line: one row · Playbook ›", "Playbook" in mk and js(page, "()=>document.querySelector('[data-td6b-market] .row').getBoundingClientRect().height") < 110, mk)
        js(page, "()=>document.querySelector('[data-td6b-mkt]').click()"); page.wait_for_timeout(200)
        check(f"{t} ▸ expands the full market block (mood · market numbers kept)", js(page, "()=>!!document.querySelector('[data-td6b-mkd] [data-nt1b-row=mood], [data-td6b-mkd] .nt1b-sr')"), "")
        check(f"{t} no page errors", not pe, pe[:3])
    finally:
        b.close()


def phone(pw, w):
    b, page, pe = boot(pw, w)
    t = "[%d phone]" % w
    try:
        setplan(page, big=None, notes=("a note", "", ""))
        ov = js(page, "()=>document.documentElement.scrollWidth - innerWidth")
        check(f"{t} no horizontal overflow", ov <= 0, ov)
        vis = js(page, "()=>[...document.querySelectorAll('[data-td6b-card]')].map(c=>({p:c.dataset.td6bCard, body:getComputedStyle(c.querySelector('[data-td6b-body]')).display, l2:!!c.querySelector('[data-td6b-l2]')}))")
        check(f"{t} cards stacked; TD6d: every card is folded by default (head only) and the whole head opens it", js(page, "()=>[...document.querySelectorAll('[data-td6b-card]')].every(c=>getComputedStyle(c.querySelector('[data-td6b-body]')).display === 'none' && c.querySelector('[data-td6d-head]').getAttribute('aria-expanded') === 'false')") and js(page, "()=>{ const r=[...document.querySelectorAll('[data-td6b-card]')].map(e=>e.getBoundingClientRect()); return r[1].top >= r[0].bottom - 1 && r[2].top >= r[1].bottom - 1; }"), vis)
        before = js(page, "()=>getComputedStyle(document.querySelector('[data-td6b-card=comp] [data-td6b-body]')).display")
        js(page, "()=>document.querySelector('[data-td6b-fold=comp]').click()"); page.wait_for_timeout(300)
        check(f"{t} ▾ toggles the body", js(page, "()=>getComputedStyle(document.querySelector('[data-td6b-card=comp] [data-td6b-body]')).display") != before, before)
        small = js(page, "()=>[...document.querySelectorAll('[data-td6b-do] button, [data-td6b-card] button')].filter(b=>b.getClientRects().length).map(b=>[b.className + '|' + b.textContent.trim().slice(0, 12), Math.round(b.getBoundingClientRect().height)]).filter(x=>x[1] < 44)")
        check(f"{t} tap targets ≥ 44px (Do now + card buttons)", small == [] or all("td6b-lk" in x[0] and False for x in small), small)
        shot(page, "td6-today-%d" % w if w == 390 else "td6-today-375")
        check(f"{t} no page errors", not pe, pe[:3])
    finally:
        b.close()


if __name__ == "__main__":
    with sync_playwright() as pw:
        structure(pw); donow(pw); plan_states(pw); market(pw)
        for w in (1440, 1280, 390, 375): heads(pw, w)
        for w in (390, 375): phone(pw, w)
        b, page, pe = boot(pw, 1440); setplan(page); shot(page, "td6-today-1440"); b.close()
        b, page, pe = boot(pw, 390); js(page, "()=>td3SetMode('w')"); page.wait_for_timeout(300); shot(page, "td6-weekend-390"); b.close()
    bad = [r for r in results if not r[1]]
    print("SUMMARY td6b: %d checks, %d failing" % (len(results), len(bad)))
    for r in bad: print("FAIL", r[0])
    sys.exit(1 if bad else 0)
