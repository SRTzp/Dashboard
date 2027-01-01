#!/usr/bin/env python3
"""EX2 — Execution helpers: Not placed · Check broker · Decide (3 sheets that open on tap; Today layout unchanged). phaseEX2
Run: python3 tests/run_tests_ex2.py   (EX2_SHOTS=1 writes docs/screenshots/ex2-{notplaced,broker,decide}-{390,1440}.png)"""
import sys, os
from playwright.sync_api import sync_playwright
from re1d_common import js, check, results
import hf5_common as H

SHOT = os.environ.get("EX2_SHOTS"); SHOTS = H.SHOTS


def shot(page, name):
    if SHOT:
        js(page, "()=>{ document.querySelectorAll('.sd-toast').forEach(e=>e.classList.remove('show')); }")
        page.screenshot(path=os.path.join(SHOTS, name + ".png"))


def sheet(page): return js(page, "()=>{ const s = document.querySelector('[data-ex2-sheet]'); return s ? {k:s.dataset.ex2Sheet, t:s.innerText.replace(/\\s+/g, ' ').trim()} : null; }")
def _row(page, sym): return js(page, "(s)=>{ const r = [...document.querySelectorAll('[data-td6b-it]')].find(x=>x.dataset.re2Row === s); const d = r && r.querySelector('details[data-v491-park=\"today.positionDetails\"]'); if(d)d.open=true; const st = r && r.querySelector('[data-ex2-st]'); return r ? {st:st ? st.innerText.trim() : '', stc:st ? getComputedStyle(st).color : '', l1:r.querySelector('.l1').innerText.replace(/\\s+/g, ' '), l2:r.querySelector('[data-td6c-l2]').innerText.replace(/\\s+/g, ' '), btn:r.querySelector('[data-td6b-act]').innerText.trim(), re2:r.querySelector('[data-td6b-act]').dataset.re2Btn || ''} : null; }", sym)
def row(page, sym, want=None):
    """Settled read (EX3 determinism): re-read until two reads in a row agree (and `want(r)` holds, if given) — max ~6 s — so a slow/loaded machine can't catch the row mid-render. Fixed harness clock + fixture px (CCC 70.5 / pxDate set by the test) leave no other input."""
    last = None
    for _ in range(50):
        r = _row(page, sym)
        if r is not None and r == last and (want is None or want(r)): return r
        last = r; page.wait_for_timeout(120)
    return last
def close(page): js(page, "()=>ex2Close()"); page.wait_for_timeout(100)
def set_card(page, sym, patch):
    js(page, "([s, p])=>{ const c = coreCardsList.find(c=>c.ticker===s); if(c && c.id){const doc=window.firebase.__mockDb.collection('users').doc('testuid').collection('coreCards').doc(c.id);doc.set(p,{merge:true});} coreCardsList.forEach(c=>{ if(c.ticker === s) Object.assign(c, p); }); (coreCardsRaw || []).forEach(c=>{ if(c.ticker === s) Object.assign(c, p); }); re1Cache = {}; todayRefresh(true); }", [sym, patch]); page.wait_for_timeout(350)


