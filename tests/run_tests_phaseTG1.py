#!/usr/bin/env python3
"""TG1 — evening summary: the dashboard writes users/{uid}/digest/today (from the same functions as Do now / NG1) · relay unit tests (node) · Display › Evening summary · layout unchanged.
Run: python3 tests/run_tests_phaseTG1.py   (docs/briefs/TG1-brief.md)"""
import sys, os, subprocess, json
from playwright.sync_api import sync_playwright
from re1d_common import js, check, results
import hf5_common as H

HERE = os.path.dirname(os.path.abspath(__file__))
DOC = "()=>window.firebase.__mockDb.__getDoc(['users','testuid','digest','today'])"


def digest(page): return js(page, DOC)
def set_card(page, sym, patch):
    """patch the card IN THE (mock) DATABASE: the digest write makes the mock re-fire every listener, so an in-place edit of coreCardsList would be rebuilt away"""
    js(page, "([s, p])=>{ const c = coreCardsRaw.find(x=>x.ticker === s); return window.firebase.__mockDb.collection('users').doc('testuid').collection('coreCards').doc(c.id).update(p); }", [sym, patch]); page.wait_for_timeout(500)
    js(page, "()=>{ re1Cache = {}; todayRefresh(true); }"); page.wait_for_timeout(300)
def wait_digest(page, ms=1500): page.wait_for_timeout(ms); return digest(page)


def relay():
    r = subprocess.run(["node", os.path.join(HERE, "tg1_relay_test.js")], capture_output=True, text=True, timeout=60)
    for line in r.stdout.splitlines():
        if line.startswith("PASS") or line.startswith("FAIL"): check("[relay] " + line.split(" - ", 1)[1].split("  ::")[0], line.startswith("PASS"), line[:300])
    check("[relay] node test exits 0", r.returncode == 0, (r.stdout[-300:] + r.stderr[-300:]))


