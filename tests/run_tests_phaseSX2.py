#!/usr/bin/env python3
"""SX2 — Stage 1 plans on the Plan tab ("Waiting for alert · n"), editable and cancellable (docs/briefs/SX2-brief.md). phaseSX2
(1) a lev + a stock Stage 1 plan both appear on Plan under 'Waiting for alert' with account, tags, zone, age; strip shows 'Waiting n'
(2) Edit from Plan and from Today: prefilled sheet; change zone / actions → saved on the same record; Today + Plan show the new values; trend ✗ → Save off; asset / direction changeable (lev)
(3) Cancel: confirm text; status 'cancelled' + cancelled_at (+ reason); gone from Today and Plan; a tvAlerts row does NOT mark it; record kept; counted like an EX2 skip
(4) 'Alert hit ›' still opens Stage 2
(5) 390 + 1440: no overflow; ⋯ tap target >= 44 px
Run: python3 tests/run_tests_phaseSX2.py"""
import sys
from playwright.sync_api import sync_playwright
from re1d_common import js, check, results
import hf5_common as H


def close_all(page): js(page, "()=>{ try{ SX1 = null; ex2Close(); bdPopClose(); pb2 = null; }catch(e){} document.querySelectorAll('.ui-sheet-backdrop').forEach(n=>n.remove()); const t = document.getElementById('td3Toast'); if(t) t.style.display = 'none'; }"); page.wait_for_timeout(100)
def idea(page, id): return js(page, "(id)=>{ const i = sat7dIdea(id); return i ? JSON.parse(JSON.stringify(i)) : null; }", id)
def card(page, id): return js(page, "(id)=>{ const c = (coreCardsRaw || []).find(x=>x.id === id); return c ? JSON.parse(JSON.stringify(c)) : null; }", id)
def wait_rows(page): return js(page, "()=>[...document.querySelectorAll('#bdBoard [data-sx2-row]')].map(r=>({id:r.dataset.sx2Row, kind:r.dataset.sx2Kind, acct:r.dataset.sx2Acct, sec:r.closest('[data-sx2-wait]').dataset.sx2Wait, sym:r.querySelector('[data-sx2-sym]').innerText, dir:r.querySelector('[data-sx2-dir]').innerText, tags:r.querySelector('[data-sx2-tags]').innerText, zone:(r.querySelector('[data-sx2-zone]') || {}).innerText || '', age:r.querySelector('[data-sx2-age]').innerText, type:r.querySelector('[data-sx2-type]').innerText, btns:[...r.querySelectorAll('button')].map(b=>b.innerText.trim())}))")
def today_row(page, sym): return js(page, "(s)=>{ const r = [...document.querySelectorAll('[data-td6b-it]')].find(x=>x.dataset.re2Row === s); return r ? {txt:r.innerText.replace(/\\s+/g, ' ').trim(), more:!!r.querySelector('[data-sx2-more]')} : null; }", sym)
def form(page): return js(page, "()=>{ const f = document.querySelector('[data-sx1-form]'); if(!f) return null; const sv = document.querySelector('[data-pb2-save]'); return {zone:(f.querySelector('[data-sx1-zone]') || {}).value, note:(f.querySelector('[data-sx1-note]') || {}).value, acts:[...f.querySelectorAll('[data-mp3-act].on')].map(b=>b.dataset.mp3Act), tk:(f.querySelector('[data-mp3-tk]') || {}).value, saveOff:sv ? sv.disabled : null, assets:[...f.querySelectorAll('[data-sx2-asset]')].map(b=>b.dataset.sx2Asset), dir:(f.querySelector('[data-pb2-dir].on') || {}).dataset ? f.querySelector('[data-pb2-dir].on').dataset.pb2Dir : null, over:document.documentElement.scrollWidth > innerWidth}; }")