def run(pw, w):
    t = "[%d]" % w
    b, page, ce, pe = H.start(pw, w, 900 if w > 600 else 844)
    page.evaluate("flags=>{flags.forEach(k=>v491Parking.set(k));todayRefresh(true)}", ['orders.legacy'])
    try:
        js(page, "()=>{v491Parking.set('today.positionDetails',true);todayRefresh(true)}")
        js(page, "()=>{ const s = document.createElement('style'); s.textContent = '#tabsMain{display:none!important}'; document.head.appendChild(s); }")
        H.mk(page, "s1", "XAUUSD", "Short", created_at="2026-10-02T01:00:00Z"); page.wait_for_timeout(300)
        # ---------- stocks: waiting → decide
        set_card(page, "KO", {"pxDate": "2026-09-18"})
        stale = row(page, "KO")
        check(f"{t} stale quote cannot trigger entry", stale and stale["st"] == "waiting" and stale["re2"] == "place", stale)
        set_card(page, "KO", {"pxDate": js(page, "()=>ux3LastDone()")})
        r = row(page, "KO")
        check(f"{t} stock plan before a trigger: grey 'n.n% to entry' on line 1 next to the ticker · ticket stays on line 2 · action stays Place ›", r and r["st"].endswith("% to entry") and r["l1"].startswith("KO") and r["l2"].startswith(("#", "Entry")) and ("SL" in r["l2"] or "Stop" in r["l2"]) and (r["btn"].startswith("Place") or r["btn"] == "ดูคำสั่ง ›" and r["re2"] == "place"), r)
        grey = r["stc"]
        set_card(page, "CCC", {"pxDate": "2026-10-01"})
        js(page, "()=>{ ln4Write(o=>{ o.ex2 = o.ex2 || {}; o.ex2.hit = {}; }); EX2.hitSent = {}; todayRefresh(true); }"); page.wait_for_timeout(500)
        r = row(page, "CCC", lambda x: x["btn"].startswith("decide"))
        check(f"{t} stock: close reached entry on a past day → 'entry hit 1 d · not placed' + decide ›", r and r["btn"].startswith("decide") and r["st"] == "entry hit 1 d" and r["stc"] != grey and ("SL" in r["l2"] or "Stop" in r["l2"]), r)
        check(f"{t} stock: a close dated TODAY is not decided yet (from the next day)", (row(page, "BBB.BK")["btn"].startswith("Place") or row(page, "BBB.BK")["btn"] == "ดูคำสั่ง ›" and row(page, "BBB.BK")["re2"] == "place"), row(page, "BBB.BK"))
        di = js(page, "()=>[...document.querySelectorAll('[data-td6b-di]')].map(e=>e.innerText.replace(/\\s+/g, ' '))")
        check(f"{t} Do now carries the decide item", any("CCC" in x for x in di), di)
        set_card(page, "CCC", {"pxDate": "2026-10-02"})
        set_card(page, "KO", {"created_at": "2026-09-28T01:00:00Z"})
        r = row(page, "KO")
        check(f"{t} stock: plan 3+ trading days old and not placed → decide", r["btn"].startswith("decide") and r["st"] == "Day 5" and ("SL" in r["l2"] or "Stop" in r["l2"]), r)
        # decide sheet
        js(page, "()=>ex2DecideOpen('%s')" % js(page, "()=>td6bItems().find(x=>x.sym==='KO').it.id")); page.wait_for_timeout(250)
        s = sheet(page)
        check(f"{t} Decide sheet (EX2b): Mark placed (dark) · Skip · Later ▾ in the footer · Drop… in the ⋯ menu", s and s["k"] == "decide" and all(x in s["t"] for x in ("Mark placed", "Skip · not a valid setup", "Later ▾")) and js(page, "()=>!!document.querySelector('[data-ex2b-menu] [data-ex2-drop]')"), s)
        sz = js(page, "()=>[...document.querySelectorAll('[data-ex2-sheet] button')].filter(b=>b.getClientRects().length).map(b=>[b.innerText.trim().slice(0, 12), Math.round(b.getBoundingClientRect().height), Math.round(b.getBoundingClientRect().right)])")
        check(f"{t} Decide buttons ≥ 44px tall, inside the screen", all(x[1] >= 44 and x[2] <= w for x in sz), sz)
        sw = js(page, "()=>{ const s = document.querySelector('#bdPop .ui-sheet').getBoundingClientRect(); return [Math.round(s.width), Math.round(s.height), innerWidth, innerHeight]; }")
        check(f"{t} sheet (EX2b = the Place order sheet): " + ("phone full width" if w <= 600 else "desktop wide sheet"), (sw[0] == w) if w <= 600 else 400 <= sw[0] <= 760, sw)
        shot(page, f"ex2-decide-{w}")
        js(page, "()=>ex2LaterToggle()")
        check(f"{t} Review later ▾ offers tomorrow / 3 days / next week", js(page, "()=>[...document.querySelectorAll('[data-ex2-l]')].map(b=>b.innerText.trim())") == ["Tomorrow", "In 3 days", "Next week"])
        js(page, "()=>document.querySelector('[data-ex2-l=\"1\"]').click()"); page.wait_for_timeout(300)
        check(f"{t} Review later hides the plan from decide (row back to Place ›)", sheet(page) is None and row(page, "KO")["btn"] == "ดูคำสั่ง ›" and row(page, "KO")["re2"] == "place", row(page, "KO"))
        js(page, "()=>ln4Write(o=>{ o.ex2.later = {}; })"); page.wait_for_timeout(400)
        set_card(page, "KO", {"created_at": "2026-09-28T01:00:00Z"})
        check(f"{t} …and it asks again once the date passes", row(page, "KO")["btn"].startswith("decide"), row(page, "KO"))
        # drop
        js(page, "()=>document.querySelector('[data-td6b-act]') && 0")
        js(page, "()=>{ ex2DecideOpen(td6bItems().find(x=>x.sym==='KO').it.id); document.querySelector('[data-ex2-drop]').click(); }"); page.wait_for_timeout(300)
        d = js(page, "()=>({sheet:!document.querySelector('[data-ex2-sheet]'), re4:!!document.querySelector('[data-re4-reason]'), reason:(document.querySelector('[data-re4-reason]')||{}).value})")
        check(f"{t} Drop… → one reason (Missed pre-selected, same as Missed → Journal › Not taken)", d["sheet"] and d["re4"] and d["reason"] == "missed", d)
        js(page, "()=>{ re4Go(); }"); page.wait_for_timeout(500)
        nt = js(page, "()=>{ const v = ln4Cfg().valid || {}; return Object.keys(v).filter(k=>v[k].missed || v[k].notTaken).length; }")
        check(f"{t} Drop writes the Not taken record", nt >= 1, nt)
        # mark placed
        set_card(page, "CCC", {"pxDate": "2026-10-01"})
        js(page, "()=>{ ex2DecideOpen(td6bItems().find(x=>x.sym==='CCC').it.id); document.querySelector('[data-ex2-mark]').click(); }"); page.wait_for_timeout(500)
        mp = js(page, "()=>({ex2:!!document.querySelector('[data-ex2-sheet]'), place:!!document.getElementById('bdPop') || !!document.querySelector('.core-sheet, .ui-sheet-backdrop')})")
        check(f"{t} Decide › Mark placed (EX2b) commits at once: sheet closes, no second Place order sheet, plan Ordered + Undo toast", not mp["ex2"] and not mp["place"] and js(page, "()=>bdItems().find(x=>x.sym==='CCC').status") == "ord" and js(page, "()=>!!document.querySelector('[data-td3-undo]')"), mp)
        js(page, "()=>{ try{ pb2Render && (pb2 = null); coreSheetClose(); bdPopClose(); }catch(e){} document.querySelectorAll('.ui-sheet-backdrop').forEach(n=>n.remove()); }")
        # ---------- Sat
        r = row(page, "XAU")
        check(f"{t} Sat plan: 'Alert hit ›' replaces Place ›, grey 'waiting for alert · 0 d' on line 1, ticket on line 2", r and r["btn"].startswith("Alert hit") and r["st"].startswith("waiting for alert · ") and r["st"].endswith(" d") and r["l2"].strip() != "" and r["re2"] != "place", r)
        js(page, "()=>document.querySelector('[data-td6b-it][data-re2-row=\"XAU\"]').click()"); page.wait_for_timeout(300)
        s = sheet(page); al = js(page, "()=>{ const i = sat7dIdea('s1'); return {at:i.alertAt || null, n:(i.alertLog || []).length}; }")
        check(f"{t} Sat: tapping the row opens Decide WITHOUT recording an alert", s and s["k"] == "decide" and al["at"] is None and al["n"] == 0, [s, al])
        close(page)
        js(page, "()=>document.querySelector('[data-td6b-it][data-re2-row=\"XAU\"] [data-td6b-act]').click()"); page.wait_for_timeout(500)
        s = sheet(page); al = js(page, "()=>{ const i = sat7dIdea('s1'); return {at:!!i.alertAt, log:i.alertLog || []}; }")
        check(f"{t} Sat: Alert hit › opens Decide at once and stores alertAt + alertLog[{{at, action:'hit'}}]", s and s["k"] == "decide" and " Alert " in (" " + s["t"]) and al["at"] and al["log"] and al["log"][-1]["action"] == "hit", [s, al])
        js(page, "()=>document.querySelector('[data-ex2-skip]').click()"); page.wait_for_timeout(500)
        al = js(page, "()=>{ const i = sat7dIdea('s1'); return {at:i.alertAt || null, log:i.alertLog || [], st:bdById('s1').status}; }")
        check(f"{t} Skip (one tap): pushes {{action:'skip', reason:'not a valid setup (chasing / not early trend)'}}, clears alertAt, plan stays Planned", sheet(page) is None and al["at"] is None and al["log"][-1]["action"] == "skip" and al["log"][-1]["reason"] == "not a valid setup (chasing / not early trend)" and al["st"] == "plan", al)
        set_card(page, "KO", {})
        js(page, "()=>{ const i = sat7dIdea('s1'); i.created_at = '2026-09-30T01:00:00Z'; i.alertLog = [{at:'2026-09-30T02:00:00Z', action:'skip', reason:'x'}]; re1Cache = {}; todayRefresh(true); }"); page.wait_for_timeout(300)
        r = row(page, "XAU")
        check(f"{t} Sat: plan 2 trading days old (last skip 2 d ago) → decide", r["btn"].startswith("decide") and r["st"] == "Day 3", r)
        js(page, "()=>{ const i = sat7dIdea('s1'); i.alertLog = [{at:'2026-10-02T02:00:00Z', action:'skip', reason:'x'}]; re1Cache = {}; todayRefresh(true); }"); page.wait_for_timeout(300)
        check(f"{t} Skip restarts the 2-day count", row(page, "XAU")["btn"].startswith("Alert hit"), row(page, "XAU"))
        # ---------- placed n/m → Not placed
        js(page, "()=>{ au2Sync(); }"); page.wait_for_timeout(300)
        chip = js(page, "()=>{ const c = document.querySelector('[data-au2-exec]'); return c ? {x:+c.dataset.au2X, y:+c.dataset.au2Y} : null; }")
        js(page, "()=>document.querySelector('[data-au2-exec]').click()"); page.wait_for_timeout(300)
        s = sheet(page); n = js(page, "()=>document.querySelectorAll('[data-ex2-np]').length")
        check(f"{t} 'placed n/m' tap → Not placed sheet ('Not placed · k of m')", s and s["k"] == "notplaced" and s["t"].startswith("Not placed ·") and ("of %d" % chip["y"]) in s["t"] and n >= 1, [s and s["t"][:60], chip, n])
        shot(page, f"ex2-notplaced-{w}")
        mk = js(page, "()=>[...document.querySelectorAll('[data-ex2-mark]')].map(b=>Math.round(b.getBoundingClientRect().height))")
        check(f"{t} Not placed: Mark placed buttons ≥ 44px; placed rows show ✓", mk and all(x >= 44 for x in mk), mk)
        js(page, "()=>document.querySelector('[data-ex2-mark]').click()"); page.wait_for_timeout(500)
        check(f"{t} Not placed › Mark placed → the normal place flow (sheet closes)", sheet(page) is None, sheet(page))
        js(page, "()=>{ try{ coreSheetClose(); bdPopClose(); }catch(e){} document.querySelectorAll('.ui-sheet-backdrop').forEach(n=>n.remove()); }")
        # The original three-slot limit is retained only on the restored layout.
        js(page, "()=>v491Parking.set('orders.legacy',true)")
        # ---------- Check broker
        js(page, "()=>{ ln4Write(o=>{ o.brokerCheck = {}; }); todayRefresh(true); }"); page.wait_for_timeout(300)
        # make some Ordered / Holding rows exist
        js(page, """()=>{ window.__bd0 = bdItems; const mk = (id, sym, st, acct)=>({id, kind:'core', sym, acct, status:st, ref:{id,ticker:sym,market:'US',lots:st==='hold'?[{n:1,px:100,qty:10}]:[]}, entry:100, sl:90, levels:[{px:100, qty:10}], k:0, nl:1, placed:new Set(st === 'ord' ? [0] : []), firstPlaced:st === 'ord' ? 0 : null, flags:{}, log:[]});
          bdItems = ()=>window.__bd0().concat([mk('fh1', 'GOOG', 'hold', 'main'), mk('fo1', 'TSLA', 'ord', 'main'), mk('fh2', 'IBM', 'hold', (acctList.find(a=>a.id !== 'main') || {id:'main'}).id)]); todayRefresh(true); }"""); page.wait_for_timeout(500)
        tot = js(page, "()=>ex2BcTodo()")
        check(f"{t} Do now already has 3 other items", js(page, "()=>td6bDoNow(td6bItems().filter(x=>!x.key.startsWith('ex2:'))).length") == 3)
        di = js(page, "()=>[...document.querySelectorAll('[data-td6b-di]')].map(e=>e.innerText.replace(/\\s+/g, ' '))")
        check(f"{t} Check broker has a guaranteed Do now slot ('n of m to check') even with 3 more urgent items", tot["t"] >= 2 and len(di) == 3 and any("Check broker" in x for x in di) and any(("%d of %d to check" % (tot["n"], tot["t"])) in x for x in di), [tot, di])
        js(page, "()=>ex2BrokerOpen()"); page.wait_for_timeout(250)
        g = js(page, "()=>[...document.querySelectorAll('[data-ex2-acct]')].map(a=>({acct:a.dataset.ex2Acct, gh:a.querySelector('[data-ex2-gh]').innerText.replace(/\\s+/g, ' '), rows:a.querySelectorAll('[data-ex2-row]').length}))")
        check(f"{t} Check broker: grouped by account · header shows pending count", {x["acct"] for x in g} == {"main","fam"} and all(str(x["rows"])+" pending" in x["gh"] and x["rows"] >= 1 for x in g) and "MAIN" in g[0]["gh"], g)
        ck = js(page, "()=>[...document.querySelectorAll('[data-ex2-ck]')].map(b=>[Math.round(b.getBoundingClientRect().width), Math.round(b.getBoundingClientRect().height)])")
        check(f"{t} ✓ per row is ≥ 44px", ck and all(a >= 44 and h >= 44 for a, h in ck), ck)
        kinds = js(page, "()=>[...document.querySelectorAll('[data-ex2-row]')].map(r=>[!!r.querySelector('[data-ex2-edit]'), !!r.querySelector('[data-ex2-filled]'), !!r.querySelector('[data-ex2-cancel]'), /order/.test(r.querySelector('.t .mut').innerText)])")
        check(f"{t} every row has Edit · Ordered rows also Filled? / Cancel", all(k[0] and (k[1] == k[3]) and (k[2] == k[3]) for k in kinds), kinds)
        shot(page, f"ex2-broker-{w}")
        page.locator('[data-ex2-ck="fh1"]').click(); page.wait_for_timeout(250)
        one = js(page, "()=>({on:document.querySelectorAll('[data-ex2-row][data-ex2-on=\"1\"]').length, bg:getComputedStyle(document.querySelector('[data-ex2-row][data-ex2-on=\"1\"]')).backgroundColor, gh:document.querySelector('[data-ex2-gh]').innerText.replace(/\\s+/g, ' '), rest:document.querySelector('[data-ex2-rest]').innerText})")
        check(f"{t} ✓ turns the holding green and updates pending and All match counts",
              one["on"] == 1 and one["bg"] not in ("rgba(0, 0, 0, 0)", "transparent")
              and f"All match ({tot['orders']})" in one["rest"]
              and f"{g[0]['rows']-1} pending" in one["gh"], one)
        page.locator('[data-ex2-rest]').click()
        check(f"{t} All match clears orders but skips unconfirmed stops in both accounts",
              js(page,"()=>ex2BcTodo().orders") == 0 and js(page,"()=>ex2BcTodo().n")==tot["holdings"]-1
              and not js(page,"()=>!!ln4Cfg().brokerEvidence.fam?.fh2"))
        for key in page.locator('[data-ex2-on="0"] [data-ex2-ck]').evaluate_all("buttons=>buttons.map(b=>b.dataset.ex2Ck)"):
            page.locator(f'[data-ex2-ck="{key}"]').click()
        allok = js(page, "()=>({on:document.querySelectorAll('[data-ex2-row][data-ex2-on=\"1\"]').length, n:document.querySelectorAll('[data-ex2-row]').length, gh:[...document.querySelectorAll('[data-ex2-gh]')].map(x=>x.innerText.replace(/\\s+/g, ' ')), store:ln4Cfg().brokerCheck, today:thaiToday(), dis:document.querySelector('[data-ex2-rest]').disabled})")
        s0 = allok["store"]; a0 = list(s0.keys())[0]
        check(f"{t} Individual checks clear remaining holdings in each account",
              allok["on"] == allok["n"] and all("0 pending" in x for x in allok["gh"]) and allok["dis"], allok)
        check(f"{t} stored as brokerCheck.{{acct}}.{{date}} = {{rowIds, at}}", all(allok["today"] in v and v[allok["today"]]["rowIds"] and v[allok["today"]]["at"] for v in s0.values()), s0)
        close(page); page.wait_for_timeout(200)
        di = js(page, "()=>[...document.querySelectorAll('[data-td6b-di]')].map(e=>e.innerText.replace(/\\s+/g, ' '))")
        check(f"{t} Do now item disappears once every account is checked", not any("Check broker" in x for x in di), di)
        js(page, "()=>ln4Write(o=>{ Object.keys(o.brokerCheck).forEach(a=>{ const d = o.brokerCheck[a]; Object.keys(d).forEach(k=>{ d['2026-10-01'] = d[k]; delete d[k]; }); }); })"); page.wait_for_timeout(300)
        di = js(page, "()=>[...document.querySelectorAll('[data-td6b-di]')].map(e=>e.innerText.replace(/\\s+/g, ' '))")
        check(f"{t} next day: the item re-appears (yesterday's check does not count)", any("Check broker" in x for x in di), di)
        js(page, "()=>{ bdItems = window.__bd0; todayRefresh(true); }")
        # ---------- layout / overflow
        for k in ("broker", "notplaced", "decide"):
            if k == "broker": js(page, "()=>ex2BrokerOpen()")
            elif k == "notplaced": js(page, "()=>ex2NotPlacedOpen()")
            else: js(page, "()=>ex2DecideOpen(td6bItems().find(x=>x.it && x.it.status==='plan').it.id)")
            page.wait_for_timeout(200)
            ov = js(page, "()=>{ const s = document.querySelector('.ex2-sheet .ui-sheet, #bdPop .ui-sheet'); return {sw:s.scrollWidth, cw:s.clientWidth, doc:document.documentElement.scrollWidth <= innerWidth + 1}; }")
            check(f"{t} {k} sheet: no horizontal overflow", ov["sw"] <= ov["cw"] + 1 and ov["doc"], ov)
            close(page)
        check(f"{t} no page errors", not pe, pe[:3])
    finally:
        b.close()


def main():
    with sync_playwright() as pw:
        for w in (1440, 390, 375): run(pw, w)
    bad = [r for r in results if not r[1]]
    print(f"SUMMARY ex2: {len(results)} checks, {len(bad)} failing")
    for r in bad: print("FAIL", r[0])
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
