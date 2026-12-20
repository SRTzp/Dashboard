#!/usr/bin/env python3
"""SX1 — Satellite in 2 stages: bias plan (no prices) → prices at the alert. phaseSX1
Run: python3 tests/run_tests_sx1.py   (SX1_SHOTS=1 writes docs/screenshots/sx1-{stage1,stage2}-{390,1440}.png)"""
import sys, os
import re
from playwright.sync_api import sync_playwright
from re1d_common import js, check, results
import hf5_common as H

SHOT = os.environ.get("SX1_SHOTS"); SHOTS = H.SHOTS


def shot(page, name):
    if SHOT:
        js(page, "()=>{ document.querySelectorAll('.sd-toast').forEach(e=>e.classList.remove('show')); }")
        page.screenshot(path=os.path.join(SHOTS, name + ".png"))


def row(page, sym): return js(page, "(s)=>{ const r = [...document.querySelectorAll('[data-td6b-it]')].find(x=>x.dataset.re2Row === s); const st = r && r.querySelector('[data-ex2-st]'); const a = r && r.querySelector('[data-td6b-act]'); const dir = r && r.querySelector('[data-hf5-dir]'); return r ? {st:st ? st.innerText.trim() : '', l1:r.querySelector('.l1').innerText.replace(/\\s+/g, ' ').trim(), l2:(r.querySelector('[data-td6c-l2]') || r).innerText.replace(/\\s+/g, ' ').trim(), btn:a ? a.innerText.trim() : '', ct:!!r.querySelector('[data-sx1-counter]'), dir:dir ? dir.dataset.vsSide : '', arrow:dir ? dir.innerText.replace(/\\s+/g, ' ').trim() : ''} : null; }", sym)
def sheet(page): return js(page, "()=>{ const s = document.querySelector('[data-ex2-sheet]'); return s ? {k:s.dataset.ex2Sheet, t:s.innerText.replace(/\\s+/g, ' ').trim()} : null; }")
def close_all(page): js(page, "()=>{ try{ SX1 = null; ex2Close(); bdPopClose(); pb2 = null; }catch(e){} document.querySelectorAll('.ui-sheet-backdrop').forEach(n=>n.remove()); const t = document.getElementById('td3Toast'); if(t) t.style.display = 'none'; td3Undo = null; }"); page.wait_for_timeout(100)
def idea(page, id): return js(page, "(id)=>{ const i = sat7dIdea(id); return i ? JSON.parse(JSON.stringify(i)) : null; }", id)
def typ(page, k, v):
    js(page, "([k, v])=>{ const el = document.querySelector('[data-sx1-in=\"'+k+'\"]'); el.value = v; el.dispatchEvent(new Event('input', {bubbles:true})); }", [k, v]); page.wait_for_timeout(120)
def live(page): return js(page, "()=>{ const q = s=>{ const e = document.querySelector(s); return e ? e.innerText.replace(/\\s+/g, ' ').trim() : null; }; const m = document.querySelector('[data-sx1-mark]'); return {tp1:q('[data-sx1-tp1]'), tp2:q('[data-sx1-tp2]'), tps:q('[data-sx1-tps]'), size:q('[data-sx1-size]'), risk:q('[data-sx1-risk]'), reward:q('[data-sx1-reward]'), msg:q('[data-sx1-msg]'), mark:m ? !m.disabled : null, ck:[...document.querySelectorAll('[data-sx1-ck]')].map(b=>b.getAttribute('aria-checked') === 'true')}; }")


def new_plan(page, asset, d=None, zone='', note='', ema=True, st=True):
    """Stage 1 the way the form does: open, optional side, trend, zone / note, Save."""
    js(page, "(a)=>pb2OpenAsset(a)", asset); page.wait_for_timeout(250)
    if d: js(page, "(d)=>pb2Set_dir(d)", d)
    js(page, "([e, s])=>{ pb2.ema = e; pb2.str = s; pb2.acts = s ? ['ema50'] : []; pb2Refresh(); }", [ema, st])   # MP3: Stage 1 = Trend ✓ + a structure action
    js(page, "([z, n])=>{ pb2.zone = z; pb2.note = n; }", [zone, note])
    js(page, "()=>pb2Save(false)"); page.wait_for_timeout(500)
    return js(page, "(a)=>{ const l = (satIdeasList || []).filter(i=>i && i.asset === a && i.sx1).sort((x, y)=>String(y.created_at).localeCompare(String(x.created_at)))[0]; return l ? l.id : null; }", asset)