def run(pw, w):
    t = "[%d]" % w
    b, page, ce, pe = H.start(pw, w, 900 if w > 600 else 844)
    # Restore the original alert sheet for its full compatibility contract.
    js(page, "()=>{ v491Parking.set('orders.legacy',true); todayRefresh(true); }")
    try:
        js(page, "()=>{ const s = document.createElement('style'); s.textContent = '#tabsMain{display:none!important}'; document.head.appendChild(s); window.prompt = (m, d)=>String(d); }")
        js(page, "()=>{ td6PortsWrite(wpWeekKey(), c=>{ c.sat.assets = [{k:'XAUUSD', dir:'up'}, {k:'BTCUSD', dir:'down'}]; c.saved = true; }); todayRefresh(true); }"); page.wait_for_timeout(500)
        js(page, "()=>{ const S = sh(); S.mp1 = {byAcct:{main:{risk:0.4, weekPct:5}, fam:{risk:0.3, weekPct:5}}, maxOpen:10, maxLev:10, perDay:10, perWeek:30}; rk1Sync(S); re1Cache = {}; }")
        js(page, "()=>{ const A = getBook('main'); A.trades = []; saveBook('main'); re1Cache = {}; render(); todayRefresh(true); }"); page.wait_for_timeout(400)
        # ---------- fixtures: one lev + one stock Stage 1 plan (through the real sheets)
        js(page, "()=>pb2OpenAsset('XAUUSD')"); page.wait_for_timeout(300)
        js(page, "()=>{ pb2.ema = true; pb2.acts = ['ema50', 'range']; pb2.zone = '2,330 – 2,350'; pb2.note = 'wait'; pb2Refresh(); pb2Save(false); }"); page.wait_for_timeout(500)
        lid = js(page, "()=>{ const l = (satIdeasList || []).filter(i=>i && i.asset === 'XAUUSD' && i.sx1)[0]; return l ? l.id : null; }")
        js(page, "()=>{ window.__wlr = wlReady; }")
        js(page, "()=>mp3StockOpen('main')"); page.wait_for_timeout(300)
        js(page, "()=>{ pb2.tk = 'anet'; pb2.ema = true; pb2.acts = ['ema50']; pb2.zone = '120 – 125'; pb2Refresh(); pb2Save(false); }"); page.wait_for_timeout(600)
        sid = js(page, "()=>{ const c = (coreCardsList || []).filter(x=>x.ticker === 'ANET' && x.s1)[0]; return c ? c.id : null; }")
        check(f"{t} fixtures exist (lev + stock Stage 1)", bool(lid) and bool(sid), [lid, sid])
        js(page, "()=>{ re1Cache = {}; switchTab('plan'); bdSetSeg('setup'); bdRender(); }"); page.wait_for_timeout(500)
        # ---------- (1) Plan lists them
        default = js(page, "()=>[...document.querySelectorAll('#bdBoard [data-sx2-row]')].every(r=>r.checkVisibility() && r.querySelector('[data-sx2-hit]').innerText.trim()==='In Zone' && r.querySelector('[data-sx2-zone]').checkVisibility() && !r.querySelector('[data-sx2-tags]').checkVisibility())")
        check(f"{t} default compact setup shows zone and In Zone, with extra context parked", default)
        js(page, "()=>{v491Parking.set('plan.setupContext',true);v491Parking.set('plan.riskDetails',true)}")
        R = wait_rows(page); by = {r["id"]: r for r in R}
        check(f"{t} Plan › 'Waiting for alert' lists both Stage 1 plans", set(by) == {lid, sid}, R)
        hd = js(page, "()=>[...document.querySelectorAll('#bdBoard .sx2-h')].map(x=>x.innerText.trim())")
        check(f"{t} Section title 'Waiting for alert · n'", hd and all(h.startswith("Waiting for alert · ") for h in hd) and sum(int(h.split("· ")[1]) for h in hd) == 2, hd)
        l, s = by.get(lid, {}), by.get(sid, {})
        check(f"{t} Lev row: LEV · XAU ↑ · tags · zone · age", l.get("type") == "LEV" and l.get("dir") == "↑" and "XAU" in l.get("sym", "") and l.get("tags") == "Break EMA50 + Break range" and "2,330" in l.get("zone", "") and l.get("age", "").endswith(" d"), l)
        check(f"{t} Stock row: STOCK · ANET ↑ · tags · zone · age", s.get("type") == "STOCK" and s.get("dir") == "↑" and s.get("sym") == "ANET" and s.get("tags") == "Break EMA50" and "120" in s.get("zone", "") and s.get("age", "").endswith(" d"), s)
        check(f"{t} Rows sit in the right account section", l.get("sec") == "main" and s.get("sec") == "main", [l.get("sec"), s.get("sec")])
        check(f"{t} Actions: Alert hit › · Edit · ⋯", l.get("btns") == ["In Zone", "Edit", "⋯"], l.get("btns"))
        sm = js(page, "()=>(document.querySelector('#bdBoard [data-sx2-wn]') || {}).textContent || ''")
        check(f"{t} Plan summary shows 'Waiting n' next to the planned count", sm == "2" and "waiting for alert" in js(page, "()=>document.querySelector('#bdBoard [data-bd-sum]').textContent"), sm)
        check(f"{t} Stage 1 plans are in the visible block, not inside the collapsed 'need entry or stop' group", js(page, "()=>!document.querySelector('#bdBoard [data-bd-wait] [data-bd-card]') || ![...document.querySelectorAll('#bdBoard [data-bd-wait] [data-bd-card]')].some(c=>/XAU|ANET/.test(c.innerText))"))
        geo = js(page, "()=>{ const out = []; document.querySelectorAll('#bdBoard .sx2-more').forEach(b=>{ const r = b.getBoundingClientRect(); out.push([Math.round(r.width), Math.round(r.height)]); }); return {out, over:document.documentElement.scrollWidth > innerWidth, rowOver:[...document.querySelectorAll('#bdBoard .sx2-r')].some(r=>r.scrollWidth > r.clientWidth + 1)}; }")
        check(f"{t} Plan rows: ⋯ tap target >= 44 px, no overflow", geo["out"] and all(a >= 44 and h >= 44 for a, h in geo["out"]) and not geo["over"] and not geo["rowOver"], geo)
        # ---------- (2) Edit from Plan (lev)
        js(page, "(id)=>sx2Edit(id)", lid); page.wait_for_timeout(300)
        f = form(page)
        check(f"{t} Edit (lev) opens the Stage 1 sheet prefilled: zone, note, actions, direction, asset choice", f and f["zone"] == "2,330 – 2,350" and f["note"] == "wait" and f["acts"] == ["ema50", "range"] and f["dir"] == "Buy" and "XAUUSD" in f["assets"], f)
        js(page, "()=>pb2Tg('ema', false)"); page.wait_for_timeout(80)
        check(f"{t} Trend ✗ → Save disabled", form(page)["saveOff"] is True)
        js(page, "()=>{ pb2Tg('ema', true); pb2Act('vp'); pb2Act('ema50'); pb2.zone = '2,300 – 2,320'; pb2Set_dir('Sell'); pb2Refresh(); }"); page.wait_for_timeout(100)
        check(f"{t} Trend ✓ + action → Save enabled", form(page)["saveOff"] is False)
        js(page, "()=>pb2Save(false)"); page.wait_for_timeout(600)
        a = idea(page, lid)
        check(f"{t} Saved on the same record: zone, tags, direction", a and a["id"] == lid and a["sx1_zone"] == "2,300 – 2,320" and a["setup"]["acts"] == ["range", "vp"] and a["bias"] == "Short" and a.get("sx1") is True, a and [a.get("sx1_zone"), a.get("setup"), a.get("bias")])
        js(page, "()=>{ re1Cache = {}; bdRender(); todayRefresh(true); }"); page.wait_for_timeout(500)
        l = {r["id"]: r for r in wait_rows(page)}.get(lid, {})
        check(f"{t} Plan shows the new values (↓ · Break range + Break VP · zone 2,300)", l.get("dir") == "↓" and l.get("tags") == "Break range + Break VP" and "2,300" in l.get("zone", ""), l)
        r = today_row(page, "XAU")
        check(f"{t} Today shows the new values + ⋯", r and "Break range + Break VP" in r["txt"] and "2,300" in r["txt"] and r["more"], r)
        # ---------- (2b) asset change (lev)
        js(page, "(id)=>sx2Edit(id)", lid); page.wait_for_timeout(300)
        js(page, "()=>sx2SetAsset('BTCUSD')"); page.wait_for_timeout(200)
        f = form(page); check(f"{t} Edit keeps the form after changing the asset (BTC)", f and f["acts"] == ["range", "vp"] and f["saveOff"] is False, f)
        js(page, "()=>pb2Save(false)"); page.wait_for_timeout(600)
        a = idea(page, lid); check(f"{t} Asset change is written to the same record", a and a["asset"] == "BTCUSD", a and a.get("asset"))
        js(page, "(id)=>{ sat7dWrite('satIdeas', id, {asset:'XAUUSD', bias:'Long'}); const i = sat7dIdea(id); i.asset = 'XAUUSD'; i.bias = 'Long'; re1Cache = {}; todayRefresh(true); }", lid); page.wait_for_timeout(300)
        # ---------- (2c) Edit from Today (stock): body tap
        js(page, "()=>{ switchTab('today'); todayRefresh(true); }"); page.wait_for_timeout(500)
        ok = js(page, "()=>{ const r = [...document.querySelectorAll('[data-td6b-it], [data-td6d-sr]')].filter(x=>x.offsetParent !== null).find(x=>/ANET/.test(x.innerText)); if(!r) return false; r.click(); return true; }"); page.wait_for_timeout(350)
        f = form(page)
        check(f"{t} Tap the Today row body → Edit sheet (stock) prefilled", ok and f and f["tk"] == "ANET" and f["zone"] == "120 – 125" and f["acts"] == ["ema50"], [ok, f])
        js(page, "()=>{ pb2Act('range'); pb2.zone = '118 – 122'; pb2Refresh(); pb2Save(false); }"); page.wait_for_timeout(600)
        c = card(page, sid)
        check(f"{t} Stock edit saved on the same card (id kept, one card)", c and c["setup"]["acts"] == ["ema50", "range"] and c["sx1_zone"] == "118 – 122" and js(page, "()=>(coreCardsRaw || []).filter(x=>x.ticker === 'ANET').length") == 1, c and [c["setup"], c["sx1_zone"]])
        js(page, "()=>{ re1Cache = {}; switchTab('plan'); bdSetSeg('setup'); bdRender(); }"); page.wait_for_timeout(400)
        s = {r["id"]: r for r in wait_rows(page)}.get(sid, {})
        check(f"{t} Plan shows the stock's new tags + zone", s.get("tags") == "Break EMA50 + Break range" and "118" in s.get("zone", ""), s)
        # ---------- (4) Alert hit › still opens Stage 2
        js(page, "()=>{ switchTab('plan'); bdSetSeg('setup'); bdRender(); }"); page.wait_for_timeout(400)
        page.locator(f'[data-sx2-row="{lid}"] [data-sx2-hit]').click(); page.wait_for_timeout(500)
        st2 = js(page, "()=>!!document.querySelector('[data-sx1-form], [data-sx1-in]') || !!document.querySelector('[data-ex2-sheet]') || !!document.getElementById('bdPop')")
        check(f"{t} 'Alert hit ›' still opens the Stage 2 sheet", st2)
        close_all(page)
        js(page, "()=>{switchTab('today');todayRefresh(true)}")
        js(page, "(id)=>{ sat7dWrite('satIdeas', id, {alertAt:null, alertLog:[]}); const i = sat7dIdea(id); i.alertAt = null; i.alertLog = []; re1Cache = {}; todayRefresh(true); }", lid); page.wait_for_timeout(300)
        # ---------- iPhone short rows / desktop rows: ⋯ + body tap on Today
        geo = js(page, "()=>{ const rows = [...document.querySelectorAll('[data-td6b-it], [data-td6d-sr]')].filter(x=>x.offsetParent !== null && x.querySelector('[data-sx2-more]')); return {n:rows.length, more:rows.map(r=>{ const b = r.querySelector('[data-sx2-more]').getBoundingClientRect(); return [Math.round(b.width), Math.round(b.height)]; }), over:document.documentElement.scrollWidth > innerWidth, rowOver:rows.some(r=>r.scrollWidth > r.clientWidth + 1), btnOn:rows.every(r=>r.getBoundingClientRect().right <= innerWidth + 1)}; }")
        check(f"{t} Today Stage 1 rows have ⋯ >= 44 px and no overflow", geo["n"] >= 2 and all(a >= 44 and h >= 44 for a, h in geo["more"]) and not geo["over"] and not geo["rowOver"] and geo["btnOn"], geo)
        # ---------- (3) Cancel
        js(page, "()=>{ const b = [...document.querySelectorAll('[data-td6b-it] [data-sx2-more], [data-td6d-sr] [data-sx2-more]')].find(x=>x.offsetParent !== null && /XAU/.test(x.closest('[data-td6b-it], [data-td6d-sr]').innerText)); b.click(); }"); page.wait_for_timeout(300)
        mn = js(page, "()=>{ const m = document.querySelector('[data-sx2-menu]'); return m ? [...m.querySelectorAll('button')].map(x=>x.innerText.trim()) : null; }")
        check(f"{t} Today ⋯ menu = Edit · Cancel plan…", mn and mn[0] == "Edit" and mn[1].startswith("Cancel"), mn)
        js(page, "()=>document.querySelector('[data-sx2-m-cancel]').click()"); page.wait_for_timeout(250)
        q = js(page, "()=>(document.querySelector('[data-sx2-q]') || {}).innerText")
        check(f"{t} Confirm text: 'Cancel XAU ↑ plan? · Main It will stop waiting for alerts.'", q == "Cancel XAU ↑ plan? · Main It will stop waiting for alerts.", q)
        js(page, "()=>{ document.querySelector('[data-sx2-why=\"invalid\"]').click(); document.querySelector('[data-sx2-cancel-ok]').click(); }"); page.wait_for_timeout(600)
        a = idea(page, lid)
        check(f"{t} Record kept: status 'cancelled' + cancelled_at + reason", a and a["status"] == "cancelled" and a.get("cancelled_at") and a.get("cancel_reason") == "invalid" and a["asset"] == "XAUUSD", a and [a.get("status"), a.get("cancelled_at"), a.get("cancel_reason")])
        check(f"{t} Counted like an EX2 skip (alertLog action 'skip')", a and any(x.get("action") == "skip" for x in a.get("alertLog", [])))
        js(page, "()=>{ re1Cache = {}; todayRefresh(true); bdRender(); }"); page.wait_for_timeout(500)
        check(f"{t} Gone from Today", today_row(page, "XAU") is None, today_row(page, "XAU"))
        js(page, "()=>{ switchTab('plan'); bdRender(); }"); page.wait_for_timeout(300)
        check(f"{t} Gone from Plan (stock plan stays)", [r["id"] for r in wait_rows(page)] == [sid], wait_rows(page))
        js(page, "()=>{ return firebase.__mockDb.collection('users').doc('testuid').collection('tvAlerts').doc('sx2a').set({sym:'XAUUSD', side:'long', price:2300, tf:'1H', raw:'{}', at:new Date(Date.now() + 5000).toISOString()}); }"); page.wait_for_timeout(900)
        a = idea(page, lid)
        check(f"{t} A tvAlerts row for XAU does NOT mark the cancelled plan", a and not a.get("alertAt"), a and a.get("alertAt"))
        # cancel the stock plan (reason: none) from Plan
        js(page, "(id)=>sx2CancelAsk(id)", sid); page.wait_for_timeout(200)
        js(page, "(id)=>sx2CancelDo(id)", sid); page.wait_for_timeout(600)
        c = card(page, sid)
        check(f"{t} Stock plan cancelled: record kept (status cancelled, cancelled_at), gone from lists", c and c["status"] == "cancelled" and c.get("cancelled_at") and not js(page, "(id)=>!!(coreCardsList || []).find(x=>x.id === id)", sid) and not wait_rows(page), c and c.get("status"))
        js(page, "()=>{ wlReady = window.__wlr; }")
        close_all(page)
        check(f"{t} No page errors", not pe, pe[:3] if pe else "")
    finally:
        b.close()


def main():
    with sync_playwright() as pw:
        for w in (1440, 390): run(pw, w)
    bad = [r for r in results if not r[1]]
    print(f"SUMMARY phaseSX2: {len(results)} checks, {len(bad)} failing")
    for r in bad: print("FAIL", r[0])
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
