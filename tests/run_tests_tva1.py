#!/usr/bin/env python3
"""TVA1 — TradingView alerts (Firestore users/{uid}/tvAlerts) → Sat plan 'Alert hit' / Market-line text. phaseTVA1. No layout change.
Run: python3 tests/run_tests_tva1.py   (TVA1_SHOTS=1 writes docs/screenshots/tva1-{matched,unmatched}-{390,1440}.png)"""
import sys, os, json
from playwright.sync_api import sync_playwright
from re1d_common import js, check, results
import hf5_common as H

SHOT = os.environ.get("TVA1_SHOTS"); SHOTS = H.SHOTS
SIG = """()=>{ const m = {}; document.querySelectorAll('#tabToday *').forEach(e=>{ if(e.closest('svg')) return; let p = [], n = e; while(n && n.id !== 'tabToday'){ p.unshift(n.tagName.toLowerCase() + '.' + [...n.classList].filter(c=>!/^h44/.test(c)).sort().join('.')); n = n.parentElement; } const k = p.join('>'); m[k] = (m[k] || 0) + 1; }); return m; }"""
NEWEL = """([before, allowed])=>{ const out = []; const seen = {}; document.querySelectorAll('#tabToday *').forEach(e=>{ if(e.closest('svg')) return; let p = [], n = e; while(n && n.id !== 'tabToday'){ p.unshift(n.tagName.toLowerCase() + '.' + [...n.classList].filter(c=>!/^h44/.test(c)).sort().join('.')); n = n.parentElement; } const k = p.join('>'); seen[k] = (seen[k] || 0) + 1; if(seen[k] > (before[k] || 0) && !allowed.some(s=>e.closest(s))) out.push(k); }); return out; }"""


def shot(page, name):
    if SHOT:
        js(page, "()=>{ document.querySelectorAll('.sd-toast').forEach(e=>e.classList.remove('show')); }")
        page.screenshot(path=os.path.join(SHOTS, name + ".png"))


def alert(page, id, sym, side, price, ago_min, **kw):
    d = {"sym": sym, "side": side, "price": price, "tf": "1H", "raw": "{}"}; d.update(kw)
    js(page, "([id, d, ago])=>{ d.at = new Date(Date.now() - ago * 60000).toISOString(); return firebase.__mockDb.collection('users').doc('testuid').collection('tvAlerts').doc(id).set(d); }", [id, d, ago_min]); page.wait_for_timeout(600)


def wait_for_hit(page, alert_id):
    # The mock write returns before the plan snapshot has necessarily arrived.
    page.wait_for_function("""id => sat7dIdea('s1')?.alertLog?.some(e => e.alertId === id)""",
                           arg=alert_id, timeout=5000)


def row(page):
    return js(page, "()=>{ const r = document.querySelector('[data-td6b-it][data-re2-row=\"XAU\"]'); if(!r) return null; const st = r.querySelector('[data-ex2-st]'); return {st:st ? st.innerText.trim() : '', btn:r.querySelector('[data-td6b-act]').innerText.trim(), l2:r.querySelector('[data-td6c-l2]').innerText.replace(/\\s+/g, ' ')}; }")
def plan(page): return js(page, "()=>{ const i = sat7dIdea('s1'); return {at:i.alertAt || null, log:i.alertLog || [], st:bdById('s1').status}; }")
def mkt(page): return js(page, "()=>{ const l = [...document.querySelectorAll('[data-td6b-mkl],[data-td6d-mp]')].find(e=>e.getClientRects().length); return {txt:l ? l.innerText.replace(/\\s+/g, ' ') : '', btn:[...document.querySelectorAll('[data-tva1-alert]')].filter(b=>b.getClientRects().length).map(b=>b.innerText.trim()), more:[...document.querySelectorAll('[data-tva1-more]')].filter(b=>b.getClientRects().length).map(b=>b.innerText.trim())}; }")
def used(page, id): return js(page, "(id)=>{ const d = firebase.__mockDb.__getDoc(['users','testuid','tvAlerts',id]); return d ? d.usedBy || null : 'missing'; }", id)
def clear(page):
    js(page, "()=>{ const db = firebase.__mockDb.__dump(); Object.keys(db).filter(k=>k.indexOf('tvAlerts') >= 0).forEach(k=>firebase.__mockDb.collection('users').doc('testuid').collection('tvAlerts').doc(k.split('/').pop()).delete()); const i = sat7dIdea('s1'); sat7dWrite('satIdeas', 's1', {alertAt:null, alertLog:[]}); i.alertAt = null; i.alertLog = []; TVA1.list = []; TVA1.busy = {}; re1Cache = {}; todayRefresh(true); }"); page.wait_for_timeout(500)


