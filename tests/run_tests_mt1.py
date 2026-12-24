#!/usr/bin/env python3
"""MT1 — Momentum exits by R (no TP field) · sell 1/3 at 3R and 5R + raise the stop · Sat TP prefilled 2R.
A  Momentum plan form: grey Exit line, no Target 1 / Sell at T1 by default · '+ add a fixed target' restores the old field · an old plan with a target keeps it
B  Today › Manage: amber '3R reached' row → Sell 1/3 sheet → Journal partial (R on the original stop) + stop to entry + broker reminder · 5R → stop to 3R · rest trails · Short · Thai board lot · stale close · too few shares
C  Satellite plan form: empty TP prefilled with 2R · a typed TP is kept
Run: python3 tests/run_tests_mt1.py   (MT1_SHOTS=1 writes docs/screenshots/mt1-*.png)"""
import lib_phase39 as _P39
if __name__ == "__main__": _P39.TD6B_LEGACY = True   # TD6b: this suite checks the pre-TD6 Daily layout (dev hook dash.td6bLegacy) — see tests/TD6_retired.md
import sys, os, re, json
from playwright.sync_api import sync_playwright
from e2e1_common import *
import e2e1_common as E
import run_tests_e2e1 as R
import hf5_common as H
import re1c_common as C
from re1d_common import check, results, launch

SH = bool(os.environ.get("MT1_SHOTS"))
J = "MT1"
SPY = """()=>{ window.__dlg = []; window.prompt = ()=>{ window.__dlg.push('prompt'); return null; }; window.confirm = ()=>{ window.__dlg.push('confirm'); return false; }; window.alert = ()=>{ window.__dlg.push('alert'); }; }"""


def png(page, name, loc=None):
    if not SH: return
    os.makedirs(E.SHOTS, exist_ok=True)
    js(page, "()=>{ const s=document.createElement('style'); s.id='mtshot'; s.textContent='@media (max-width:600px){#tabsMain{display:none!important}}'; document.head.appendChild(s); }")
    page.wait_for_timeout(250)
    (loc or page).screenshot(path=os.path.join(E.SHOTS, name + ".png"))
    js(page, "()=>{ const s=document.getElementById('mtshot'); if(s) s.remove(); }")


def txt(page, sel): return sel_text(page, sel)


def doc_mt():
    d = C.doc_c()
    m = d["books"]["main"]
    m["trades"] = m["trades"] + [
        C.tr(id="tB", sym="BBB", cur="USD", qty=36, entry=60, sl=55, sl0=55, posGroup="tB", date="2026-09-29"),     # US Momentum 36 @ 60 / 55
        C.tr(id="tT", sym="AOT", cur="THB", qty=900, entry=60, sl=55, sl0=55, posGroup="tT", date="2026-09-29"),    # Thai Momentum 900 @ 60 / 55 (board lot 100)
        C.tr(id="tS", sym="SMALL", cur="USD", qty=2, entry=60, sl=55, sl0=55, posGroup="tS", date="2026-09-29"),    # too small to split
        C.tr(id="tO", sym="OLDD", cur="USD", qty=36, entry=60, sl=55, sl0=55, posGroup="tO", date="2026-09-29"),    # stale close
    ]
    return d


def cards_mt():
    cs = C.cards()
    def hold(sym, tid, mk, qty, px, d):
        return {"acct": "main", "ticker": sym, "market": mk, "strategy": "W", "status": "open", "trade_id": tid, "stopHistory": [], "lots": [{"n": 1, "px": 60, "qty": qty}], "plan": {"entry": 60, "stop": 55}, "px": px, "pxDate": d, "tier": "A"}
    cs["cB"] = hold("BBB", "tB", "US", 36, 75.4, "2026-10-01")
    cs["cT"] = hold("AOT", "tT", "TH", 900, 75.4, "2026-10-01")
    cs["cS"] = hold("SMALL", "tS", "US", 2, 75.4, "2026-10-01")
    cs["cO"] = hold("OLDD", "tO", "US", 36, 75.4, "2026-09-25")
    return cs


def today(page):
    js(page, "()=>{ serverConfirmed = true; stateFromServer = true; re1Cache = {}; re2GrpAll = {enter:true, check:true, manage:true}; switchTab('today'); todayRefresh(true); }"); page.wait_for_timeout(450)