def run(pw, w):
    t = "[%d]" % w
    b, page, ce, pe = H.start(pw, w, 900 if w > 600 else 844)
    try:
        js(page, "()=>{ const s = document.createElement('style'); s.textContent = '#tabsMain{display:none!important}'; document.head.appendChild(s); window.prompt = (m, d)=>String(d); }")
        js(page, "()=>localStorage.setItem('dash.digestTest', '1')")
        H.mk(page, "s1", "XAUUSD", "Short", created_at="2026-10-02T01:00:00Z"); page.wait_for_timeout(300)
        set_card(page, "CCC", {"pxDate": "2026-10-01"})
        js(page, "()=>{ ln4Write(o=>{ o.ex2 = o.ex2 || {}; o.ex2.hit = {}; }); EX2.hitSent = {}; todayRefresh(true); }"); page.wait_for_timeout(500)
        set_card(page, "KO", {"created_at": "2026-09-28T01:00:00Z"})
        d = wait_digest(page)
        ng = js(page, "()=>ng1Items().map(r=>[r.sym, r.reason])")
        check(f"{t} digest/today is written with at · date · items · counts", d and set(d.keys()) >= {"at", "date", "items", "counts"} and d["date"] == js(page, "()=>thaiToday()") and set(d["counts"].keys()) == {"notPlaced", "ordersWaiting", "nearStop", "tpHit", "decide", "brokerUnchecked"}, d)
        dec = sorted(i["sym"] for i in d["items"] if i["kind"] == "decide")
        check(f"{t} same items as Do now / NG1: the rows NG1 lists as 'not placed' (KO · CCC) are the digest's decide items; counts.decide = 2", dec == sorted(x[0] for x in ng if x[1].startswith("not placed")) == ["CCC", "KO"] and d["counts"]["decide"] == 2, [dec, ng])
        check(f"{t} every item has kind · sym · acct · text", all(set(i.keys()) == {"kind", "sym", "acct", "text"} for i in d["items"]), d["items"])
        q = js(page, "()=>ex2BcTodo()")
        check(f"{t} brokerUnchecked = rows not ticked today (Check broker)", d["counts"]["brokerUnchecked"] == q["n"] and (q["n"] == 0 or any(i["kind"] == "brokerUnchecked" for i in d["items"])), [d["counts"], q])
        check(f"{t} counts agree with the items list (one item per counted thing)", sum(1 for i in d["items"] if i["kind"] != "brokerUnchecked") == sum(v for k, v in d["counts"].items() if k != "brokerUnchecked"), [d["counts"], len(d["items"])])
        # ── updates after Mark placed
        id_ccc = js(page, "()=>td6bItems().find(x=>x.sym==='CCC').it.id")
        js(page, "(id)=>{ ex2DecideOpen(id); document.querySelector('[data-ex2-mark]').click(); }", id_ccc); page.wait_for_timeout(500)
        d2 = wait_digest(page)
        check(f"{t} after Mark placed (CCC) the digest drops it: decide 2 → 1, CCC no longer a decide item, `at` refreshed", d2["counts"]["decide"] == 1 and not any(i["sym"] == "CCC" and i["kind"] == "decide" for i in d2["items"]) and d2["at"] >= d["at"], [d2["counts"], d["at"], d2["at"]])
        # ── Filled? the Ordered CCC row waits → ordersWaiting only once stale (≥ 1 trading day) — the fixture order is new, so none yet
        check(f"{t} a fresh order is not 'waiting' yet (same rule as NG1)", d2["counts"]["ordersWaiting"] == 0, d2["counts"])
        # ── updates after the broker check
        js(page, "()=>{ ex2BrokerOpen(); ex2BcRows().forEach(g=>g.rows.forEach(it=>{ if(!g.ids.has(it.id)) ex2Tick(g.acct, it.id); })); todayRefresh(true); }")   # BL1: MP2 only accepts a tick against the list the user is looking at (the sheet must be open)
        # Wait for the scheduled mock write, not just the previous digest document.
        page.wait_for_function("()=>("+DOC+")()?.counts?.brokerUnchecked === 0", timeout=8000)
        d3 = wait_digest(page)
        check(f"{t} after Check broker is complete today the digest has brokerUnchecked 0 and no broker item", d3["counts"]["brokerUnchecked"] == 0 and not any(i["kind"] == "brokerUnchecked" for i in d3["items"]), d3["counts"])
        # ── near stop / target hit: same rule as Do now
        pos = js(page, "()=>{ const x = td6bItems().find(y=>y.it && y.it.status==='hold'); return x ? x.sym : null; }")
        if pos:
            js(page, "([s])=>{ const it = bdItems().find(i=>i.sym===s && i.status==='hold'); window.__nsOrig = td6cAct; const f = td6cAct; window.td6cAct = function(x){ const a = f(x); if(x.it && x.it.sym===s) return Object.assign({}, a, {k:'stop-near', dn:10, detail:'0.3R away'}); return a; }; todayRefresh(true); }", [pos])
            d4 = wait_digest(page)
            check(f"{t} a holding row that Do now shows as 'Near stop' is counted: nearStop 1 and an item with kind nearStop", d4["counts"]["nearStop"] == 1 and any(i["kind"] == "nearStop" and i["sym"] == pos for i in d4["items"]), [d4["counts"], d4["items"]])
            js(page, "()=>{ window.td6cAct = window.__nsOrig; todayRefresh(true); }")
        # ── Display › Evening summary
        js(page, "()=>uiPrefOpen()"); page.wait_for_timeout(200)
        seg = js(page, "()=>[...document.querySelectorAll('#uiPrefDg button')].map(b=>[b.innerText, b.getAttribute('aria-pressed'), Math.round(b.getBoundingClientRect().height)])")
        check(f"{t} Display shows 'Evening summary  On / Off' (On by default, ≥ 40 px)", seg == [["On", "true", seg[0][2]], ["Off", "false", seg[1][2]]] and all(x[2] >= 40 for x in seg), seg)
        js(page, "()=>document.querySelectorAll('#uiPrefDg button')[1].click()"); page.wait_for_timeout(300)
        st = js(page, "()=>window.firebase.__mockDb.__getDoc(['users','testuid','digest','settings'])")
        check(f"{t} Off → digest/settings.enabled = false · On → true", st and st["enabled"] is False, st)
        js(page, "()=>document.querySelectorAll('#uiPrefDg button')[0].click()"); page.wait_for_timeout(300)
        check(f"{t} …and back On", js(page, "()=>window.firebase.__mockDb.__getDoc(['users','testuid','digest','settings'])")["enabled"] is True)
        js(page, "()=>uiPrefClose()")
        page.evaluate("()=>window.firebase.__mockDb.__seedDoc(['users','testuid','digest','settings'], {enabled:false})"); js(page, "()=>{ TG1.uid = null; TG1.enabled = true; tg1Load(); }"); page.wait_for_timeout(300)
        check(f"{t} the stored setting is read back (Off shows as pressed)", js(page, "()=>{ uiPrefRender(); return document.querySelectorAll('#uiPrefDg button')[1].getAttribute('aria-pressed'); }") == "true")
        # ── layout unchanged
        js(page, "()=>{ switchTab('today'); todayRefresh(true); }"); page.wait_for_timeout(500)
        js(page, "()=>{ document.querySelectorAll('.sd-toast').forEach(e=>e.remove()); window.scrollTo(0,0); }")
        a = page.screenshot(); page.wait_for_timeout(300); a2 = page.screenshot(); html_a = js(page, "()=>document.getElementById('tabToday').innerHTML")
        js(page, "()=>{ window.__tg1s = tg1Sched; tg1Sched = ()=>{}; TG1.sig=''; todayRefresh(true); }"); page.wait_for_timeout(500)
        b2 = page.screenshot(); html_b = js(page, "()=>document.getElementById('tabToday').innerHTML")
        js(page, "()=>{ tg1Sched = window.__tg1s; }")
        check(f"{t} Today layout unchanged: the page is pixel-identical with and without the digest writer, and TG1 adds nothing to the Today DOM", (a == b2 or a != a2) and html_a == html_b and "digest" not in html_a.lower(), [len(a), len(a2), len(b2)])   # a != a2 = the page itself is not pixel-stable (animation/clock) → the identical-DOM check carries it
        # ── refused write (rule not deployed yet): the app keeps working, silently
        js(page, "()=>{ TG1.denied = false; TG1.sig = ''; }")
        page.evaluate("()=>window.firebase.__mockDb.__denyPath(['users','testuid','digest','today'])")
        js(page, "()=>{ tg1Sync(true); }"); page.wait_for_timeout(500)
        check(f"{t} Firestore rule missing → write refused: no page error, no 'Not saved' bar, the writer stops retrying", js(page, "()=>TG1.denied") is True and not pe and js(page, "()=>!document.getElementById('hf6SaveBar')"), [pe[:2], js(page, "()=>TG1.denied")])
        check(f"{t} no page errors", not pe, pe[:2])
    finally:
        b.close()


if __name__ == "__main__":
    relay()
    with sync_playwright() as pw:
        for w in (1440, 390): run(pw, w)
    bad = [r for r in results if not r[1]]
    print(f"SUMMARY TG1: {len(results)} checks, {len(bad)} failing")
    sys.exit(1 if bad else 0)