def run(pw, w):
    t = "[%d]" % w
    b, page, ce, pe = H.start(pw, w, 900 if w > 600 else 844)
    page.evaluate("flags=>{flags.forEach(k=>v491Parking.set(k));todayRefresh(true)}", ['orders.legacy'])
    try:
        js(page, "()=>{ const s = document.createElement('style'); s.textContent = '#tabsMain{display:none!important}'; document.head.appendChild(s); window.prompt = (m, d)=>String(d); localStorage.removeItem('dash.nudgeTest'); }")
        created = js(page, "()=>new Date(Date.now() - 3 * 3600000).toISOString()")
        H.mk(page, "s1", "XAUUSD", "Short", created_at=created); page.wait_for_timeout(400)
        # ---------- symbol normalisation
        n = js(page, "()=>['XAUUSD','XAU','OANDA:XAUUSD','GOLD','BTCUSD','BTCUSDT','BINANCE:BTCUSDT','BTC','BRENT','UKOIL','BR','TVC:UKOIL','S50Z2026','S50!','S50H2027','TFEX:S50Z2026','AAPL',''].map(s=>{ const a = tva1Asset(s); return a ? a.key : null; })")
        check(f"{t} symbols normalise: XAU*/GOLD→XAUUSD · BTC*/BTCUSDT→BTCUSD · BRENT/UKOIL/BR→BRENT · S50*→S50 · others none", n == ["XAUUSD"] * 4 + ["BTCUSD"] * 4 + ["BRENT"] * 4 + ["S50"] * 4 + [None, None], n)
        check(f"{t} sides: long/buy → long · short/sell → short", js(page, "()=>['LONG','buy','Short','sell','x'].map(tva1Side)") == ["long", "long", "short", "short", ""])
        r0 = row(page)
        check(f"{t} before any alert: Sat plan waits ('Alert hit ›')", r0 and r0["btn"].startswith("Alert hit") and plan(page)["at"] is None, r0)
        js(page, "()=>{ try{ au2Sync(); }catch(e){} todayRefresh(true); }"); page.wait_for_timeout(600)
        before = js(page, SIG)
        # ---------- wrong side → no match → Market line item
        alert(page, "a_wrong", "XAUUSD", "long", 2651, 20)
        m = mkt(page); p = plan(page)
        check(f"{t} wrong side (plan Short, alert long): plan untouched", p["at"] is None and not p["log"] and row(page)["btn"].startswith("Alert hit"), [p, row(page)])
        check(f"{t} …alert shows at the end of the Market line: 'XAU alert HH:MM · no plan ›'", len(m["btn"]) == 1 and m["btn"][0].startswith("XAU alert ") and m["btn"][0].endswith(" · no plan ›") and m["txt"].rstrip().endswith("no plan ›") or (m["btn"] and m["btn"][0].endswith("no plan ›")), m)
        check(f"{t} …and is not stamped usedBy", used(page, "a_wrong") is None, used(page, "a_wrong"))
        extra = js(page, NEWEL, [before, ["[data-td6b-market]"]])
        check(f"{t} layout: the only new elements are inside the Market line", extra == [], extra)
        shot(page, f"tva1-unmatched-{w}")
        # ---------- a second loose alert → max 1 + n
        alert(page, "a_btc", "BTCUSDT", "short", 90500, 10)
        m = mkt(page)
        check(f"{t} two loose alerts → one item + '+1', newest first (BTC)", len(m["btn"]) == 1 and m["btn"][0].startswith("BTC alert ") and m["more"] == ["+1"], m)
        # tap → New plan prefilled
        js(page, "()=>[...document.querySelectorAll('[data-tva1-alert]')].find(e=>e.getClientRects().length).click()"); page.wait_for_timeout(400)
        f = js(page, "()=>({open:!!document.getElementById('bdPop'), a:pb2 && pb2.a, dir:pb2 && pb2.dir, entry:pb2 && pb2.entry})")
        check(f"{t} tap › opens New plan prefilled with sym / side / price", f["open"] and f["a"] == "BTCUSD" and f["dir"] == "Sell" and f["entry"] == "90500", f)
        js(page, "()=>{ try{ pb2 = null; bdPopClose(); }catch(e){} document.querySelectorAll('.ui-sheet-backdrop').forEach(n=>n.remove()); }")
        # ---------- >24 h hidden from the Market line · >7 d ignored
        alert(page, "a_old", "BRENT", "long", 80, 26 * 60)
        check(f"{t} alert older than 24 h is hidden from the Market line", "Brent alert" not in mkt(page)["txt"] and len(mkt(page)["btn"]) == 1, mkt(page))
        clear(page)
        alert(page, "a_week", "XAUUSD", "short", 2650, 8 * 24 * 60)
        p = plan(page)
        check(f"{t} alert older than 7 days is ignored (no Alert hit, no Market item)", p["at"] is None and mkt(page)["btn"] == [] and used(page, "a_week") is None, [p, mkt(page)])
        # ---------- matching alert → automatic Alert hit
        clear(page)
        js(page, "()=>{ try{ au2Sync(); }catch(e){} todayRefresh(true); }"); page.wait_for_timeout(600)
        before = js(page, SIG)
        ago = 25
        alert(page, "a_hit", "OANDA:XAUUSD", "short", 2650, ago)
        wait_for_hit(page, "a_hit")
        p = plan(page); r = row(page)
        al = js(page, "()=>sat7dIdea('s1').alertAt")
        at = js(page, "(a)=>tva1Ms({at:a})", al)
        want = js(page, "()=>tva1Ms(TVA1.list.find(x=>x.id==='a_hit'))")
        check(f"{t} matching alert (XAUUSD short = plan XAU Short) → plan 'Alert hit' automatically, alertAt = the ALERT time", p["at"] and at == want and p["log"] and p["log"][-1]["action"] == "hit" and p["log"][-1].get("src") == "tva1" and p["st"] == "plan", [p, want])
        check(f"{t} Planned row: 'alert HH:MM' on line 1 + amber 'decide ›' (same as a manual Alert hit)", r and r["st"].startswith("alert ") and ":" in r["st"] and r["btn"].startswith("decide") and r["l2"].strip() != "", r)
        di = js(page, "()=>[...document.querySelectorAll('[data-td6b-di]')].map(e=>e.innerText.replace(/\\s+/g, ' '))")
        check(f"{t} Do now carries the XAU decide item", any("XAU" in x for x in di), di)
        check(f"{t} the alert is stamped usedBy [plan id]", used(page, "s1") == "missing" and used(page, "a_hit") == ["s1"], used(page, "a_hit"))
        check(f"{t} a matched alert is not shown on the Market line", mkt(page)["btn"] == [], mkt(page))
        extra = js(page, NEWEL, [before, ["[data-td6b-market]", "[data-td6b-it]", "[data-td6b-do]", "[data-td6b-di]", "[data-td6b-card]", ".td6b-card"]])
        # anything outside the Planned row / Do now / Market line must be the SAME state chips a manual Alert hit already produces (placed n/m · limit), nothing TVA1-specific
        clear(page)
        js(page, "()=>{ try{ au2Sync(); }catch(e){} todayRefresh(true); }"); page.wait_for_timeout(600)
        js(page, "()=>{ ex2AlertHit('s1'); ex2Close(); }"); page.wait_for_timeout(600)
        js(page, "()=>{ try{ au2Sync(); }catch(e){} todayRefresh(true); }"); page.wait_for_timeout(500)
        manual = js(page, NEWEL, [before, ["[data-td6b-market]", "[data-td6b-it]", "[data-td6b-do]", "[data-td6b-di]", "[data-td6b-card]", ".td6b-card"]])
        check(f"{t} layout: new elements outside the Planned row / Do now / Market line are exactly those of a manual Alert hit (existing state chips only)", sorted(extra) == sorted(manual), [[x.split('>')[-1] for x in extra if x not in manual], [x.split('>')[-1] for x in manual if x not in extra], len(extra), len(manual)])
        clear(page)
        alert(page, "a_hit", "OANDA:XAUUSD", "short", 2650, ago)
        wait_for_hit(page, "a_hit")
        shot(page, f"tva1-matched-{w}")
        # ---------- duplicate / re-delivery → applied once
        js(page, "()=>{ tva1Apply(); tva1Apply(); }"); alert(page, "a_hit", "OANDA:XAUUSD", "short", 2650, ago, usedBy=["s1"])
        js(page, "()=>{ TVA1.busy = {}; tva1Apply(); }"); page.wait_for_timeout(400)
        check(f"{t} same alert again (re-snapshot / repeat call) → applied once (1 log entry)", len([x for x in plan(page)["log"] if x["action"] == "hit"]) == 1, plan(page))
        js(page, "()=>{ TVA1.busy = {}; TVA1.list.forEach(a=>{ delete a.usedBy; }); tva1Apply(); }"); page.wait_for_timeout(300)
        check(f"{t} usedBy missing (rule not deployed) → the plan's own log still prevents a second hit", len([x for x in plan(page)["log"] if x["action"] == "hit"]) == 1, plan(page))
        first_at = plan(page)["at"]
        alert(page, "a_hit2", "XAUUSD", "short", 2651, 5)
        wait_for_hit(page, "a_hit2")
        p = plan(page)
        check(f"{t} a second alert for an already-alerted plan keeps the first alertAt", p["at"] == first_at, p)
        # ---------- alert BEFORE the plan existed does not hit it
        clear(page)
        alert(page, "a_early", "XAUUSD", "short", 2650, 5 * 60)
        check(f"{t} alert from before the plan was created does not hit it", plan(page)["at"] is None, plan(page))
        # ---------- manual flow still there
        clear(page)
        check(f"{t} manual 'Alert hit ›' and the waiting state stay", row(page)["btn"].startswith("Alert hit"), row(page))
        # ---------- plan created after the alert → matched on the next plan change
        js(page, "()=>{ ng1Close && ng1Close(true); }")
        check(f"{t} no page errors", not pe, pe[:3])
    finally:
        b.close()


def main():
    with sync_playwright() as pw:
        for w in (1440, 390, 375): run(pw, w)
    bad = [r for r in results if not r[1]]
    print(f"SUMMARY tva1: {len(results)} checks, {len(bad)} failing")
    for r in bad: print("FAIL", r[0])
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
