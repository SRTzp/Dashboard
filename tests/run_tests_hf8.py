#!/usr/bin/env python3
"""HF8 — a Sat plan whose trade is already in the Journal never comes back as 'Ordered · Filled' after a reload · a second Filled never makes a second trade.
Run: python3 tests/run_tests_hf8.py   (HF8_SHOTS=1 also writes tests/screenshots/hf8-*.png)"""
import json, os, sys
from playwright.sync_api import sync_playwright
import net_stub
from re1d_common import js, check, results
import lib_phase39 as P39
import run_tests_lrf as LF
import hf5_common as C5
import e2e1_common as E2

HERE = os.path.dirname(os.path.abspath(__file__))
SHOTS = os.path.join(HERE, "screenshots")
SH = bool(os.environ.get("HF8_SHOTS"))

ORD = "()=>({seg: (document.querySelector('[data-bd-segbtn=\"ord\"] b')||{}).textContent||'0', items: bdItems().filter(x=>x.status==='ord').map(x=>x.sym + (x.kind==='sat' ? ' (sat)' : '')), check: [...document.querySelectorAll('[data-re2-grp=\"check\"]')].map(r=>r.innerText.replace(/\\s+/g,' ')), txt: document.body.innerText.includes('Waiting at the broker')})"
TRADES = "()=>{ const o = {}; acctList.forEach(a=>{ o[a.id] = getBook(a.id).trades.filter(t=>t.sym==='BTCUSD').map(t=>t.id + ':' + t.status); }); return o; }"
IDEA = "(id)=>{ const i = sat7dIdea(id); return i ? {placedAt: (i.ln4||{}).placedAt || null, snap: !!(i.ln4||{}).snap, accts: i.accts} : null; }"


def build(pw):
    """real flow: BTC Sat Short on Main → Place order → Filled → closed at the stop. Returns the persisted Firestore dump."""
    b, page, ce, pe = C5.start(pw)
    page.evaluate("flags=>{flags.forEach(k=>v491Parking.set(k));todayRefresh(true)}", ['orders.legacy', 'nav.planTab'])
    try:
        js(page, E2.INSTALL)
        C5.mk(page, "hf8a", "BTCUSD", "Short")
        st = C5.place(page, "hf8a")
        check("[build] order placed", st.get("placed"), st)
        t = C5.fill(page, "hf8a")
        check("[build] Filled → trade open", t and t["status"] == "open", t)
        r = js(page, IDEA, "hf8a")
        check("[fill] the order flag + snapshot are cleared when the fill is recorded", r and r["placedAt"] is None and not r["snap"], r)
        check("[fill] the slot carries the trade link", any(v.get("trade_id") for v in (r["accts"] or {}).values()), r)
        ok = E2.close_ui(page, "BTC", 91500, "hf8")
        tr = js(page, TRADES)
        check("[build] trade closed at the stop", any(x.endswith(":closed") for v in tr.values() for x in v), tr)
        js(page, "()=>{ dirtyBooks.set(acctActive, (dirtyBooks.get(acctActive)||0)+1); pendingLocalWrite = true; return doPersist(); }"); page.wait_for_timeout(800)
        return js(page, "()=>firebase.__mockDb.__dump()")
    finally:
        b.close()