def setpx(page, cid, px, d="2026-10-01"):
    js(page, "([id,px,d])=>{ const c = coreCardsList.find(x=>x.id===id); c.px = px; c.pxDate = d; re1Cache = {}; todayRefresh(true); }", [cid, px, d]); page.wait_for_timeout(300)


def row(page, sym): return page.locator(f'[data-mt1-row="{sym}"]').first


def rtxt(page, sym): return txt(page, f'[data-mt1-row="{sym}"]') or ""


def trade(page, id): return js(page, "(id)=>{ const B=getBook('main'); const t=B.trades.find(x=>x.id===id); const legs=B.trades.filter(x=>x.posGroup===id && x.id!==id); return {qty:t.qty, sl:t.sl, sl0:t.sl0, conf:t.stopConfirmed, legs:legs.map(l=>({qty:l.qty, exit:l.exitPrice, sl:l.sl, sl0:l.sl0, status:l.status}))}; }", id)


# ---------------------------------------------------------------- A
def part_a(pw, w):
    tag = "[A %d]" % w
    b, page, ce, pe = start(pw, w); page.set_default_timeout(6000)
    try:
        js(page, SPY)
        src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "index.html"), encoding="utf-8").read()
        if w == 1440:
            check("A: ONE constant `const MMT_SCALE_OUT = { part:1/3, stopTo:['entry', '3R'] };` next to R_MARKS, commented", src.count("const MMT_SCALE_OUT =") == 1 and "const MMT_SCALE_OUT = { part:1/3, stopTo:['entry', '3R'] };" in src and src.index("const R_MARKS") < src.index("const MMT_SCALE_OUT"))
        opened = R.open_new_plan(page, "S", J)
        opened &= page.locator("[data-mp3-tk]").is_visible()
        opened &= click(page, "#bdPop [data-bd-popx]", "Close Stage 1", J)[0]
        # Exercise the priced form that follows Stage 1 without adding a watchlist prerequisite.
        js(page, "()=>{ setPlanScope('stock'); coreNewOpen(); }")
        page.locator("#cnEntry").wait_for(state="visible")
        page.locator("#cnTicker").fill("BBB"); page.wait_for_timeout(200)
        l0 = txt(page, "[data-mt1-exit]") or ""
        check(f"{tag} form with no levels: grey line 'Exit: sell 1/3 at 3R · 1/3 at 5R · rest trails your stop · + add a fixed target'", opened and l0.startswith("Exit: sell 1/3 at 3R · 1/3 at 5R · rest trails your stop") and "+ add a fixed target" in l0, l0)
        page.locator("#cnEntry").fill("60"); page.locator("#cnStop").fill("55"); page.wait_for_timeout(450)
        l1 = txt(page, "[data-mt1-exit]") or ""
        vis = js(page, "()=>({tp: !!(document.getElementById('cnTp') && document.getElementById('cnTp').getClientRects().length), t1: !!(document.getElementById('cnT1v') && document.getElementById('cnT1v').getClientRects().length), txt: document.querySelector('[data-pv-tgt]').innerText})")
        check(f"{tag} entry 60 / stop 55 → 'Exit: sell 1/3 at 3R 75 · 1/3 at 5R 85 · rest trails your stop · + add a fixed target' · no Target 1 / Sell at T1 field", l1 == "Exit: sell 1/3 at 3R 75 · 1/3 at 5R 85 · rest trails your stop · + add a fixed target" and not vis["tp"] and not vis["t1"] and "Target 1" not in vis["txt"] and "Sell at T1" not in vis["txt"], [l1, vis])
        page.locator("#cnStop").fill("50"); page.wait_for_timeout(350)
        l2 = txt(page, "[data-mt1-exit]") or ""
        check(f"{tag} the line follows the stop: 60 / 50 → '3R 90 · 1/3 at 5R 110'", "3R 90" in l2 and "5R 110" in l2, l2)
        page.locator("#cnStop").fill("55"); page.wait_for_timeout(300)
        if SH: png(page, f"mt1-form-{w}", page.locator("[data-pv-tgt]"))
        ok = click(page, "[data-mt1-add]", "+ add a fixed target", J)[0]
        vis = js(page, "()=>({tp: !!(document.getElementById('cnTp') && document.getElementById('cnTp').getClientRects().length), t1: !!(document.getElementById('cnT1v') && document.getElementById('cnT1v').getClientRects().length), link: !!document.querySelector('[data-mt1-add]')})")
        check(f"{tag} '+ add a fixed target' → the old Target 1 + Sell at T1 fields come back (the link goes away)", ok and vis["tp"] and vis["t1"] and not vis["link"], vis)
        page.locator("#cnTp").fill("90"); page.wait_for_timeout(300)
        check(f"{tag} the old optional target still reads (Target 1 = 90 is read by the plan)", js(page, "()=>pvTgtRead().tp") == 90, js(page, "()=>pvTgtRead()"))
        check(f"{tag} no browser dialogs / console errors", not js(page, "()=>window.__dlg") and not ce and not pe, (ce + pe)[:2])
    finally:
        b.close()


