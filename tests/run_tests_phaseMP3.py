#!/usr/bin/env python3
"""MP3 — ONE 2-stage flow for Momentum · Stock and Momentum · Lev, with-trend only (docs/briefs/MP3-brief.md · mockups/mp3-mockup.html). phaseMP3
(1) Stage 1 rules: Trend ✓ + ≥ 1 Structure action = 'Setup OK · full size'; otherwise a red line and Save is off · Gap up on surprise only for stock
(2) no 60 % / MSS / reversal path for a new plan (satCondition = full or blocked; no ln4-cs sheet)
(3) old data: an unplaced partial plan shows 'Needs setup check ›' and nothing is rewritten; a placed trade keeps its stored condition
(4) stock: Stage 1 plan (no prices) → TradingView alert NASDAQ:ANET long → 'Alert hit' → Stage 2 (Entry + SL) → TP1 3R / TP2 4R → size from mpRules → Place order ›
(5) lev: Stage 1 then the unchanged Stage 2 with TP 2R / 3R
(6) Settings › Momentum risk › 'TP (R, ½ each)': applies to NEW Stage 2 only; invalid (TP2 ≤ TP1 or TP1 < 1.5) is refused
(7) an old 1-stage stock plan is still placeable (Place ›)
(8) no horizontal overflow at 1440 / 390
Run: python3 tests/run_tests_phaseMP3.py"""
import sys, os, json
from playwright.sync_api import sync_playwright
from re1d_common import js, check, results
import hf5_common as H


def close_all(page): js(page, "()=>{ try{ SX1 = null; ex2Close(); bdPopClose(); pb2 = null; }catch(e){} document.querySelectorAll('.ui-sheet-backdrop').forEach(n=>n.remove()); const t = document.getElementById('td3Toast'); if(t) t.style.display = 'none'; }")
def idea(page, id): return js(page, "(id)=>{ const i = sat7dIdea(id); return i ? JSON.parse(JSON.stringify(i)) : null; }", id)
def card(page, tk): return js(page, "(t)=>{ const c = (coreCardsList || []).filter(x=>x.ticker === t).sort((a, b)=>String(b.created_at).localeCompare(String(a.created_at)))[0]; return c ? JSON.parse(JSON.stringify(c)) : null; }", tk)
def typ(page, k, v):
    js(page, "([k, v])=>{ const el = document.querySelector('[data-sx1-in=\"'+k+'\"]'); el.value = v; el.dispatchEvent(new Event('input', {bubbles:True})); }".replace("True", "true"), [k, v]); page.wait_for_timeout(120)
def live(page): return js(page, "()=>{ const q = s=>{ const e = document.querySelector(s); return e ? e.innerText.replace(/\\s+/g, ' ').trim() : null; }; const m = document.querySelector('[data-sx1-mark]'); return {tp1:q('[data-sx1-tp1]'), tp2:q('[data-sx1-tp2]'), size:q('[data-sx1-size]'), risk:q('[data-sx1-risk]'), msg:q('[data-sx1-msg]'), setup:q('[data-mp3-setupline]'), mark:m ? !m.disabled : null, markTxt:m ? m.innerText.trim() : null, checks:!!document.querySelector('[data-sx1-checks]'), inputs:[...document.querySelectorAll('[data-sx1-in]')].map(x=>x.dataset.sx1In)}; }")
def form(page): return js(page, "()=>{ const q = s=>{ const e = document.querySelector(s); return e ? e.innerText.replace(/\\s+/g, ' ').trim() : null; }; const sv = document.querySelector('[data-pb2-save]'); return {line:q('[data-mp3-line]'), ok:(document.querySelector('[data-mp3-line]') || {dataset:{}}).dataset.mp3Ok, save:sv ? sv.innerText.trim() : null, saveOff:sv ? sv.disabled : null, acts:[...document.querySelectorAll('[data-mp3-act]')].map(b=>b.dataset.mp3Act), on:[...document.querySelectorAll('[data-mp3-act].on')].map(b=>b.dataset.mp3Act), prices:document.querySelectorAll('[data-pb2-in]').length, over:document.documentElement.scrollWidth > innerWidth, cs:!!document.querySelector('[data-ln4-cs]'), mss:!!document.querySelector('[data-pb2-mss]')}; }")
def row(page, sym): return js(page, "(s)=>{ const r = [...document.querySelectorAll('[data-td6b-it]')].find(x=>x.dataset.re2Row === s); if(!r) return null; const a = r.querySelector('[data-td6b-act]'); return {txt:r.innerText.replace(/\\s+/g, ' ').trim(), btn:a ? a.innerText.trim() : ''}; }", sym)
def act(page, k): js(page, "(k)=>pb2Act(k)", k); page.wait_for_timeout(80)