def reopen(pw, w, h, dump, delay=1500, edit=None, stale=False):
    """a fresh page whose Firestore holds `dump`; the users doc (books) is delivered `delay` ms AFTER the ideas · edit(dump) may change the data first (stale fixtures, ports)"""
    dump = json.loads(json.dumps(dump))
    if edit: edit(dump)
    udoc = dump["users/testuid"]
    if stale:   # the idea comes back as an order that is still flagged, with the link missing (what the live data looked like)
        i = dump["users/testuid/satIdeas/hf8a"]
        i["ln4"] = {"placedAt": "2026-11-29T05:00:00.000Z", "snap": {"0": json.loads(json.dumps(stale))}}
        i["accts"] = {k: {kk: vv for kk, vv in v.items() if kk != "trade_id"} for k, v in (i.get("accts") or {}).items()}
        i["status"] = "active"

    def extra(page):
        for k, v in dump.items():
            if k.startswith("users/testuid/satIdeas/"):
                page.evaluate("([p,d])=>window.firebase.__mockDb.__seedDoc(p, d)", [k.split("/"), v])
        page.evaluate("(ms)=>{ window.__delayUsersDoc = ms; window.__ordTrace = []; setInterval(()=>{ try{ const t = document.body.innerText; if(/Waiting at the broker|Ordered/.test(t) && /BTC/.test(t)) window.__ordTrace.push(Date.now()); }catch(e){} }, 40); }", delay)
    b, ctx, page, ce, pe, dl = P39.launch(pw, w, h, doc=udoc, cards=LF.cards_today(), clean=True, extra=extra)
    page.add_style_tag(content="*,*::before,*::after{animation:none!important;transition:none!important}")
    js(page, "()=>{ if(typeof re2GrpAll !== 'undefined') re2GrpAll = {enter:true, check:true, manage:true}; switchTab('today'); todayRefresh(true); }"); page.wait_for_timeout(600)
    return b, page, ce, pe


def shot(page, name, w):
    if not SH: return
    js(page, "()=>{ const c = document.querySelector('[data-bd-col=\"ord\"]'); if(c && /plan/.test(name)) c.scrollIntoView({block:'start'}); }")
    os.makedirs(SHOTS, exist_ok=True)
    page.add_style_tag(content="@media (max-width:600px){#tabsMain{display:none!important}}"); page.wait_for_timeout(300)
    page.screenshot(path=os.path.join(SHOTS, name), full_page=bool(__import__('re').search('plan', name)))


def snap_of(dump):
    return dump["users/testuid/satIdeas/hf8a"]["ln4"].get("snap", {}).get("0") if dump["users/testuid/satIdeas/hf8a"].get("ln4") else None


def part_race(pw, dump):
    for w, h in ((1440, 900), (390, 844)):
        # the flow itself leaves a clean idea; the stale shape (flag set, link gone) is what a reload showed → both must stay clean
        for label, kw in (("clean data", {}), ("stale flag, no link", {"stale": {"t": "2026-11-29T05:00:00.000Z", "entry": 59350, "sl": 59720, "tp": 58610, "dir": "Sell", "acct": "main", "lot": 0.31}})):
            b, page, ce, pe = reopen(pw, w, h, dump, **kw)
            try:
                if kw:   # stale: the trade is findable by asset/side/entry/time only if it was created after the order → move the order flag before the trade
                    pass
                page.wait_for_timeout(500)
                js(page, "()=>{ bdSetSeg('ord'); switchTab('plan'); bdRender(); }"); page.wait_for_timeout(300)
                o = js(page, ORD)
                tr = js(page, "()=>window.__ordTrace.length")
                check(f"[race {w} · {label}] books 1.5 s after the ideas → Plan › Ordered is empty", "BTC" not in " ".join(o["items"]) and not o["txt"], o)
                check(f"[race {w} · {label}] never an Ordered / Waiting row at any moment of the load", tr == 0, tr)
                js(page, "()=>{ switchTab('today'); todayRefresh(true); }"); page.wait_for_timeout(400)
                o2 = js(page, ORD)
                check(f"[race {w} · {label}] Today has no Ordered / Filled row for BTC", not any("BTC" in x for x in o2["check"]), o2)
                if kw:
                    i = js(page, IDEA, "hf8a")
                    check(f"[repair {w}] stale plan repaired: flag cleared + link set", i["placedAt"] is None and any(v.get("trade_id") for v in (i["accts"] or {}).values()), i)
                    check(f"[repair {w}] still exactly one BTC trade", sum(len(v) for v in js(page, TRADES).values()) == 1, js(page, TRADES))
                if w == 1440 and not kw:
                    js(page, "()=>{ switchTab('plan'); bdSetSeg('ord'); bdRender(); }"); page.wait_for_timeout(300); shot(page, "hf8-plan-1440.png", w)
                if w == 390 and not kw:
                    js(page, "()=>{ switchTab('plan'); bdSetSeg('ord'); bdRender(); }"); page.wait_for_timeout(300); shot(page, "hf8-plan-390.png", w)
                    js(page, "()=>{ switchTab('today'); todayRefresh(true); }"); page.wait_for_timeout(300); shot(page, "hf8-today-390.png", w)
                check(f"[race {w} · {label}] no page errors", not pe, pe)
            finally:
                b.close()


