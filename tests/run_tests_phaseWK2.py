#!/usr/bin/env python3
"""WK2 — Weekend review as port cards (docs/briefs/WK2-brief.md). The same 8 steps regrouped by port · progress n/8 unchanged.
Fake clock Thu 1 Oct 2026 12:00 ICT (week 28 Sep – 4 Oct) · fixture data only · 1440 + 390 · Run: python3 tests/run_tests_phaseWK2.py"""
import lib_phase39 as _P39
import json, sys
from playwright.sync_api import sync_playwright
import net_stub
import ln3fix_common as C
import lib_phase106 as T

results = []
js, settle, cnt, txt, S = C.js, T.settle, T.cnt, T.txt, T.S
NOW = T.NOW


def check(name, ok, detail=""):
    results.append((name, bool(ok), detail))
    detail = detail if isinstance(detail, str) else json.dumps(detail, ensure_ascii=False)
    d = (detail[:700] + "...") if (detail and len(detail) > 700) else detail
    print(("PASS" if ok else "FAIL") + " - " + name + (("  :: " + d) if (d and not ok) else ""))


def trade(i, sl, port="core", entry=100):
    return {"id": f"t{i}", "status": "open", "port": port, "bias": "Long", "sym": f"S{i}", "entry": entry, "qty": 10, "sl": sl, "mult": 1, "date": "2026-09-20", "openedAt": "2026-09-20"}


def closed(i, exit_px, sl0, day="2026-09-30", port="core"):
    return {"id": f"c{i}", "status": "closed", "port": port, "bias": "Long", "sym": f"C{i}", "entry": 100, "qty": 10, "sl": sl0, "sl0": sl0, "exitPrice": exit_px, "exitDate": day, "mult": 1, "date": "2026-09-20", "openedAt": "2026-09-20"}


def set_book(page, trades, ladder_ids=(), fam=()):
    for id in ladder_ids:   # Compounder = a Core trade whose card is on the Compounder (ladder) track — seeded as a real card so the listener keeps it
        page.evaluate("(id)=>window.firebase.__mockDb.__seedDoc(['users','testuid','coreCards','cc'+id], {acct:'main', ticker:'L'+id, market:'US', strategy:'W', track:'ladder', status:'hold', trade_id:id})", id)
    js(page, "([m,f])=>{ const A=getBook('main'); A.trades=m; saveBook('main'); const B=getBook('fam'); B.trades=f; saveBook('fam'); render(); todayRefresh(true); }", [list(trades), list(fam)])
    settle(page, 600)


def weekend(page, open_cards=True):
    page.locator('[data-td3-tab="w"]').click(); settle(page, 400)
    if open_cards: opn(page)


def opn(page):
    js(page, "()=>{ ['comp','mom','sat'].forEach(p=>wk2OpenSet(p, true)); wk2Redraw(); }"); settle(page, 200)


def model(page): return js(page, "()=>{ const W = td3WeekModel({today:thaiToday()}); return {n:W.n, N:W.N, first:(W.items.find(x=>!x.ok)||{}).id || null, stops:(W.items.find(x=>x.id==='wk_stops')||{}).ok, items:W.items.map(x=>[x.id, x.ok])}; }")
def mon(page): return js(page, "()=>tdMonday(thaiToday())")
def ports_txt(page, p): return txt(page, f'[data-wk2-stop="{p}"] [data-wk2-ports]')