def part_a_old(pw, w):
    tag = "[A-old %d]" % w
    cs = cards_mt(); cs["cB"]["plan"] = {"entry": 60, "stop": 55, "tp": 90, "t1": {"m": "pct", "v": 50}}
    cs["cP2"] = {"acct": "main", "ticker": "OLDP", "market": "US", "strategy": "W", "status": "plan", "plan": {"entry": 60, "stop": 55, "tp": 90, "t1": {"m": "pct", "v": 50}, "ps1": {"rows": [{"px": 60, "qty": 36}]}}}
    b, page, ce, pe = launch(pw, w, 900 if w > 600 else 844, d=doc_mt(), c=cs)
    page.evaluate("flags=>{flags.forEach(k=>v491Parking.set(k));todayRefresh(true)}", ['orders.legacy', 'nav.planTab'])
    try:
        today(page)
        js(page, "()=>{ switchTab('plan'); coreNewOpen('main', {mode:'editw', id:'cP2'}); }"); page.wait_for_timeout(500)
        has = js(page, "()=>!!coreEl('cnTp')")
        if has:
            v = js(page, "()=>({tp: coreEl('cnTp').value, shown: !!coreEl('cnTp').getClientRects().length, link: !!document.querySelector('[data-mt1-add]')})")
            check(f"{tag} an old plan with Target 1 = 90 reopens with the field shown and filled (kept) · no '+ add' link", v["tp"] == "90" and v["shown"] and not v["link"], v)
        else:
            check(f"{tag} the existing plan reopens in its edit form", False)
        check(f"{tag} Target 1 of the saved plan is still stored", js(page, "()=>coreCardsList.find(x=>x.id==='cP2').plan.tp") == 90)
        check(f"{tag} no console errors", not ce and not pe, (ce + pe)[:2])
    finally:
        b.close()


# ---------------------------------------------------------------- C
def part_c(pw, w):
    tag = "[C %d]" % w
    b, page, ce, pe = start(pw, w); page.set_default_timeout(6000)
    try:
        ok = R.open_new_plan(page, "F", J)
        ok &= click(page, "#bdPop [onclick=\"pb2Pick(0)\"]", "pick asset", J)[0]; js(page, "()=>{ pb2.sx1 = false; pb2.manual = false; pb2Render(true); }"); ok &= click(page, "[data-pb2-dir=\"Sell\"]", "Sell", J)[0]
        tp0 = js(page, "()=>document.querySelector('[data-pb2-in=\"tp\"]').value")
        page.locator("[data-pb2-in=\"entry\"]").fill("2643"); page.locator("[data-pb2-in=\"sl\"]").fill("2660"); page.wait_for_timeout(250)
        tp1 = js(page, "()=>document.querySelector('[data-pb2-in=\"tp\"]').value"); note = txt(page, "[data-mt1-satnote]") or ""
        vis = js(page, "()=>{ const n=document.querySelector('[data-mt1-satnote]'); return !n.hidden && n.getClientRects().length>0 && n.scrollWidth <= n.clientWidth + 1; }")
        check(f"{tag} Sat form: TP empty with no levels → stays empty; entry 2643 / SL 2660 → TP prefilled 2R = 2609 with 'prefilled = 2R · edit to your chart level' (not cut)", ok and tp0 == "" and tp1 == "2609" and note == "prefilled = 2R · edit to your chart level" and vis is True, [tp0, tp1, note, vis])
        check(f"{tag} the prefilled TP counts in the form state (pb2.tp = 2609)", js(page, "()=>pb2.tp") == "2609")
        if SH and w == 390: png(page, "mt1-sat-tp")
        page.locator("[data-pb2-in=\"sl\"]").fill("2655"); page.wait_for_timeout(250)
        tp2 = js(page, "()=>document.querySelector('[data-pb2-in=\"tp\"]').value")
        check(f"{tag} changing the SL moves the prefilled 2R with it (2643 / 2655 → 2619)", tp2 == "2619", tp2)
        page.locator("[data-pb2-in=\"tp\"]").fill("2580"); page.wait_for_timeout(200)
        page.locator("[data-pb2-in=\"sl\"]").fill("2660"); page.wait_for_timeout(250)
        tp3 = js(page, "()=>document.querySelector('[data-pb2-in=\"tp\"]').value"); n3 = js(page, "()=>document.querySelector('[data-mt1-satnote]').hidden")
        check(f"{tag} a TP the user typed (2580) is never overwritten when entry / SL change · the 'prefilled' note is gone", tp3 == "2580" and n3 is True, [tp3, n3])
        check(f"{tag} no console errors", not ce and not pe, (ce + pe)[:2])
    finally:
        b.close()