def run(pw, w):
    t = "[%d]" % w
    b, page, ce, pe = H.start(pw, w, 900 if w > 600 else 844)
    # Restore the original alert sheet for its full compatibility contract.
    js(page, "()=>{ v491Parking.set('orders.legacy',true); todayRefresh(true); }")
    try:
        js(page, "()=>{ const s = document.createElement('style'); s.textContent = '#tabsMain{display:none!important}'; document.head.appendChild(s); window.prompt = (m, d)=>String(d); }")
        js(page, "()=>{ td6PortsWrite(wpWeekKey(), c=>{ c.sat.assets = [{k:'XAUUSD', dir:'up'}, {k:'BTCUSD', dir:'down'}]; c.saved = true; }); todayRefresh(true); }"); page.wait_for_timeout(500)
        js(page, "()=>{ const S = sh(); S.mp1 = {version:2, byAcct:{main:{risk:0.4, levRisk:0.4, weekPct:5}, fam:{risk:0.3, levRisk:0.3, weekPct:5}}, maxOpen:10, maxLev:10, perDay:10, perWeek:30}; rk1Sync(S); re1Cache = {}; }")   # loose MP1 limits (fixture pattern): these tests are about the flow, not the caps
        # ---------- (1) Stage 1 rules · lev
        js(page, "()=>pb2OpenAsset('XAUUSD')"); page.wait_for_timeout(300)
        f = form(page)
        check(f"{t} Lev Stage 1: no prices; 3 actions (no Gap up); starts 'Not a setup · trend must be ✓', Save off", f["prices"] == 0 and f["acts"] == ["ema50", "range", "vp"] and f["line"].startswith("Not a setup · trend must be") and f["saveOff"] is True and f["save"] == "Save · wait for pullback alert", f)
        js(page, "()=>pb2Tg('ema', true)"); page.wait_for_timeout(80); f = form(page)
        check(f"{t} Trend ✓ alone → 'Not a setup · pick at least 1 action', Save off", f["line"] == "Not a setup · pick at least 1 action" and f["saveOff"] is True, f)
        act(page, "range"); f = form(page)
        check(f"{t} Trend ✓ + Break price range → '✓ Setup OK · … full size', Save on", f["line"].startswith("✓ Setup OK") and "Break price range" in f["line"] and f["line"].endswith("full size") and f["saveOff"] is False and f["ok"] == "1", f)
        act(page, "ema50"); act(page, "vp"); f = form(page)
        check(f"{t} Several actions can be ticked (multi-select)", f["on"] == ["ema50", "range", "vp"] and f["line"].startswith("✓ Setup OK"), f)
        js(page, "()=>pb2Tg('ema', false)"); page.wait_for_timeout(80); f = form(page)
        check(f"{t} Trend ✗ with actions → 'Not a setup', Save off (no counter-trend, no MSS question, no 60 % sheet)", f["line"].startswith("Not a setup · trend must be") and f["saveOff"] is True and not f["cs"] and not f["mss"], f)
        js(page, "()=>pb2Tg('ema', true)"); page.wait_for_timeout(80)
        for k in ("ema50", "vp"): act(page, k)
        ov = form(page)
        check(f"{t} Stage 1 sheet: no horizontal overflow", not ov["over"], ov)
        js(page, "()=>{ pb2.zone = '2,330 – 2,350'; }")
        js(page, "()=>pb2Save(false)"); page.wait_for_timeout(500)
        lid = js(page, "()=>{ const l = (satIdeasList || []).filter(i=>i && i.asset === 'XAUUSD' && i.sx1)[0]; return l ? l.id : null; }")
        a = idea(page, lid)
        check(f"{t} Saved: setup {{trend:true, acts:['range']}} + setup_at; ema50_ok = trend · structure_ok = acts>0; no prices", a and a["setup"] == {"trend": True, "acts": ["range"]} and a.get("setup_at") and a["ema50_ok"] is True and a["structure_ok"] is True and not a.get("entry") and a.get("mss") is None, a)
        r = row(page, "XAU")
        check(f"{t} Today row shows the setup tag: 'XAU ↑ · Break range · waiting for alert' + 'Alert hit ›'", r and "Break range" in r["txt"] and "waiting for alert" in r["txt"] and r["btn"].startswith("Alert hit"), r)
        # ---------- (2) engine: no 60 % / MSS / reversal for a new plan
        v = js(page, "()=>[[true, true], [true, false], [false, true], [false, false]].map(p=>{ const x = ln4VerifyOf({ema50_ok:p[0], structure_ok:p[1], mss:true}); return [x.key, x.fac, !!x.ask, !!x.blocked]; })")
        check(f"{t} New plan: ✓✓ = full · every other combination = blocked (no 65 %, no MSS question, MSS answer ignored)", v == [["clear", 1, False, False], ["blocked", 1, False, True], ["blocked", 1, False, True], ["blocked", 1, False, True]], v)
        lg = js(page, "()=>{ const x = ln4VerifyOf({ema50_ok:true, structure_ok:false, mss:true, ln4:{placedAt:'2026-10-01T01:00:00Z'}}); return [x.key, x.fac]; }")
        check(f"{t} A PLACED trade keeps its stored condition and size (counter trend @ MSS 65 %)", lg == ["counter", 0.65], lg)
        check(f"{t} No counter-trend sheet code path for new plans: pb2 form never asks MSS", js(page, "()=>{ const i = {ema50_ok:true, structure_ok:false, mss:null}; return !ln4VerifyOf(i).ask; }"))
        # ---------- (3) old unplaced partial plan
        H.mk(page, "old1", "BTCUSD", "Long", ema50_ok=True, structure_ok=False, mss=True); page.wait_for_timeout(400)
        js(page, "()=>{ re1Cache = {}; todayRefresh(true); try{ bdRender(); }catch(e){} }"); page.wait_for_timeout(400)
        before = idea(page, "old1")
        bt = js(page, "()=>{ const it = bdById('old1'); const p = it ? bdPill(it) : null; return p ? p.t : null; }")
        check(f"{t} Old unplaced plan (EMA ✓ / Structure ✗) shows 'Needs setup check ›' (never deleted)", bt == "Needs setup check ›" and before is not None, bt)
        js(page, "()=>mp3Check('old1')"); page.wait_for_timeout(300)
        f = form(page); ttl = js(page, "()=>(document.querySelector('#pb2Body .pb2-h') || {}).innerText || ''")
        check(f"{t} 'Needs setup check ›' opens the Stage 1 sheet (button 'Save setup'; Trend + actions)", f["acts"] and f["save"] == "Save setup" and "BTC" in ttl, [f, ttl])
        js(page, "()=>{ pb2.ema = true; pb2Act('range'); }"); page.wait_for_timeout(100)   # the old plan already has EMA ✓ (tapping it again would clear it)
        js(page, "()=>pb2Save(false)"); page.wait_for_timeout(500)
        after = idea(page, "old1")
        check(f"{t} Saving the check keeps Entry / SL / TP exactly; adds setup · ema50_ok ✓ · structure_ok ✓; mss cleared", after["entry"] == before["entry"] and after["sl"] == before["sl"] and after["tp"] == before["tp"] and after["setup"]["acts"] == ["range"] and after["structure_ok"] is True and not after.get("sx1"), [before, after])
        js(page, "()=>{ re1Cache = {}; todayRefresh(true); }")
        bt2 = js(page, "()=>{ const p = bdPill(bdById('old1')); return p ? p.t : null; }")
        check(f"{t} After the check the plan is placeable again (no 'Needs setup check')", bt2 and "setup check" not in bt2, bt2)
        close_all(page)
        # ---------- (5) lev Stage 2 · TP 2R / 3R
        js(page, "(id)=>ex2AlertHit(id)", lid); page.wait_for_timeout(400)
        typ(page, "entry", "2342"); typ(page, "sl", "2334"); l = live(page)
        check(f"{t} Lev Stage 2: Entry + SL only; TP1 2,358 (2R) · TP2 2,366 (3R); setup line shown; checks kept", l["inputs"] == ["entry", "sl"] and l["tp1"] == "2,358" and l["tp2"] == "2,366" and l["setup"] and "Break price range" in l["setup"] and l["checks"], l)
        close_all(page)
        # ---------- (6) TP setting
        js(page, "()=>{ switchTab('today'); openSettings(); const s = document.getElementById('ps1Sec'); if(s) s.open = true; try{ mp1FormFill(); }catch(e){} }"); page.wait_for_timeout(600)
        g = js(page, "()=>{ const v = id=>{ const e = document.getElementById(id); return e ? e.value : null; }; return {row:!!document.querySelector('[data-mp1-row=\"tp\"]'), lab:(document.querySelector('[data-mp1-row=\"tp\"] .mp1-lab') || {}).innerText, v:[v('mp1_tpS1'), v('mp1_tpS2'), v('mp1_tpL1'), v('mp1_tpL2')], over:document.documentElement.scrollWidth > innerWidth}; }")
        check(f"{t} Settings › Momentum risk has 'TP (R, ½ each)': Stock 3 / 4 · Lev 2 / 3 by default; no overflow", g["row"] and g["lab"].startswith("TP (R") and g["v"] == ["3", "4", "2", "3"] and not g["over"], g)
        def setv(vals):
            js(page, "(vs)=>{ ['mp1_tpS1','mp1_tpS2','mp1_tpL1','mp1_tpL2'].forEach((id, i)=>{ const e = document.getElementById(id); e.value = vs[i]; e.dispatchEvent(new Event('input', {bubbles:true})); }); }", vals); page.wait_for_timeout(150)
        setv(["3", "3", "2", "3"]); er = js(page, "()=>mp1FormErrs()")
        check(f"{t} TP2 not above TP1 → error line (amber), nothing saved", er.get("mp1_tpS2") and js(page, "()=>{ mp1Save(); const m = mp1Raw(); return !m || !m.tp; }"), er)
        setv(["1", "4", "2", "3"]); er = js(page, "()=>mp1FormErrs()")
        check(f"{t} TP1 below 1.5R → error, nothing saved", er.get("mp1_tpS1") and js(page, "()=>{ mp1Save(); const m = mp1Raw(); return !m || !m.tp; }"), er)
        setv(["3", "4", "2.5", "4"]); er = js(page, "()=>mp1FormErrs()")
        js(page, "()=>saveSettings()"); page.wait_for_timeout(300)
        tp = js(page, "()=>[mp3Tp('stock'), mp3Tp('lev'), (mp1Raw() || {}).tp]")
        check(f"{t} Valid TP values save (shared.mp1.tp) and are read per type: lev 2.5R / 4R", not any(k.startswith("mp1_tp") for k in er) and tp[1] == [2.5, 4] and tp[0] == [3, 4], [er, tp])
        # a NEW lev Stage 2 uses 2.5 / 4; a placed order keeps its saved levels
        js(page, "(id)=>{ ex2Close(); ex2AlertHit(id); }", lid); page.wait_for_timeout(400)
        typ(page, "entry", "2342"); typ(page, "sl", "2334"); l = live(page)
        check(f"{t} New Stage 2 follows the setting: Entry 2,342 / SL 2,334 → TP1 2,362 (2.5R) · TP2 2,374 (4R)", l["tp1"] == "2,362" and l["tp2"] == "2,374", l)
        js(page, "()=>sx1Mark()"); page.wait_for_timeout(500)
        placed = idea(page, lid)
        check(f"{t} Stage 2 writes tp / tp2 + tp_r [2.5, 4]", placed["tp"] == 2362 and placed["tp2"] == 2374 and placed["tp_r"] == [2.5, 4], placed)
        js(page, "()=>{ const o = {stock:[3, 4], lev:[2, 3]}; const S = sh(); S.mp1.tp = o; rk1Sync(S); re1Cache = {}; }"); page.wait_for_timeout(100)
        check(f"{t} Changing the setting later never rewrites the saved plan (tp stays 2,362)", idea(page, lid)["tp"] == 2362 and js(page, "(id)=>satV2Tps(sat7dIdea(id), 'main').r1", lid) == 2.5)
        close_all(page)
        # ---------- (4) stock flow
        js(page, "()=>{ const A = getBook('main'); A.trades = []; saveBook('main'); re1Cache = {}; render(); todayRefresh(true); }"); page.wait_for_timeout(400)   # a clean week: the fixture's open positions would use up the 4 Momentum ideas
        js(page, "()=>{ window.__wlr = wlReady; }")
        js(page, "()=>mp3StockOpen('main')"); page.wait_for_timeout(300)
        f = form(page)
        check(f"{t} Stock Stage 1: 4 actions incl. 'Gap up on surprise'; no prices; Save off until Trend + action + ticker", f["acts"] == ["ema50", "range", "vp", "gap"] and f["prices"] == 0 and f["saveOff"] is True, f)
        js(page, "()=>{ wlReady = ()=>false; pb2.tk = 'zzqq'; pb2Tg('ema', true); pb2Act('ema50'); pb2Act('gap'); }"); page.wait_for_timeout(100)   # this fixture treats every ticker as Watchlist-ready: force 'not ready' for the refusal
        js(page, "()=>pb2Save(false)"); page.wait_for_timeout(300)
        msg = js(page, "()=>(document.querySelector('[data-pb2-err]') || {}).innerText || ''")
        check(f"{t} A ticker that is not Watchlist-ready is refused with the existing reason (nothing saved)", "Watchlist" in msg and card(page, "ZZQQ") is None, msg)
        js(page, "()=>{ wlReady = window.__wlr; pb2.tk = 'anet'; pb2.err = ''; sx1Refresh(); }")
        js(page, "()=>pb2Save(false)"); page.wait_for_timeout(600)
        c = card(page, "ANET")
        check(f"{t} Stock Stage 1 saved as a plan with setup {{trend:true, acts:[ema50, gap]}}, no Entry / SL", c and c["setup"] == {"trend": True, "acts": ["ema50", "gap"]} and c["s1"] is True and c["status"] == "plan" and not (c.get("plan") or {}).get("entry") and c["ema50_ok"] is True and c["structure_ok"] is True and c["bias"] == "Long", c)
        js(page, "()=>{ re1Cache = {}; todayRefresh(true); }"); page.wait_for_timeout(500)
        r = row(page, "ANET")
        check(f"{t} Today row: 'ANET ↑ · Break EMA50 + Gap up · waiting for alert' + 'Alert hit ›' (no 3-day Decide)", r and "Break EMA50 + Gap up" in r["txt"] and "waiting for alert" in r["txt"] and r["btn"].startswith("Alert hit") and ("↑" in r["txt"] or "Long" in r["txt"]), r)
        js(page, "(id)=>{ const c = coreCardsList.find(x=>x.id === id); c.created_at = '2026-01-02T00:00:00Z'; re1Cache = {}; }", c["id"] if c else "")
        check(f"{t} Old Stage 1 stock plan never gets 'Decide' (ex2Decision = null)", js(page, "(id)=>ex2Decision(bdById(id))", c["id"]) is None)
        js(page, "(id)=>{ const c = coreCardsList.find(x=>x.id === id); c.created_at = new Date().toISOString(); }", c["id"])
        # mock TradingView alert: NASDAQ:ANET long
        js(page, "()=>{ return firebase.__mockDb.collection('users').doc('testuid').collection('tvAlerts').doc('mp3a').set({sym:'NASDAQ:anet', side:'long', price:120, tf:'1H', raw:'{}', at:new Date(Date.now() + 5000).toISOString()}); }"); page.wait_for_timeout(900)
        c2 = card(page, "ANET")
        check(f"{t} tvAlerts NASDAQ:anet long matches the stock Stage 1 plan (prefix dropped, any case) → alertAt set", c2 and c2.get("alertAt") and any(x.get("src") == "tva1" for x in c2.get("alertLog", [])), c2 and [c2.get("alertAt"), c2.get("alertLog")])
        js(page, "(id)=>ex2DecideOpen(id)", c["id"]); page.wait_for_timeout(400)
        l = live(page)
        check(f"{t} Alert hit › → Stage 2 sheet: setup line, Entry + SL only, no checks list, button 'Place order ›'", l["inputs"] == ["entry", "sl"] and l["setup"] and "Break EMA50 + Gap up on surprise" in l["setup"] and "full size" in l["setup"] and not l["checks"] and l["markTxt"] == "Place order ›" and l["mark"] is False, l)
        typ(page, "entry", "120"); typ(page, "sl", "116"); l = live(page)
        check(f"{t} Entry 120 / SL 116 → TP1 132 (3R) · TP2 136 (4R)", l["tp1"] == "132" and l["tp2"] == "136", l)
        py = js(page, "()=>{ const o = sx1Calc(); const m = mpRules(o.acc, 'stock'); return {ok:o.ok, lot:o.lot, h1:o.h1, h2:o.h2, risk:o.c && o.c.risk, rp:m.riskPct, msg:o.msg}; }")
        check(f"{t} Size comes from the engine with the shared Momentum risk (mpRules): sheet size/risk = sx1Calc, risk % tile = mpRules.riskPct", py["ok"] and py["lot"] > 0 and abs(py["h1"] + py["h2"] - py["lot"]) < 1e-9 and abs(py["risk"] - py["lot"] * 4) < 1e-6 and ("%g" % py["rp"]) in js(page, "()=>document.querySelector('[data-sx1-size]').closest('.sx1-tile').innerText") and l["mark"] is True, [py, l])
        lay = js(page, "()=>({over:document.documentElement.scrollWidth > innerWidth, btn:[...document.querySelectorAll('.ex2-sheet button')].filter(b=>b.getClientRects().length).every(b=>b.getBoundingClientRect().height >= 44 - 0.5)})")
        check(f"{t} Stage 2 sheet: no overflow, buttons ≥ 44px", not lay["over"] and lay["btn"], lay)
        js(page, "()=>{ window.__w1c = wl1Check; wl1Check = ()=>({ok:true, msg:''}); }")   # the existing Watchlist homework cap is not under test here (the fixture has no thesis for ANET)
        # Place opens asynchronously after the plan write and redraw.
        try:
            js(page, "()=>sx1Mark()")
            page.wait_for_function(
                "id => !!pb2 && pb2.step === 'cplace' && pb2.id === id && !!document.getElementById('bdPop')",
                arg=c["id"], timeout=5000)
        finally:
            js(page, "()=>{ wl1Check = window.__w1c; }")
        c3 = card(page, "ANET"); pl = c3["plan"]
        check(f"{t} Place order › writes the plan (entry 120 · stop 116 · tp 132 · tp2 136 · tp_r [3, 4] · t1 50 %) and opens the existing Place sheet", pl["entry"] == 120 and pl["stop"] == 116 and pl["tp"] == 132 and pl["tp2"] == 136 and pl["tp_r"] == [3, 4] and pl["t1"] == {"m": "pct", "v": 50} and js(page, "()=>!!pb2 && pb2.step === 'cplace' && !!document.getElementById('bdPop')"), [pl])
        close_all(page)
        # ---------- (9) Journal · win rate + Avg R per setup tag and per type
        close_all(page)
        js(page, "(id)=>{ coreBuy1Open(id); }", c["id"]); page.wait_for_timeout(300)
        js(page, "()=>{ const set = (i, v)=>{ const e = document.getElementById(i); e.value = v; e.dispatchEvent(new Event('input', {bubbles:true})); }; set('cbPx', '120'); set('cbQty', '10'); set('cbStop', '116'); coreBuy1Save(); }"); page.wait_for_timeout(500)
        tg = js(page, "()=>{ const t = (getBook('main').trades || []).find(x=>x.sym === 'ANET'); return t ? t.setupTags || null : 'no trade'; }")
        check(f"{t} A stock fill carries the Stage 1 tags onto the trade (Journal keeps them)", tg == ["ema50", "gap"], tg)
        js(page, '''()=>{ window.__jt = [
          {id:'j1', status:'closed', port:'satB', sym:'XAUUSD', bias:'Long', entry:100, qty:1, sl:98, sl0:98, exitPrice:104, exitDate:'2026-09-30', closedAt:'2026-09-30T05:00:00.000Z', mult:1, date:'2026-09-29', cur:'USD', setupTags:['ema50', 'range']},
          {id:'j2', status:'closed', port:'satB', sym:'XAUUSD', bias:'Long', entry:100, qty:1, sl:98, sl0:98, exitPrice:98, exitDate:'2026-09-30', closedAt:'2026-09-30T05:00:00.000Z', mult:1, date:'2026-09-29', cur:'USD', setupTags:['range']},
          {id:'j3', status:'closed', port:'core', sym:'ANET', bias:'Long', entry:100, qty:10, sl:96, sl0:96, exitPrice:108, exitDate:'2026-09-30', closedAt:'2026-09-30T05:00:00.000Z', mult:1, date:'2026-09-29', cur:'USD', setupTags:['ema50', 'gap']}]; }''')
        grp = js(page, "()=>{ const g = {}; jSetupGroups(window.__jt).forEach(x=>{ g[x.label] = [x.n, Math.round(x.winRate), x.avgR === null ? null : Math.round(x.avgR * 100) / 100]; }); return g; }")
        check(f"{t} Journal groups by setup tag (a multi-tag trade counts in each) and by type", grp.get("Break EMA50", [])[:1] == [2] and grp.get("Break price range", [])[:1] == [2] and grp.get("Gap up on surprise", [])[:1] == [1] and grp.get("Type · Lev", [])[:1] == [2] and "Type · Stock" in grp, grp)
        check(f"{t} Win rate / Avg R per tag: range = 1 win + 1 loss → 50 % · EMA50 = lev win (+2R) + stock win → 100 %", grp["Break price range"][1] == 50 and grp["Break EMA50"][1] == 100 and grp["Break price range"][2] is not None, grp)
        js(page, "()=>{ renderJournalSetup(window.__jt); }")
        check(f"{t} The Journal Setup list shows the tag rows", js(page, "()=>!!document.querySelector('[data-setup=\"Break EMA50\"]') && !!document.querySelector('[data-setup=\"Type · Lev\"]')"))
        # ---------- (7) old 1-stage stock plan
        old = js(page, "()=>{ const it = bdItems().find(x=>x.kind === 'core' && x.sym === 'NVDA' && x.status === 'plan'); return it ? {pill:bdPill(it, true).t, sx1b:!!it.sx1b, inc:it.inc} : null; }")
        check(f"{t} Old 1-stage stock plan (NVDA Entry 100) is unchanged: 'Place ›', not a Stage 1 row", old and old["pill"] == "Place ›" and not old["sx1b"], old)
        js(page, "()=>{ wlReady = window.__wlr; }")
        close_all(page)
        check(f"{t} No page errors", not pe, pe[:3] if pe else "")
    finally:
        b.close()


def main():
    with sync_playwright() as pw:
        for w in (1440, 390): run(pw, w)
    bad = [r for r in results if not r[1]]
    print(f"SUMMARY phaseMP3: {len(results)} checks, {len(bad)} failing")
    for r in bad: print("FAIL", r[0])
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