def part_ports(pw, dump):
    """the trade's account has no 'satB' in ports → still never Ordered (any account in acctList counts)"""
    def drop(d):
        for a in d["users/testuid"]["accounts"]:
            a["ports"] = [p for p in a["ports"] if p != "satB"] or ["core"]
    stale = {"t": "2026-11-29T05:00:00.000Z", "entry": 59350, "sl": 59720, "tp": 58610, "dir": "Sell", "acct": "main", "lot": 0.31}
    for label, kw in (("clean data", {}), ("stale flag, no link", {"stale": stale})):
        b, page, ce, pe = reopen(pw, 1440, 900, dump, edit=drop, **kw)
        try:
            page.wait_for_timeout(500)
            sat = js(page, "()=>sat7dAccts().length")
            o = js(page, ORD)
            check(f"[ports · {label}] no account has satB (precondition) and Ordered is still empty", sat == 0 and "BTC" not in " ".join(o["items"]) and not any("BTC" in x for x in o["check"]), [sat, o])
            if kw:
                i = js(page, IDEA, "hf8a")
                check("[ports · repair] flag cleared + link set although the account has no satB", i["placedAt"] is None and any(v.get("trade_id") for v in (i["accts"] or {}).values()), i)
        finally:
            b.close()


def part_twice(pw):
    b, page, ce, pe = C5.start(pw)
    page.evaluate("flags=>{flags.forEach(k=>v491Parking.set(k));todayRefresh(true)}", ['orders.legacy', 'nav.planTab'])
    try:
        C5.mk(page, "hf8b", "XAUUSD", "Short")
        C5.place(page, "hf8b"); C5.fill(page, "hf8b")
        n1 = js(page, "()=>getBook('main').trades.filter(t=>t.sym==='XAUUSD').length")
        js(page, "()=>{ pb2Filled('hf8b'); }"); page.wait_for_timeout(500)
        js(page, "()=>{ pb2Filled('hf8b'); }"); page.wait_for_timeout(500)
        n2 = js(page, "()=>getBook('main').trades.filter(t=>t.sym==='XAUUSD').length")
        check("[twice] Filled pressed again on a filled plan → still exactly 1 trade", n1 == 1 and n2 == 1, [n1, n2])
        # the link lost, the flag back (a stale local copy): Filled re-links instead of creating a trade
        js(page, """()=>{ const i = sat7dIdea('hf8b'); const o = i.ln4; i.ln4 = {placedAt: new Date(Date.now()-3600e3).toISOString(), snap: {'0': getBook('main').trades.filter(t=>t.sym==='XAUUSD')[0].orderSnap}}; i.accts = {main:{lot:0.1}}; pb2Filled('hf8b'); }"""); page.wait_for_timeout(600)
        n3 = js(page, "()=>getBook('main').trades.filter(t=>t.sym==='XAUUSD').length")
        r = js(page, IDEA, "hf8b")
        check("[twice] link lost + Filled → re-linked to the existing trade, no duplicate", n3 == 1 and any(v.get("trade_id") for v in (r["accts"] or {}).values()) and r["placedAt"] is None, [n3, r])
        check("[twice] no page errors", not pe, pe)
    finally:
        b.close()


if __name__ == "__main__":
    with sync_playwright() as pw:
        dump = build(pw)
        part_race(pw, dump); part_ports(pw, dump); part_twice(pw)
    bad = [r for r in results if not r[1]]
    print(f"SUMMARY hf8: {len(results) - len(bad)}/{len(results)}")
    sys.exit(1 if bad else 0)