# ---------------------------------------------------------------- B
def part_b(pw, w):
    tag = "[B %d]" % w
    b, page, ce, pe = launch(pw, w, 900 if w > 600 else 844, d=doc_mt(), c=cards_mt())
    page.evaluate("flags=>{flags.forEach(k=>v491Parking.set(k));todayRefresh(true)}", ['orders.legacy', 'nav.planTab'])
    try:
        js(page, INSTALL); js(page, SPY); page.set_default_timeout(6000)
        today(page)
        # --- pure rules (Long + Short) ---
        v = js(page, "()=>({l3: mt1Reached('long', 75, 75), l2: mt1Reached('long', 74.9, 75), s3: mt1Reached('short', 45, 45), s2: mt1Reached('short', 45.1, 45), sm: rxCalc('mmt', 60, 65, 'short').map(m=>m.n+'R '+m.px), st: mt1StopTo('3R', rxCalc('mmt', 60, 65, 'short'), 60), st0: mt1StopTo('entry', [], 60), us:[mt1Part(36,36,'US'), mt1Part(2,2,'US'), mt1Part(100,100,'US'), mt1Part(4,4,'US')], th:[mt1Part(900,900,'TH'), mt1Part(500,500,'TH'), mt1Part(200,200,'TH'), mt1Part(1000,1000,'TH')], dd:[mt1StaleDays('2026-10-01','2026-10-02'), mt1StaleDays('2026-09-25','2026-10-02'), mt1StaleDays('2026-09-29','2026-10-02')]})")
        check(f"{tag} rules: Long reached when close ≥ mark · Short when ≤ · Short marks 3R 45 · 5R 35, stop to 3R = 45 (the first mark) · stop to entry = entry", v["l3"] and not v["l2"] and v["s3"] and not v["s2"] and v["sm"] == ["3R 45", "5R 35"] and v["st"] == 45 and v["st0"] == 60, v)
        check(f"{tag} shares: US round(1/3 × lot) → 36→12 · 100→33 · 4→1 · 2→0 (too few) · Thai rounded DOWN to the 100 board lot → 900→300 · 500→100 · 1000→300 · 200→0", v["us"] == [12, 0, 33, 1] and v["th"] == [300, 100, 0, 300], v)
        check(f"{tag} stale = more than 3 trading days (close 1 Oct vs today 2 Oct → 1 · 25 Sep → 5 · 29 Sep → 3)", v["dd"] == [1, 5, 3], v)
        # --- no mark reached → no Momentum row ---
        setpx(page, "cB", 70)
        check(f"{tag} close 70 (below 3R 75): no Manage row for BBB (nothing to do)", row(page, "BBB").count() == 0)
        # --- 3R reached ---
        setpx(page, "cB", 75.4)
        r = row(page, "BBB"); t = rtxt(page, "BBB")
        amber = js(page, "()=>{ const r=document.querySelector('[data-mt1-row=\"BBB\"]'); return r.classList.contains('rx-am'); }")
        check(f"{tag} close 75.4 ≥ 3R 75: amber row · pill '3R reached' · '#36 · entry 60 · stop 55 · close 75.4 (1 Oct) · +3.1R · +$554' · '⚠ 3R 75 reached · sell 1/3 (#12) and raise the stop to entry 60' · button 'Sell 1/3 ›'",
              amber and "3R reached" in t and "#36 · entry 60 · stop 55 · close 75.4 (1 Oct)" in t and "+3.1R" in t and "+$554" in t and "⚠ 3R 75 reached · sell 1/3 (#12) and raise the stop to entry 60" in t and r.locator('[data-mt1-btn="sell"]').inner_text().strip() == "Sell 1/3 ›", t)
        if SH: png(page, f"mt1-manage-3r-{w}", r)
        # --- the sheet ---
        ok = click(page, r.locator('[data-mt1-btn="sell"]'), "Sell 1/3 ›", J)[0]; page.wait_for_timeout(250)
        sh = js(page, "()=>({q: document.getElementById('mt1Qty').value, px: document.getElementById('mt1Px').value, math: document.getElementById('mt1Math').innerText, chk: document.getElementById('mt1Stop').checked, lab: document.querySelector('[data-mt1-stoprow]').innerText.replace(/\\s+/g,' '), sum: document.getElementById('mt1Sum').innerText.replace(/\\s+/g,' '), title: document.querySelector('.core-sheet .uTitle').innerText, meta: document.querySelector('.core-sheet .uMeta').innerText, foc: document.activeElement && document.activeElement.id})")
        check(f"{tag} Sell 1/3 sheet: shares 12 · price 75.4 · '1/3 of #36 = 12 · keeps #24' · ☑ 'Raise the stop on the rest to entry 60 (no risk left)' · 'Locks in +$185 · rest #24 trails · Risk on the rest: $0 (was $180)'",
              ok and sh["q"] == "12" and sh["px"] == "75.4" and "1/3 of #36 = 12" in sh["math"] and "keeps #24" in sh["math"] and sh["chk"] and "Raise the stop on the rest to entry 60 (no risk left)" in sh["lab"] and "Locks in +$185" in sh["sum"] and "rest #24 trails" in sh["sum"] and "Risk on the rest: $0 (was $180)" in sh["sum"] and sh["title"] == "บันทึกขายบางส่วน" and sh["meta"] == "BBB · Main · Sell 1/3 at 3R", sh)
        if SH and w == 390: png(page, "mt1-sell-third")
        # Esc cancels, nothing recorded
        page.keyboard.press("Escape"); page.wait_for_timeout(250)
        st = trade(page, "tB")
        check(f"{tag} Esc cancels: sheet closed, nothing recorded (no leg, stop still 55)", not js(page, "()=>!!document.querySelector('.core-sheet')") and not st["legs"] and st["sl"] == 55 and st["qty"] == 36, st)
        click(page, row(page, "BBB").locator('[data-mt1-btn="sell"]'), "Sell 1/3 ›", J); page.wait_for_timeout(200)
        page.locator("#mt1Qty").fill("36"); page.wait_for_timeout(150)
        er = js(page, "()=>{ const e=document.getElementById('csErr'); return e.style.display!=='none' ? e.textContent : ''; }"); dis = js(page, "()=>document.getElementById('csSave').disabled")
        check(f"{tag} all the shares → '⚠ … use Close instead', Save off", er.startswith("⚠") and "Close" in er and dis is True, [er, dis])
        page.locator("#mt1Qty").fill("12"); page.wait_for_timeout(150)
        page.keyboard.press("Enter"); page.wait_for_timeout(700)    # Enter = Save
        st = trade(page, "tB"); t = rtxt(page, "BBB")
        leg = st["legs"][0] if st["legs"] else {}
        check(f"{tag} Save (Enter): Journal partial leg 12 @ 75.4 closed on the ORIGINAL stop 55 · open trade #24 · stop = entry 60 (sl0 stays 55)", len(st["legs"]) == 1 and leg["qty"] == 12 and leg["exit"] == 75.4 and leg["sl"] == 55 and leg["status"] == "closed" and st["qty"] == 24 and st["sl"] == 60 and st["sl0"] == 55, st)
        green = js(page, "()=>{ const r=document.querySelector('[data-mt1-row=\"BBB\"]'); return !r.classList.contains('rx-am') && r.querySelector('[data-mt1-pill]').dataset.mt1Pill; }")
        check(f"{tag} row turns green: 'Holding' · '#24 left · 1/3 sold at 75.4 (+$185) · stop 60 (no risk) · next: 5R 85' · 'Move stop ›'", green == "hold" and "#24 left · 1/3 sold at 75.4 (+$185) · stop 60 (no risk) · next: 5R 85" in t and row(page, "BBB").locator('[data-mt1-btn="stop"]').count() == 1, t)
        check(f"{tag} amber reminder 'Move the stop to 60 at your broker · Done ›'", "⚠ Move the stop to 60 at your broker" in t and row(page, "BBB").locator("[data-mt1-done]").count() == 1, t)
        if SH: png(page, f"mt1-manage-after-{w}", row(page, "BBB"))
        j = js(page, "()=>{ switchTab('journal'); try{ renderJournal && renderJournal(); }catch(e){} const r = getBook('main').trades.filter(x=>x.posGroup==='tB' && x.status==='closed'); return r.length; }"); today(page)
        click(page, row(page, "BBB").locator("[data-mt1-done]"), "Done ›", J); page.wait_for_timeout(300)
        check(f"{tag} Done › → the broker reminder is gone (stop marked placed)", "at your broker" not in rtxt(page, "BBB") and trade(page, "tB")["conf"] is True, rtxt(page, "BBB"))
        # --- 5R ---
        setpx(page, "cB", 84)
        check(f"{tag} close 84 (< 5R 85): row stays green, no reminder", "reached" not in rtxt(page, "BBB") and js(page, "()=>document.querySelector('[data-mt1-row=\"BBB\"]').classList.contains('rx-am')") is False, rtxt(page, "BBB"))
        setpx(page, "cB", 85.5)
        t = rtxt(page, "BBB")
        check(f"{tag} close 85.5 ≥ 5R 85: '5R reached' · '⚠ 5R 85 reached · sell 1/3 (#12) and raise the stop to 3R 75' · Sell 1/3 ›", "5R reached" in t and "⚠ 5R 85 reached · sell 1/3 (#12) and raise the stop to 3R 75" in t and row(page, "BBB").locator('[data-mt1-btn="sell"]').count() == 1, t)
        click(page, row(page, "BBB").locator('[data-mt1-btn="sell"]'), "Sell 1/3 ›", J); page.wait_for_timeout(250)
        sm = js(page, "()=>document.getElementById('mt1Sum').innerText.replace(/\\s+/g,' ')"); lab = js(page, "()=>document.querySelector('[data-mt1-stoprow]').innerText.replace(/\\s+/g,' ')"); mth = js(page, "()=>document.getElementById('mt1Math').innerText")
        check(f"{tag} 5R sheet: 12 shares (1/3 of the ORIGINAL #36) · '1/3 of #36 = 12 · keeps #12' · stop to 3R 75 · Locks in +$306", "1/3 of #36 = 12" in mth and "keeps #12" in mth and "3R 75" in lab and "Locks in +$306" in sm, [mth, lab, sm])
        click(page, "[data-mt1-save]", "Save", J); page.wait_for_timeout(700)
        st = trade(page, "tB"); t = rtxt(page, "BBB")
        check(f"{tag} 5R saved: second partial leg 12 @ 85.5 on stop 60 · open #12 · stop 75 · row '#12 left · 2/3 sold (+$491) · stop 75 (no risk) · rest trails' · Move stop ›", len(st["legs"]) == 2 and st["legs"][1]["qty"] == 12 and st["legs"][1]["exit"] == 85.5 and st["legs"][1]["sl"] == 60 and st["qty"] == 12 and st["sl"] == 75 and "#12 left · 2/3 sold (+$491)" in t and "stop 75 (no risk)" in t and "rest trails" in t and "next:" not in t and row(page, "BBB").locator('[data-mt1-btn="stop"]').count() == 1, [st, t])
        click(page, row(page, "BBB").locator('[data-mt1-btn="stop"]'), "Move stop ›", J); page.wait_for_timeout(300)
        check(f"{tag} the rest trails with the existing Move stop sheet", js(page, "()=>!!document.getElementById('csStop')"))
        page.keyboard.press("Escape"); page.wait_for_timeout(200)
        # --- Thai board lot ---
        today(page); setpx(page, "cT", 75.4)
        t = rtxt(page, "AOT")
        check(f"{tag} Thai AOT #900: '⚠ 3R 75 reached · sell 1/3 (#300) …' (board lot of 100, rounded down)", "sell 1/3 (#300)" in t and "#900" in t, t)
        click(page, row(page, "AOT").locator('[data-mt1-btn="sell"]'), "Sell 1/3 ›", J); page.wait_for_timeout(250)
        thsum = js(page, "()=>{ const e=document.getElementById('mt1Sum') || document.querySelector('[data-mt1-sum]'); return e ? e.innerText.replace(/\\s+/g,' ') : (document.getElementById('bdPop')||document.body).innerText; }")
        check(f"{tag} MD1 Thai row + Sell 1/3 sheet show ฿ (never $)", "฿" in t and "$" not in t and "฿" in thsum and "Locks in +฿" in thsum, [t, thsum[-200:]])
        page.locator("#mt1Qty").fill("250"); page.wait_for_timeout(150)
        er = js(page, "()=>{ const e=document.getElementById('csErr'); return e.style.display!=='none' ? e.textContent : ''; }")
        check(f"{tag} Thai sheet refuses 250 shares ('lots of 100')", "100" in er and js(page, "()=>document.getElementById('csSave').disabled") is True, er)
        page.locator("#mt1Qty").fill("300"); page.wait_for_timeout(150)
        click(page, "[data-mt1-save]", "Save", J); page.wait_for_timeout(600)
        st = trade(page, "tT"); t = rtxt(page, "AOT")
        check(f"{tag} Thai saved: leg 300 · open #600 · stop 60 · MD1: Thai money in ฿ (+฿4.6k, not $)", len(st["legs"]) == 1 and st["legs"][0]["qty"] == 300 and st["qty"] == 600 and st["sl"] == 60 and "#600 left" in t and "+฿4.6k" in t and "$" not in t, [st, t])
        # --- too few shares ---
        setpx(page, "cS", 75.4)
        t = rtxt(page, "SMALL")
        check(f"{tag} #2 (too small): 'Too few shares to sell 1/3 — raise the stop only ›' · no Sell 1/3 button", "Too few shares to sell 1/3 — raise the stop only ›" in t and row(page, "SMALL").locator('[data-mt1-btn="sell"]').count() == 0, t)
        click(page, row(page, "SMALL").locator("[data-mt1-stoponly]"), "raise the stop only ›", J); page.wait_for_timeout(250)
        so = js(page, "()=>({title: document.querySelector('.core-sheet .uTitle').innerText, meta: document.querySelector('.core-sheet .uMeta').innerText, qty: !!document.getElementById('mt1Qty'), chk: document.getElementById('mt1Stop').checked})")
        click(page, "[data-mt1-save]", "Save", J); page.wait_for_timeout(500)
        st = trade(page, "tS")
        check(f"{tag} stop-only sheet: no share field · Save raises the stop to entry 60, no leg, qty stays 2", so["title"] == "เลื่อน SL" and so["meta"] == "SMALL · Main · Raise the stop at 3R" and not so["qty"] and so["chk"] and st["sl"] == 60 and not st["legs"] and st["qty"] == 2, [so, st])
        # --- stale close ---
        today(page)
        check(f"{tag} close from 25 Sep (stale, > 3 trading days) past 3R: no reminder, no row", row(page, "OLDD").count() == 0)
        setpx(page, "cB", 85.5, "2026-09-25")
        t = rtxt(page, "BBB"); old = js(page, "()=>{ const o=document.querySelector('[data-mt1-row=\"BBB\"] [data-mt1-old]'); return o ? getComputedStyle(o).color : null; }")
        check(f"{tag} a scaled-out row with a stale close shows its date in amber ('close from 25 Sep') and no 'reached' reminder", "close from 25 Sep" in t and "reached" not in t and old is not None, [t, old])
        check(f"{tag} existing +1.5R Move-stop reminder code untouched (re2StopDue still defined)", js(page, "()=>typeof re2StopDue === 'function'"))
        check(f"{tag} no browser dialogs / console errors", not js(page, "()=>window.__dlg") and not ce and not pe, (ce + pe)[:2])
    finally:
        b.close()


if __name__ == "__main__":
    with sync_playwright() as pw:
        for w in (1440, 390):
            for fn in (part_a, part_a_old, part_c, part_b):
                try: fn(pw, w)
                except Exception as e:
                    check(f"[{fn.__name__} {w}] crashed: {str(e)[:200]}", False, str(e)[:600])
    check("no dead buttons / click-handler errors in the MT1 clicks", not E.DEAD, E.DEAD[:8])
    bad = [r for r in results if not r[1]]
    print(f"SUMMARY mt1: {len(results) - len(bad)}/{len(results)}")
    sys.exit(1 if bad else 0)
