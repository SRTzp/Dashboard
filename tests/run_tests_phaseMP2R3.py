#!/usr/bin/env python3
"""MP2-R3 — 'Max Lev attempts / product / day' (1 · 2 · 3, default 2) in Settings › Momentum risk. phaseMP2R3
(1) the row exists with a 1 · 2 · 3 segmented control + one muted helper line; default 2 (= today's behaviour)
(2) it saves to shared.mp1.levAttempts, the engine reads it (both accounts), a re-fill (reload) shows it; invalid values fall back to 2
(3) on a fixture (XAUUSD stopped out today) the Place sheet block reason follows the setting: N=1 'One setup per product per day' · N=2 after two stop-outs 'Re-entry already used' · N=3 the 3rd attempt is open (re-entry confirm)
(4) layout at 1440 / 390: no horizontal overflow, buttons >= 32px tall, helper text visible
Run: python3 tests/run_tests_phaseMP2R3.py"""
import sys
from playwright.sync_api import sync_playwright
from re1d_common import js, check, results
import hf5_common as H

LOOSE = "()=>{ const S = sh(); S.mp1 = Object.assign({}, S.mp1 || {}, {version:2, byAcct:{main:{risk:0.4, levRisk:0.4, weekPct:5}, fam:{risk:0.3, levRisk:0.3, weekPct:5}}, maxOpen:10, maxLev:10, perDay:10, perWeek:30}); rk1Sync(S); re1Cache = {}; }"
STOP_OUT = "(id)=>{ const i = sat7dIdea(id), a = pb2AcctOf(i), B = getBook(a), t = B.trades.filter(x=>x.id === i.accts[a].trade_id)[0]; t.status = 'closed'; t.exitReason = 'stop'; t.exitPrice = t.sl; t.exitDate = thaiToday(); t.exitTime = new Date().toISOString(); saveBook(a); sat7dWrite('satIdeas', id, {status:'closed'}); re1Cache = {}; render(); }"


def settings(page):
    js(page, "()=>{ switchTab('today'); openSettings(); const s = document.getElementById('ps1Sec'); if(s) s.open = true; try{ mp1FormFill(); }catch(e){} }"); page.wait_for_timeout(500)


def setn(page, n):
    """Set it the way a user does: Settings → tap n → Save."""
    settings(page); page.click('[data-mp2r3-n="%d"]' % n); page.wait_for_timeout(100)
    js(page, "()=>saveSettings()"); page.wait_for_timeout(400)
    js(page, "()=>{ re1Cache = {}; try{ closeSettingsPanel && closeSettingsPanel(); }catch(e){} switchTab('today'); todayRefresh(true); }"); page.wait_for_timeout(300)
    return js(page, "()=>[(mp1Raw() || {}).levAttempts, RiskEngine.mpFor('main').levAttempts]")


def row(page):
    return js(page, """()=>{ const r = document.querySelector('[data-mp1-row="att"]'); if(!r) return null; const b = [...r.querySelectorAll('[data-mp2r3-n]')];
      const h = r.querySelector('.mp2r3-help'), hb = h ? h.getBoundingClientRect() : null;
      return {lab:r.querySelector('.mp1-lab').innerText.trim(), n:b.map(x=>x.innerText.trim()), on:b.filter(x=>x.getAttribute('aria-pressed') === 'true').map(x=>x.innerText.trim()), help:h ? h.innerText.trim() : null,
        helpVis:!!hb && hb.width > 0 && hb.height > 0 && hb.right <= innerWidth, minH:Math.min(...b.map(x=>x.getBoundingClientRect().height)), inView:b.every(x=>x.getBoundingClientRect().right <= innerWidth && x.getBoundingClientRect().left >= 0),
        over:document.documentElement.scrollWidth > innerWidth, val:(document.getElementById('mp1_levAttempts') || {}).value}; }""")


def block(page, id):
    js(page, "(id)=>{ pb2PlaceOpen(id); }", id); page.wait_for_timeout(350)
    r = js(page, "()=>{ const l = document.querySelector('[data-hf3-block]'); return {line:l ? l.innerText.replace(/\\s+/g, ' ').trim() : null, txt:(document.getElementById('bdPop') || document.body).innerText.replace(/\\s+/g, ' ').trim()}; }")
    js(page, "()=>{ try{ bdPopClose(); pb2 = null; }catch(e){} document.querySelectorAll('.ui-sheet-backdrop').forEach(n=>n.remove()); }"); page.wait_for_timeout(120)
    return r