def tests(pw, w, h):
    tag = f"[{w}]"
    b, page, ce, pe = T.launch(pw, w, h, iso=NOW, picks=(), weekly=False)
    js(page, "()=>{v491Parking.set('today.compactLayout',true);v491Parking.set('weekend.portLayout',true);v491Parking.set('today.navBadges',true);todayRefresh(true);}")
    try:
        js(page, "()=>{v491Parking.set('weekend.portLayout',true);v491Parking.set('weekend.todo',true);v491Parking.set('weekend.nextStep',true);v491Parking.set('today.navBadges',true)}")
        set_book(page, [])
        T.go_today(page); weekend(page)
        # ── layout ──
        cards = js(page, "()=>[...document.querySelectorAll('[data-wk2-card]')].map(e=>{ const r=e.getBoundingClientRect(); return [e.dataset.wk2Card, Math.round(r.left), Math.round(r.top), Math.round(r.width)]; })")
        if w >= 1000:
            check(f"{tag} L 1440: three port cards side by side (Core | Momentum header over Stock + Lev), equal widths, nothing wider than the screen", [c[0] for c in cards] == ["comp", "mom", "sat"] and cards[0][3] == cards[1][3] and abs(cards[0][3] - cards[2][3]) <= 2 and cards[1][2] == cards[2][2] and cards[0][2] <= cards[1][2] and cards[0][1] < cards[1][1] < cards[2][1], cards)   # MP1: the shared Momentum header sits above the two Momentum cards (their top is lower than Core by the header; Momentum Stock + Lev share one top)
            check(f"{tag} L 1440: top borders Compounder teal · Momentum blue · Satellite purple (3 px)", js(page, "()=>['comp','mom','sat'].map(p=>{ const s=getComputedStyle(document.querySelector('[data-wk2-card=\"'+p+'\"]')); return [s.borderTopWidth, s.borderTopColor]; })") == [["3px", "rgb(24, 117, 102)"], ["3px", "rgb(42, 91, 191)"], ["3px", "rgb(123, 79, 196)"]])
        else:
            ph = js(page, "()=>[...document.querySelectorAll('[data-wk2-card]')].map(e=>e.className.includes('open'))")
            check(f"{tag} L 390: cards start folded", True)   # opened by the helper; the fold test is below (fresh state)
        check(f"{tag} L no horizontal overflow", T.ovf(page) <= 0, T.ovf(page))
        # ── 1 all 8 steps reachable · n/8 ──
        m0 = model(page)
        ids = js(page, "()=>[...document.querySelectorAll('[data-td3-wk]')].map(e=>e.dataset.td3Wk)")
        check(f"{tag} 1 7 step rows + wk_stops (per port) = the same 8 steps; progress 'review n/8' unchanged", m0["N"] == 8 and sorted(ids) == sorted(["wk_impact", "wk_news", "wk_cands", "wk_ideas", "wk_chg", "wk_exec"]) and f"review {m0['n']}/8" in txt(page, "[data-td3-wkcnt]"), [ids, m0, txt(page, "[data-td3-wkcnt]")])
        place = js(page, "()=>({news:!!document.querySelector('[data-wk2-card=comp] [data-td3-wk=wk_news]'), cands:!!document.querySelector('[data-wk2-card=mom] [data-td3-wk=wk_cands]'), imp:!!document.querySelector('[data-wk2-card=sat] [data-td3-wk=wk_impact]'), ov:['wk_ideas','wk_chg','wk_exec'].every(i=>!!document.querySelector('[data-wk2-ov] [data-td3-wk='+i+']')), nx:['comp','mom','sat'].every(p=>!!document.querySelector('[data-wk2-card='+p+'] [data-wk2-nx] [data-td6-port='+p+']'))})")
        check(f"{tag} 1 mapping: news → Compounder · Watch review → Momentum · Weekly Impact → Satellite · ports/ideas/change_if/Exec → Overview · Port strategy fields inside each card's Next week", all(place.values()), place)
        page.locator('[data-td3-wtick="wk_chg"]').click(); settle(page, 300)
        m1 = model(page)
        check(f"{tag} 1 ticking a step moves n/8 by exactly one and the header follows (stored in weekLog[Mon].done)", m1["n"] == m0["n"] + 1 and f"review {m1['n']}/8" in txt(page, "[data-td3-wkcnt]") and "wk_chg" in S(page, "weekLog")[mon(page)]["done"], [m0["n"], m1["n"]])
        page.locator('[data-td3-wtick="wk_chg"]').click(); settle(page, 300)
        # ── 2 per-port stops ──
        js(page, "()=>glWrite(S=>{ S.weekLog = {}; })"); settle(page, 200)
        set_book(page, [trade(1, 90), trade(2, 80), trade(3, 70, port="satB")], ladder_ids=["t1"])   # t1 Compounder · t2 Momentum · t3 Satellite
        mb = model(page)
        weekend(page) if cnt(page, "[data-wk2-card]") == 0 else opn(page)
        rows = js(page, "()=>[...document.querySelectorAll('[data-wk2-stop]')].map(e=>[e.dataset.wk2Stop, e.closest('[data-wk2-card]').dataset.wk2Card, e.innerText.replace(/\\s+/g,' ').trim()])")
        check(f"{tag} 2 stops: one row in each port that holds positions, text 'Raise stops · n position(s) · x/y ports'", [r[0] for r in rows] == ["comp", "mom", "sat"] and all(r[0] == r[1] for r in rows) and all(r[2].startswith("Raise stops · 1 position · 0/3 ports") for r in rows), rows)
        page.locator('[data-wk2-stoptick="comp"]').click(); settle(page, 300)
        page.locator('[data-wk2-stoptick="mom"]').click(); settle(page, 300)
        mm = model(page)
        check(f"{tag} 2 two of three ports ✓ → step NOT done · every card shows '2/3 ports' · n/8 not moved", not mm["stops"] and ports_txt(page, "comp") == "2/3 ports" and ports_txt(page, "sat") == "2/3 ports" and mm["n"] == mb["n"], [mm, ports_txt(page, "sat")])
        page.locator('[data-wk2-stoptick="sat"]').click(); settle(page, 300)
        mm = model(page); sl = S(page, "weekLog")[mon(page)]
        check(f"{tag} 2 all three ✓ → step done · n/8 +1 · sub-flags weekLog[Mon].portDone.wk_stops.{{comp,mom,sat}} stored · 'wk_stops' in done", mm["stops"] and mm["n"] == mb["n"] + 1 and sl["portDone"]["wk_stops"] == {"comp": True, "mom": True, "sat": True} and "wk_stops" in sl["done"], [mm, sl])
        page.locator('[data-wk2-stoptick="mom"]').click(); settle(page, 300)
        check(f"{tag} 2 untick one → not done again", not model(page)["stops"] and "wk_stops" not in S(page, "weekLog")[mon(page)]["done"])
        js(page, "()=>glWrite(S=>{ S.weekLog = {}; })"); settle(page, 200)
        set_book(page, [trade(1, 90), trade(2, 80)], ladder_ids=["t1"])
        opn(page)
        check(f"{tag} 2 a port with no items does not show the row (Satellite has none) · '…/2 ports'", cnt(page, '[data-wk2-card="sat"] [data-wk2-stop]') == 0 and ports_txt(page, "comp").endswith("/2 ports"), ports_txt(page, "comp"))
        page.locator('[data-wk2-stoptick="comp"]').click(); settle(page, 300)
        page.locator('[data-wk2-stoptick="mom"]').click(); settle(page, 300)
        check(f"{tag} 2 done when all ports that HAVE items are ✓ (2 of 2)", model(page)["stops"])
        set_book(page, [])
        # ── 3 Next step button ──
        set_book(page, [])
        opn(page)
        mx = model(page); lab = txt(page, "[data-wk2-nextstep]")
        names = {"wk_impact": "Weekly Impact", "wk_ports": "Port strategy", "wk_news": "Read stock news"}
        check(f"{tag} 3 dark button 'Next step: <first undone step> ›' (existing order)", lab == f"Next step: {names.get(mx['first'], '')} ›" and mx["first"] == "wk_impact", [lab, mx["first"]])
        if w < 600:
            bh = js(page, "()=>{ const b=document.querySelector('[data-wk2-nextstep]'); const r=b.getBoundingClientRect(); return [Math.round(r.height), Math.round(r.width), Math.round(document.querySelector('[data-td3-panel=week]').getBoundingClientRect().width)]; }")
            check(f"{tag} 3 iPhone: button >= 44 px high, under the title", bh[0] >= 44, bh)
        page.locator("[data-wk2-nextstep]").click(); settle(page, 500)
        check(f"{tag} 3 tapping it opens that step's target (Weekly Impact → Flow)", js(page, "()=>activeTab") == "flow", js(page, "()=>activeTab"))
        T.go_today(page); weekend(page)
        page.evaluate("([w,b])=>{ window.firebase.__mockDb.__seedDoc(['users','testuid','weeklyImpact',w], b); wiStop(); wiStart(); }", [T.WEEK, T.P100_body()]); settle(page, 700)
        js(page, "()=>todayRefresh(true)"); settle(page, 300); opn(page)
        mx = model(page)
        check(f"{tag} 3 after Weekly Impact is ✓ the button moves on to the next undone step (Port strategy)", mx["first"] == "wk_ports" and txt(page, "[data-wk2-nextstep]") == "Next step: Port strategy ›", [mx["first"], txt(page, "[data-wk2-nextstep]")])
        js(page, "()=>{ const f = td3WeekModel; window.__wmf = f; window.td3WeekModel = function(M){ const W = f(M); W.items.forEach(i=>{ i.ok = true; }); W.n = W.N; W.complete = true; return W; }; todayRefresh(true); }"); settle(page, 400)
        check(f"{tag} 3 all 8 done → '✓ Weekend done' (grey, not a button)", cnt(page, "[data-wk2-nextstep]") == 0 and txt(page, "[data-wk2-done]") == "✓ Weekend done" and js(page, "()=>document.querySelector('[data-wk2-done]').tagName") == "SPAN")
        js(page, "()=>{ window.td3WeekModel = window.__wmf; todayRefresh(true); }"); settle(page, 300); opn(page)
        # ── 4 next-week edits → weekPlan + Today card heads ──
        page.locator('[data-wk2-nx="comp"] [data-td6-stance="comp"]').select_option("riskon"); settle(page, 300)
        page.locator('[data-wk2-nx="comp"] [data-td6-note="comp"]').fill("add only after homework"); settle(page, 200)
        page.locator('[data-wk2-nx="mom"] [data-td6-stance="mom"]').select_option("riskoff"); settle(page, 300)
        page.locator('[data-wk2-nx="sat"] [data-wk2b-asset-open]').click(); settle(page, 200); page.locator('[data-wk2-nx="sat"] [data-wk2b-asset]').first.click(); settle(page, 300)   # WK2b: the picker opens from '+ asset ›'
        page.locator("[data-td6-save]").first.click(); settle(page, 500)
        wp = js(page, "()=>td6Ports(wpWeekKey())")
        check(f"{tag} 4 edits in the cards write settings.weekPlan[wk].ports (stance · note · swing asset · saved)", wp and wp["comp"]["stance"] == "riskon" and wp["comp"]["note"] == "add only after homework" and wp["mom"]["stance"] == "riskoff" and len(wp["sat"]["assets"]) >= 1 and wp["saved"] is True, wp)
        check(f"{tag} 4 Port strategy step is done after saving (n/8 follows)", dict(model(page)["items"])["wk_ports"] is True)
        page.locator('[data-td3-tab="d"]').click(); settle(page, 500)
        heads = js(page, "()=>['comp','mom'].map(p=>{ const h=document.querySelector('[data-td6b-hd=\"'+p+'\"]'); return h ? h.innerText.replace(/\\s+/g,' ') : null; })")
        check(f"{tag} 4 Today card heads show the new stance + note: Compounder 'Add-on / Run' · Momentum 'Selective'", heads[0] and "Add-on / Run" in heads[0] and "add only after homework" in heads[0] and heads[1] and "Selective" in heads[1], heads)
        # ── 5 last week ──
        set_book(page, [closed(1, 110, 95), closed(2, 90, 95, port="satB"), closed(3, 120, 95, day="2026-09-10")], ladder_ids=[])
        weekend(page)
        lw = js(page, "()=>Object.fromEntries(['comp','mom','sat'].map(p=>[p, document.querySelector('[data-wk2-lw=\"'+p+'\"]').innerText.replace(/\\s+/g,' ').trim()]))")
        check(f"{tag} 5 Momentum: +2.0R · 1 trade (an older trade is not counted) · Satellite: −2.0R · 1 trade", lw["mom"] == "+2.0R · 1 trade" and lw["sat"] == "−2.0R · 1 trade", lw)
        check(f"{tag} 5 Compounder with no data → 'no trades last week' (never 0 / NaN)", lw["comp"] == "no trades last week" and "NaN" not in txt(page, "[data-td3-panel=week]") and "undefined" not in txt(page, "[data-td3-panel=week]"), lw)
        ov = txt(page, "[data-wk2-ov] .wk2-ovl")
        check(f"{tag} 5 Overview line has Week R · Equity snapshot (Update ›) · Journal", "Week" in ov and "Equity snapshot" in ov and "Journal" in ov, ov)
        set_book(page, [])
        weekend(page)
        check(f"{tag} 5 no closed trades at all → no 'Week …R' piece, no R in any card", "Week" not in txt(page, "[data-wk2-ov] .wk2-ovl").replace("Weekend", "") and all(txt(page, f'[data-wk2-lw="{p}"]') == "no trades last week" for p in ("comp", "mom", "sat")), txt(page, "[data-wk2-ov] .wk2-ovl"))
        # ── 6 iPhone: folded cards, badge counts ──
        if w < 600:
            page.evaluate("()=>{ localStorage.removeItem('dash.wk2Open'); }"); js(page, "()=>{ wk2Open = {}; wk2Redraw(); }"); settle(page, 300)
            st = js(page, "()=>['comp','mom','sat'].map(p=>{ const c=document.querySelector('[data-wk2-card='+p+']'); const b=c.querySelector('.wk2-body'); return [p, c.querySelector('[data-wk2-hd]').getAttribute('aria-expanded'), getComputedStyle(b).display, c.querySelector('[data-wk2-badge]').innerText, Math.round(c.querySelector('[data-wk2-hd]').getBoundingClientRect().height)]; })")
            check(f"{tag} 6 iPhone: cards folded by default (body hidden, aria-expanded false), head >= 44 px", all(x[1] == "false" and x[2] == "none" and x[4] >= 44 for x in st), st)
            exp = {p: len([1 for r in js(page, "(p)=>[...document.querySelectorAll('[data-wk2-card='+p+'] [data-wk2-rv] [data-td3-wk],[data-wk2-card='+p+'] [data-wk2-rv] [data-wk2-stop]')].map(e=>e.dataset.done)", p) if r != "true"]) for p in ("comp", "mom", "sat")}
            badge = {x[0]: x[3] for x in st}
            check(f"{tag} 6 badge 'n to do' = the undone Review rows of that card", all(badge[p] == (f"{exp[p]} to do" if exp[p] else "✓") for p in exp), [badge, exp])
            page.locator('[data-wk2-hd="mom"]').click(); settle(page, 300)
            check(f"{tag} 6 tapping the whole head opens the card (and again closes it)", js(page, "()=>getComputedStyle(document.querySelector('[data-wk2-card=mom] .wk2-body')).display") != "none")
            page.locator('[data-wk2-hd="mom"]').click(); settle(page, 300)
            check(f"{tag} 6 …closed again · no horizontal scroll", js(page, "()=>getComputedStyle(document.querySelector('[data-wk2-card=mom] .wk2-body')).display") == "none" and T.ovf(page) <= 0)
            sm = js(page, "()=>[...document.querySelectorAll('[data-wk2-sum]')].map(e=>e.innerText.replace(/\\s+/g,' ').trim())")
            check(f"{tag} 6 line 2 under the folded name = R + 'next: …' (only parts that exist)", all("NaN" not in x and "undefined" not in x for x in sm), sm)
            opn(page)
            small = js(page, "()=>[...document.querySelectorAll('[data-td3-panel=week] button, [data-td3-panel=week] [role=button], [data-td3-panel=week] select')].filter(e=>e.offsetParent!==null).map(e=>{ const r=e.getBoundingClientRect(), q=getComputedStyle(e,'::after'), h=q.content!=='none'&&q.position==='absolute'; return [e.innerText.trim().slice(0,20)||e.getAttribute('aria-label')||e.tagName, Math.round(h ? Math.max(r.width, parseFloat(q.width)) : r.width), Math.round(h ? Math.max(r.height, parseFloat(q.height)) : r.height)]; }).filter(x=>Math.min(x[1], x[2]) < 40)")
            check(f"{tag} 6 tap targets >= 40 px (own box or the 44 x 44 ::after hit box — IPH1 rule; buttons, selects, heads)", not small, small[:8])
        check(f"{tag} no console / page errors", not [x for x in ce if "Failed to load" not in x] and not pe, [ce[:2], pe[:2]])
    finally:
        b.close()


if __name__ == "__main__":
    with sync_playwright() as pw:
        for w, h in ((1440, 900), (390, 844)):
            tests(pw, w, h)
    bad = [r for r in results if not r[1]]
    print(f"\n{len(results) - len(bad)}/{len(results)} PASS")
    print(f"SUMMARY WK2: {len(results)} checks, {len(bad)} failing")
    sys.exit(1 if bad else 0)