def run(pw, w):
    t = "[%d]" % w
    b, page, ce, pe = H.start(pw, w, 900 if w > 600 else 844)
    # Restore the original alert sheet for its full compatibility contract.
    js(page, "()=>{ v491Parking.set('orders.legacy',true); todayRefresh(true); }")
    try:
        js(page, "()=>{ const s = document.createElement('style'); s.textContent = '#tabsMain{display:none!important}'; document.head.appendChild(s); window.prompt = (m, d)=>String(d); }")
        js(page, "()=>{ td6PortsWrite(wpWeekKey(), c=>{ c.sat.assets = [{k:'XAUUSD', dir:'up'}, {k:'BTCUSD', dir:'down'}]; c.saved = true; }); todayRefresh(true); }"); page.wait_for_timeout(500)
        # ---------- Stage 1 · form
        js(page, "()=>pb2OpenAsset('XAUUSD')"); page.wait_for_timeout(300)
        f = js(page, "()=>{ const p = document.querySelector('[data-sx1-form]'); if(!p) return null; const bs = [...p.querySelectorAll('[data-pb2-dir]')].map(x=>({d:x.dataset.pb2Dir, on:x.classList.contains('on'), h:Math.round(x.getBoundingClientRect().height), c:getComputedStyle(x.querySelector('b')).color, arrow:x.querySelector('b').innerText})); return {prices:p.querySelectorAll('[data-pb2-in]').length, tp:!!p.querySelector('[data-pb2-in=\"tp\"]'), bs, zone:!!p.querySelector('[data-sx1-zone]'), note:!!p.querySelector('[data-sx1-note]'), save:(p.querySelector('[data-pb2-save]') || {}).innerText, hint:(p.querySelector('[data-sx1-hint]') || {}).innerText || '', trend:!!p.querySelector('[data-pb2-trend]'), over:document.documentElement.scrollWidth > innerWidth}; }")
        check(f"{t} Stage 1 form: no Entry / SL / TP inputs; Zone + Note (optional); button 'Save · wait for pullback alert'", f and f["prices"] == 0 and f["zone"] and f["note"] and f["save"] == "Save · wait for pullback alert" and f["trend"], f)
        check(f"{t} Direction = big Buy ↑ / Sell ↓ control, ≥ 44px, arrows coloured, prefilled Buy from the Weekend focus (XAU ↑)", f and [x["d"] for x in f["bs"]] == ["Buy", "Sell"] and f["bs"][0]["on"] and not f["bs"][1]["on"] and all(x["h"] >= 44 for x in f["bs"]) and f["bs"][0]["c"] != f["bs"][1]["c"] and f["bs"][0]["arrow"] == "↑" and f["bs"][1]["arrow"] == "↓", f)
        check(f"{t} Hint shows the weekend focus; no counter-trend tag while it matches", "Weekend focus" in f["hint"] and "counter-trend" not in f["hint"], f["hint"])
        js(page, "()=>pb2Set_dir('Sell')"); page.wait_for_timeout(120)
        h = js(page, "()=>(document.querySelector('[data-sx1-hint]') || {}).innerText || ''")
        ctc = js(page, "()=>{ const e = document.querySelector('[data-sx1-hint] [data-sx1-counter]'); return e ? getComputedStyle(e).color : ''; }")
        amb = js(page, "()=>{ const d = document.createElement('i'); d.style.color = 'var(--amber)'; document.body.appendChild(d); const c = getComputedStyle(d).color; d.remove(); return c; }")
        check(f"{t} Opposite to the weekend focus → amber 'counter-trend' tag", "counter-trend" in h and ctc == amb, [h, ctc, amb])
        shot(page, f"sx1-stage1-{w}")
        js(page, "()=>pb2Set_dir('Buy')")
        ov = js(page, "()=>{ const b = document.querySelector('#pb2Body'); return {over:document.documentElement.scrollWidth > innerWidth, sw:b.scrollWidth, cw:b.clientWidth}; }")
        check(f"{t} Stage 1 form: no horizontal overflow", not ov["over"] and ov["sw"] <= ov["cw"] + 1, ov)
        close_all(page)
        # ---------- Stage 1 · save
        a = idea(page, new_plan(page, "XAUUSD", None, "2,330 – 2,350", "wait pullback to zone"))
        check(f"{t} Save without prices: plan stored with bias Long (from focus), zone, note, trend, no entry / SL / TP", a and a.get("sx1") and a["bias"] == "Long" and not a.get("entry") and not a.get("sl") and not a.get("tp") and a["sx1_zone"] == "2,330 – 2,350" and a["sx1_note"] == "wait pullback to zone" and a["ema50_ok"] is True and a["structure_ok"] is True and not a.get("sx1_counter"), a)
        r = row(page, "XAU")
        check(f"{t} Planned row: 'XAU ↑ · waiting for alert' + zone; action Alert hit ›; no 'Complete ›' / '+ n d'", r and r["dir"] == "Long" and r["arrow"] == "↑ LONG" and r["st"] == "waiting for alert" and "zone 2,330–2,350" in r["l2"] and r["btn"].startswith("Alert hit") and "Complete" not in r["l1"] and not re.search(r"\+\s*\d+\s*d\b", r["l1"]) and not r["ct"], r)
        iid = a["id"]
        # counter-trend plan (BTC focus ↓, plan Buy)
        c = idea(page, new_plan(page, "BTCUSD", "Buy"))
        rb = row(page, "BTC")
        check(f"{t} Counter-trend plan (BTC focus ↓, saved Buy ↑) keeps the amber tag on the row; a matching plan has none", c and c.get("sx1_counter") is True and rb and rb["ct"] and rb["dir"] == "Long" and rb["arrow"] == "↑ LONG", [c and c.get("sx1_counter"), rb])
        # no 2-day rule
        js(page, "(id)=>{ const i = sat7dIdea(id); i.created_at = '2026-09-20T01:00:00Z'; re1Cache = {}; todayRefresh(true); }", iid); page.wait_for_timeout(300)
        r = row(page, "XAU")
        check(f"{t} Bias plan 'waiting for alert' stays — EX2's 2-day decide does not apply", r["btn"].startswith("Alert hit") and r["st"] == "waiting for alert", r)
        check(f"{t} ex2Decision(bias plan) = null (no 'plan n d')", js(page, "(id)=>ex2Decision(bdById(id))", iid) is None)
        # ---------- Stage 2
        js(page, "(id)=>document.querySelector('[data-td6b-it][data-re2-row=\"XAU\"] [data-td6b-act]').click()", iid); page.wait_for_timeout(500)
        s = sheet(page)
        al = idea(page, iid)
        g = js(page, "()=>({title:(document.querySelector('[data-sx1-title]') || {}).innerText, pill:(document.querySelector('[data-sx1-pill]') || {}).innerText, pillbg:getComputedStyle(document.querySelector('[data-sx1-pill]')).backgroundColor, grey:(document.querySelector('[data-sx1-grey]') || {}).innerText, inputs:[...document.querySelectorAll('[data-sx1-in]')].map(x=>x.dataset.sx1In), tp:document.querySelectorAll('[data-pb2-in]').length})")
        check(f"{t} Alert hit › opens the price sheet (alertAt stored) — header 'XAUUSD · alert hh:mm', direction pill, grey 'MAIN · HTF ✓✓ · zone …'", s and s["k"] == "decide" and al.get("alertAt") and g["title"].startswith("XAUUSD · alert ") and g["pill"] == "Buy ↑" and "HTF ✓✓" in g["grey"] and "zone 2,330–2,350" in g["grey"], [g, s and s["t"][:50]])
        check(f"{t} Only Entry + SL are inputs (TP1 / TP2 calculated)", g["inputs"] == ["entry", "sl"] and g["tp"] == 0, g)
        l = live(page)
        check(f"{t} Before prices: TPs '—', Mark placed disabled", l["tps"].startswith("TP1") and l["tp1"] == "—" and l["tp2"] == "—" and l["mark"] is False, l)
        typ(page, "entry", "2342"); typ(page, "sl", "2334")
        l = live(page)
        check(f"{t} Long Entry 2,342 / SL 2,334 → TP1 2,358 (2R · ½) · TP2 2,366 (3R · ½)", l["tp1"] == "2,358" and l["tp2"] == "2,366" and "TP1 · ½ 2,358 2R" in l["tps"] and "TP2 · ½ 2,366 3R" in l["tps"], l)
        py = js(page, "()=>{ const o = sx1Calc(); return {ok:o.ok, lot:o.lot, h1:o.h1, h2:o.h2, step:rxStepOf({ref:sat7dIdea(SX1.id)}), c:pb2Calc(o.i, o.acc).lot, risk:o.c.risk, c2:o.c.c.v2.actualTHB, tp1:o.i.tp, tp2:o.i.tp2, msg:o.msg}; }")
        check(f"{t} Size = pb2Calc (RK2/HF9 base, rounded down); two halves cover it: h1 = ½ rounded down to the lot step, h2 = the rest", py["ok"] and py["lot"] == py["c"] and abs(py["h1"] + py["h2"] - py["lot"]) < 1e-9 and py["h1"] <= py["lot"] / 2 + 1e-9 and py["h1"] > py["lot"] / 2 - py["step"] - 1e-9 and abs(round(py["h1"] / py["step"]) * py["step"] - py["h1"]) < 1e-9, py)
        check(f"{t} Risk / Reward tiles: risk = −size × 8 pts; reward = ½ at 2R + ½ at 3R (≈ 2.5R)", l["risk"].startswith("−$") and l["reward"].startswith("+$") and "R avg" in js(page, "()=>document.querySelector('[data-sx1-tiles]').innerText") and l["size"].startswith("#"), l)
        rk = js(page, "()=>{ const o = sx1Calc(); const r = o.c.risk; const rew = r * (2 * o.h1 + 3 * o.h2) / o.lot; return {risk:Math.round(r), rew:Math.round(rew), rr:o.M.issues}; }")
        check(f"{t} Risk and Reward numbers shown = the calculation (R:R ≥ 1.5 rule passes: no issue)", l["risk"].replace("−$", "").replace(",", "") == str(rk["risk"]) and l["reward"].replace("+$", "").replace(",", "") == str(rk["rew"]) and not rk["rr"], [l, rk])
        check(f"{t} In Zone auto-ticks (entry 2,342 inside 2,330–2,350); other 3 unticked; still editable", l["ck"] == [True, False, False, False], l["ck"])
        js(page, "()=>document.querySelector('[data-sx1-ck=\"0\"]').click()"); l2 = live(page)
        check(f"{t} In Zone can be unticked by hand (stays off while Entry changes)", l2["ck"][0] is False, l2["ck"])
        js(page, "()=>document.querySelector('[data-sx1-ck=\"0\"]').click()")
        js(page, "()=>{ SX1.ck[0] = null; }"); typ(page, "entry", "2401")
        check(f"{t} Entry outside the zone → In Zone unticked (auto)", live(page)["ck"][0] is False, live(page)["ck"])
        typ(page, "entry", "2342")
        # layout
        lay = js(page, "()=>{ const sh = document.querySelector('.ex2-sheet .ui-sheet'), r = sh.getBoundingClientRect(), ft = document.querySelector('[data-sx1-ft]').getBoundingClientRect(); const btn = [...document.querySelectorAll('.ex2-sheet button')].filter(b=>b.getClientRects().length).map(b=>[b.innerText.trim().slice(0, 14), Math.round(b.getBoundingClientRect().height), Math.round(b.getBoundingClientRect().right)]); const dark = [...document.querySelectorAll('.ex2-sheet button')].filter(b=>b.getClientRects().length && getComputedStyle(b).backgroundColor === 'rgb(23, 25, 30)').length; return {w:Math.round(r.width), h:Math.round(r.height), top:Math.round(r.top), vh:innerHeight, vw:innerWidth, ftBottom:Math.round(ft.bottom), btn, dark, over:document.documentElement.scrollWidth > innerWidth || sh.scrollWidth > sh.clientWidth + 1, ci:[...document.querySelectorAll('.ex2-sheet input')].map(x=>Math.round(x.getBoundingClientRect().height))}; }")
        check(f"{t} Sheet: one dark button, all buttons ≥ 44px and inside the screen, inputs ≥ 44px, no overflow, footer inside the viewport", lay["dark"] == 1 and all(x[1] >= 44 and x[2] <= lay["vw"] for x in lay["btn"]) and all(h >= 44 for h in lay["ci"]) and not lay["over"] and lay["ftBottom"] <= lay["vh"], lay)
        shot(page, f"sx1-stage2-{w}")
        # Later / Skip as EX2
        js(page, "()=>ex2LaterToggle()")
        check(f"{t} Later ▾ offers tomorrow / 3 days / next week (as EX2)", js(page, "()=>[...document.querySelectorAll('[data-ex2-l]')].map(b=>b.innerText.trim())") == ["Tomorrow", "In 3 days", "Next week"])
        js(page, "()=>document.querySelector('[data-ex2-l=\"1\"]').click()"); page.wait_for_timeout(300)
        r = row(page, "XAU")
        check(f"{t} Later hides the decision (sheet closed, row back to waiting)", sheet(page) is None and idea(page, iid)["alertAt"], r)
        js(page, "(id)=>{ ln4Write(o=>{ o.ex2 = o.ex2 || {}; o.ex2.later = {}; }); }", iid); page.wait_for_timeout(400)
        # Skip
        js(page, "(id)=>ex2DecideOpen(id)", iid); page.wait_for_timeout(300)
        check(f"{t} alertAt set + row tap → decide opens the price sheet again", (sheet(page) or {}).get("k") == "decide" and js(page, "()=>!!document.querySelector('[data-sx1-in=\"entry\"]')"), sheet(page))
        js(page, "()=>document.querySelector('[data-ex2-skip]').click()"); page.wait_for_timeout(400)
        al = idea(page, iid)
        check(f"{t} Skip · not a valid setup: logs skip, clears the alert, plan stays 'waiting for alert' (not dropped)", sheet(page) is None and not al.get("alertAt") and al["alertLog"][-1]["action"] == "skip" and row(page, "XAU")["btn"].startswith("Alert hit") and al.get("entry") in (None, 0), al)
        # Mark placed
        close_all(page)
        js(page, "(id)=>{ ex2AlertHit(id); }", iid); page.wait_for_timeout(400)
        typ(page, "entry", "2342"); typ(page, "sl", "2334")
        js(page, "()=>document.querySelector('[data-sx1-ck=\"1\"]').click()")
        # Capture the order and click Undo in one browser task, within the real toast window.
        a, tt, status, closed, pv, rs, tk = js(page, """async id => {
          v491Parking.set('today.positionDetails', true);
          document.querySelector('[data-sx1-mark]').click();
          await new Promise(done => setTimeout(done, 700));
          const it = bdById(id), pos = posView(it), rx = rxSatState(it, pos);
          const order = JSON.parse(JSON.stringify(sat7dIdea(id)));
          const toast = document.getElementById('td3Toast');
          const undo = toast?.querySelector('[data-td3-undo]');
          const undoVisible = !!undo?.getClientRects().length;
          const toastState = toast?.style.display !== 'none' ? {t:toast?.innerText || '', undo:undoVisible} : null;
          const closed = !document.querySelector('[data-ex2-sheet], #bdPop');
          const row = document.querySelector('[data-td6b-it][data-re2-row="XAU"]');
          const summary = row?.querySelector('details[data-v491-park="today.positionDetails"] > summary');
          if (summary?.getClientRects().length) summary.click();
          const ticket = row?.innerText.replace(/\\s+/g, ' ') || '';
          const levels = {
            T:(pos.legs || []).filter(l=>l.out).map(l=>[l.px, l.qty]),
            q:(pos.legs || []).filter(l=>!l.out).map(l=>l.qty)
          };
          const status = it.status;
          if (undoVisible) undo.click();
          return [order, toastState, status, closed, levels, {tp1:rx.tp1, tp2:rx.tp2}, ticket];
        }""", iid)
        check(f"{t} Mark placed (EX2b): one tap → sheet closes, plan Ordered with these prices (Entry 2,342 · SL 2,334 · TP1 2,358 · TP2 2,366) + 5 s Undo", closed and status == "ord" and a["entry"] == 2342 and a["sl"] == 2334 and a["tp"] == 2358 and a["tp2"] == 2366 and tt and tt["undo"], [a.get("entry"), a.get("sl"), a.get("tp"), a.get("tp2"), tt])
        check(f"{t} Setup ticks recorded; snapshot has the entry / SL / TP1", a["sx1_ck"] == [True, True, False, False] and a["ln4"]["snap"]["0"]["entry"] == 2342 and a["ln4"]["snap"]["0"]["sl"] == 2334 and a["ln4"]["snap"]["0"]["tp"] == 2358, [a.get("sx1_ck"), a["ln4"]["snap"]["0"]])
        check(f"{t} Order ticket = two exit orders: TP1 2,358 and TP2 2,366, sizes cover the whole position", len(pv["T"]) == 2 and pv["T"][0][0] == 2358 and pv["T"][1][0] == 2366 and abs(pv["T"][0][1] + pv["T"][1][1] - pv["q"][0]) < 1e-6 and pv["T"][0][1] <= pv["q"][0] / 2 + 1e-9, pv)
        check(f"{t} RX1 knows both targets (TP1 2,358 → Exit 50% sheet prefilled; TP2 2,366 for the rest)", rs["tp1"] == 2358 and rs["tp2"] == 2366, rs)
        check(f"{t} Ordered row Details shows TP1 and TP2", "TP1 2,358" in tk and "TP2 2,366" in tk, tk)
        page.wait_for_timeout(500)
        after_undo = js(page, "(id)=>bdById(id).status", iid)
        check(f"{t} Undo returns the plan to Planned", after_undo == "plan", after_undo)
        close_all(page)
        # ---------- Short
        s2 = idea(page, new_plan(page, "BRENT", "Sell"))
        js(page, "(id)=>ex2AlertHit(id)", s2["id"]); page.wait_for_timeout(300)
        typ(page, "entry", "80"); typ(page, "sl", "82")
        l = live(page)
        check(f"{t} Short Entry 80 / SL 82 → TP1 76 (2R) · TP2 74 (3R)", "76" in l["tp1"].split("2R")[0] and "74" in l["tp2"].split("3R")[0], l)
        pill = js(page, "()=>document.querySelector('[data-sx1-pill]').innerText")
        check(f"{t} Short pill 'Sell ↓' (red)", pill == "Sell ↓" and js(page, "()=>getComputedStyle(document.querySelector('[data-sx1-pill]')).color") == js(page, "()=>{ const d = document.createElement('i'); d.style.color = 'var(--red)'; document.body.appendChild(d); const c = getComputedStyle(d).color; d.remove(); return c; }"), pill)
        typ(page, "sl", "78"); l = live(page)
        check(f"{t} SL on the wrong side → message, Mark placed off", l["msg"] and "SL must be above" in l["msg"] and l["mark"] is False, l)
        close_all(page)
        # ---------- no trend → fix link
        s3 = idea(page, new_plan(page, "S50", "Buy"))
        js(page, "(id)=>{ const i = sat7dIdea(id), p = {ema50_ok:null, structure_ok:null, setup:null}; sat7dWrite('satIdeas', id, p); Object.assign(i, p); re1Cache = {}; todayRefresh(true); }", s3["id"])   # MP3: an older bias plan saved before Stage 1 had the trend / action (cannot be created any more)
        js(page, "(id)=>ex2AlertHit(id)", s3["id"]); page.wait_for_timeout(300)
        typ(page, "entry", "800"); typ(page, "sl", "790"); l = live(page)
        check(f"{t} Trend not set → clear line + Needs setup check ›, Mark placed off", l["msg"] and "Trend not set" in l["msg"] and "Needs setup check" in l["msg"] and l["mark"] is False, l)
        close_all(page)
        # ---------- old plan with prices unchanged
        H.mk(page, "old1", "BTCUSD", "Long", created_at="2026-12-04T01:00:00Z"); page.wait_for_timeout(300)
        r = row(page, "BTC")
        js(page, "()=>pb2OpenEdit('old1')"); page.wait_for_timeout(300)
        ed = js(page, "()=>({sx1:!!document.querySelector('[data-sx1-form]'), prices:document.querySelectorAll('[data-pb2-in]').length})")
        check(f"{t} Existing Sat plan with prices: edit form unchanged (Entry / SL / TP inputs), not a bias plan", ed["prices"] == 3 and not ed["sx1"], ed)
        close_all(page)
        pl = js(page, "()=>{ const i = bdItems().find(x=>x.id === 'old1'); return {sx1b:!!i.sx1b, inc:!!i.inc, pill:bdPill(i).t}; }")
        check(f"{t} …and its row still says Place ›, not 'Alert hit ›'", not pl["sx1b"] and not pl["inc"] and pl["pill"].startswith("Place"), pl)
        js(page, "()=>pb2PlaceOpen('old1')"); page.wait_for_timeout(300)
        check(f"{t} …and the old Place order sheet still opens for it", js(page, "()=>!!document.querySelector('#bdPop [data-pb2-step=\"place\"]')"))
        close_all(page)
        # ---------- Plan board + Today no overflow
        ov = js(page, "()=>document.documentElement.scrollWidth > innerWidth")
        check(f"{t} Today: no horizontal overflow with bias plans", not ov)
        check(f"{t} no page errors", not pe, pe[:3])
    finally:
        b.close()


def main():
    with sync_playwright() as pw:
        for w in (1440, 390, 375): run(pw, w)
    bad = [r for r in results if not r[1]]
    print(f"SUMMARY sx1: {len(results)} checks, {len(bad)} failing")
    for r in bad: print("FAIL", r[0])
    # Exercise V2 with fresh default contexts in the same suite, alongside the restored UI.
    import focus_v2
    v2_status = focus_v2.main()
    sys.exit(1 if bad or v2_status else 0)


if __name__ == "__main__":
    main()