def run(pw, w):
    t = "[%d]" % w
    b, page, ce, pe = H.start(pw, w, 900 if w > 600 else 844)
    try:
        js(page, "()=>{ const s = document.createElement('style'); s.textContent = '#tabsMain{display:none!important}'; document.head.appendChild(s); }")
        js(page, LOOSE)
        # ---------- (1) the row
        settings(page); r = row(page)
        check(f"{t} Settings › Momentum risk has 'Max Lev attempts / product / day' with 1 · 2 · 3 and the muted helper line", r and r["lab"] == "Max Lev attempts / product / day" and r["n"] == ["1", "2", "3"] and r["help"] == "Attempt 2+ only after a stop-out, with the re-entry checklist" and r["helpVis"], r)
        check(f"{t} Default is 2 (today's behaviour): '2' pressed, hidden value 2", r["on"] == ["2"] and r["val"] == "2", r)
        check(f"{t} No overflow · buttons >= 32px · all inside the viewport", not r["over"] and r["minH"] >= 32 - 0.5 and r["inView"], r)
        # ---------- (2) save + reload + engine
        page.click('[data-mp2r3-n="3"]'); page.wait_for_timeout(150)
        r = row(page)
        check(f"{t} Tapping 3 selects it and makes the form dirty (Save enabled)", r["on"] == ["3"] and js(page, "()=>!document.getElementById('setSaveBtn').disabled && mp1FormDirty()"), r)
        js(page, "()=>saveSettings()"); page.wait_for_timeout(400)
        sv = js(page, "()=>({raw:(mp1Raw() || {}).levAttempts, main:RiskEngine.mpFor('main').levAttempts, fam:RiskEngine.mpFor('fam').levAttempts, ver:(mp1Raw() || {}).version, perDay:(mp1Raw() || {}).perDay})")
        check(f"{t} Save writes shared.mp1.levAttempts = 3 and the engine uses it for BOTH accounts; the other values are untouched", sv["raw"] == 3 and sv["main"] == 3 and sv["fam"] == 3 and sv["ver"] == 2 and sv["perDay"] == 10, sv)
        js(page, "()=>{ mp1Snap = null; document.querySelector('[data-mp1-grid]').innerHTML = ''; mp1FormFill(); }"); page.wait_for_timeout(200)
        check(f"{t} Reload (form rebuilt from storage) shows 3", row(page)["on"] == ["3"], row(page))
        inv = js(page, "()=>[7, 0, null, undefined, '3', 2.5].map(v=>RiskEngine.levAttemptsOf(v)).concat([mp1Cfg({version:2}).levAttempts, mp1Cfg({version:2, levAttempts:9}).levAttempts, mp1Cfg(null).levAttempts])")
        check(f"{t} An invalid or missing stored value (7 · 0 · empty · 2.5 · an existing user) is 2; '3' is 3", inv == [2, 2, 2, 2, 3, 2, 2, 2, 2], inv)
        check(f"{t} Back to 2 by tapping 2 + Save", setn(page, 2) == [2, 2])
        # ---------- (3) the block reason on a fixture: XAUUSD stopped out today
        check(f"{t} Setting N=1 (tap + Save)", setn(page, 1) == [1, 1])
        H.mk(page, "x1", "XAUUSD", "Long"); st = H.place(page, "x1"); H.fill(page, "x1")
        check(f"{t} Fixture: first XAUUSD attempt placed and filled", st["placed"], st)
        js(page, STOP_OUT, "x1"); page.wait_for_timeout(300)
        H.mk(page, "x2", "XAUUSD", "Long")
        b1 = block(page, "x2")
        check(f"{t} N=1: the 2nd attempt after a stop-out is blocked — 'One setup per product per day already used'", "One setup per product per day already used" in b1["txt"], b1)
        check(f"{t} Setting N=2", setn(page, 2) == [2, 2]); b2 = block(page, "x2")
        check(f"{t} N=2: the 2nd attempt is not blocked by the attempt rule (re-entry confirm asked instead)", "One setup per product per day" not in b2["txt"] and "Re-entry already used" not in b2["txt"], b2)
        check(f"{t} The Place / Decide text changed with the setting (N=1 vs N=2)", b1["txt"] != b2["txt"], [b1["line"], b2["line"]])
        js(page, "(id)=>{ pb2PlaceOpen(id); }", "x2"); page.wait_for_timeout(350)
        need = js(page, "()=>{ const c = document.querySelector('[data-re1-reentry] input'); const y = document.querySelector('[data-pb2-yes]'); return {box:!!c, off:y ? y.disabled : null}; }")
        check(f"{t} N=2: the re-entry sheet asks for the one-tap checklist confirm and Place is off until it is ticked", need["box"] and need["off"] is True, need)
        js(page, "()=>{ const c = document.querySelector('[data-re1-reentry] input'); c.checked = true; c.dispatchEvent(new Event('change', {bubbles:true})); }"); page.wait_for_timeout(300)
        on = js(page, "()=>{ const y = document.querySelector('[data-pb2-yes]'); return y ? !y.disabled : null; }")
        js(page, "()=>pb2PlaceYes()"); page.wait_for_timeout(500)
        flagged = js(page, "()=>{ const i = sat7dIdea('x2'); return !!(i && i.ln4 && i.ln4.placedAt); }")
        fl = H.fill(page, "x2")
        cur = bool(on and flagged and fl)
        check(f"{t} N=2: ticking the checklist enables Place; the 2nd attempt is placed and filled", cur, [on, flagged, fl])
        if cur:
            js(page, STOP_OUT, "x2"); page.wait_for_timeout(300)
            H.mk(page, "x3", "XAUUSD", "Long")
            b3 = block(page, "x3")
            check(f"{t} N=2 after two stop-outs: the 3rd attempt is blocked — 'Re-entry already used today for this product'", "Re-entry already used today for this product" in b3["txt"], b3)
            check(f"{t} Setting N=3", setn(page, 3) == [3, 3]); b4 = block(page, "x3")
            check(f"{t} N=3 after two stop-outs: the 3rd attempt is not blocked by the attempt rule (changed with the setting)", "Re-entry already used" not in b4["txt"] and "One setup per product per day" not in b4["txt"] and b4["txt"] != b3["txt"], b4)
        else:
            check(f"{t} N=2: the confirmed re-entry places (x2)", False, need)
        # ---------- (4) layout again with the sheet closed
        settings(page); r = row(page)
        check(f"{t} Layout after the fixture run: no overflow, helper visible", r and not r["over"] and r["helpVis"], r)
        check(f"{t} No page errors", not pe, pe[:3] if pe else "")
    finally:
        b.close()


def main():
    with sync_playwright() as pw:
        for w in (1440, 390): run(pw, w)
    bad = [r for r in results if not r[1]]
    print(f"SUMMARY phaseMP2R3: {len(results)} checks, {len(bad)} failing")
    for r in bad: print("FAIL", r[0])
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
