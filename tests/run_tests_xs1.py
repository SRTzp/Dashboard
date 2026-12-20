#!/usr/bin/env python3
"""XS1 — Journal › Execution stats (folded line + open block with This week / This month / 3 months), from existing data only.
Clock Wed 19 Nov 2025 (JC.CLK25). Fixture counted by hand, see EXPECT below.
Run: python3 tests/run_tests_xs1.py"""
import sys
from playwright.sync_api import sync_playwright
from re1d_common import js, check, results
import lr5b_common as JC

def card(i, acct, status="plan", log=None, alerts=None):
    return {"id": i, "acct": acct, "ticker": i.upper(), "market": "US", "strategy": "W", "status": status, "plan": {"entry": 100, "stop": 95}, "log": log or [], "alertLog": alerts or []}

def sat(i, acct, log=None, alerts=None):
    return {"id": i, "asset": "XAUUSD", "status": "active", "pb_acct": acct, "accts": {acct: {}}, "log": log or [], "alertLog": alerts or []}

def order(t): return {"t": t, "k": "order", "txt": "Order placed · Entry 100"}
def fill(t): return {"t": t, "k": "fill", "txt": "Filled"}
def hit(t): return {"at": t, "action": "hit", "reason": ""}
def skip(t): return {"at": t, "action": "skip", "reason": "not a valid setup"}

CORE = [
    card("a1", "main", log=[order("2025-11-04T03:00:00Z"), fill("2025-11-06T03:00:00Z")], alerts=[hit("2025-11-03T03:00:00Z")]),
    card("a2", "main", log=[order("2025-11-09T03:00:00Z"), fill("2025-11-10T03:00:00Z")], alerts=[hit("2025-11-05T03:00:00Z")]),
    card("a3", "main", log=[order("2025-11-07T03:00:00Z")]),
    card("a4", "main"), card("a5", "fam"),
    card("a6", "main", alerts=[hit("2025-11-12T03:00:00Z")]),
    card("a7", "main", log=[order("2025-10-06T03:00:00Z")]),
]
SAT = [
    sat("s1", "main", log=[order("2025-11-07T03:00:00Z")], alerts=[hit("2025-11-06T03:00:00Z"), hit("2025-11-12T03:00:00Z"), skip("2025-11-13T03:00:00Z")]),
    sat("s2", "fam", alerts=[hit("2025-11-03T03:00:00Z")]),
    sat("s3", "main", alerts=[hit("2025-11-18T03:00:00Z")]),
    sat("s4", "main", log=[order("2025-10-11T03:00:00Z")], alerts=[hit("2025-10-10T03:00:00Z")]),
    sat("s5", "main", alerts=[skip("2025-11-14T03:00:00Z")]),
]
RDY = {"a1": ("main", "2025-11-03"), "a2": ("main", "2025-11-05"), "a3": ("main", "2025-11-06"), "a4": ("main", "2025-11-10"), "a5": ("fam", "2025-11-11"), "a6": ("main", "2025-11-12"), "a7": ("main", "2025-10-05")}
LN4 = {
    "rdy": {k: {"day": d, "wk": d, "acct": a, "sym": k.upper()} for k, (a, d) in RDY.items()},
    "valid": {"a1": {"via": "working"}, "a2": {"via": "working"}, "a3": {"via": "working"}, "a7": {"via": "working"},
              "a4": {"missed": True, "reason": "hesitated"}, "a5": {"notTaken": True, "reason": "invalidated"}},
    "ocx": [{"acct": "main", "at": "2025-11-15T03:00:00Z", "reason": "mind"}, {"acct": "main", "at": "2025-11-16T03:00:00Z", "reason": "mind"}, {"acct": "main", "at": "2025-10-15T03:00:00Z", "reason": "mind"}],
}
# expected, by hand — (made, placed, dropped, un, median, fired, entered, skips, notActed, stockHit, stockFast, ordAvg, ordCancelled)
EXPECT = {
    ("month", "both"): (6, 3, 2, 1, 1, 4, 1, 2, 1, 3, 1, 1.5, 2),
    ("3m", "both"): (7, 4, 2, 1, 1, 5, 2, 2, 1, 3, 1, 1.5, 3),
    ("week", "both"): (0, 0, 0, 0, None, 1, 0, 0, 0, 0, 0, None, 0),
    ("month", "main"): (5, 3, 1, 1, 1, 3, 1, 2, 0, 3, 1, 1.5, 2),
}

def put(page):
    page.evaluate("(d)=>{ coreCardsList = d.core; satIdeasList = d.sat; tdSettings().ln4 = d.ln4; renderJournal(); }", {"core": CORE, "sat": SAT, "ln4": LN4})
    page.wait_for_timeout(300)

GET = """()=>{ const r = {}; document.querySelectorAll('[data-xs1-row]').forEach(x=>{ r[x.dataset.xs1Row] = [x.querySelector('.xs1-l').innerText, x.querySelector('.xs1-v').innerText, !!x.querySelector('[data-xs1-bar]')]; }); return r; }"""

def run(pw, w, h):
    tag = "[%s]" % w
    b, page, pe = JC.open_journal(pw, w, h)
    try:
        check(f"{tag} default Journal shows the execution card with legacy stats parked",
              page.locator(".v491-journal-execution").is_visible()
              and not page.locator("[data-xs1]").is_visible())
        accounts = page.locator('[data-lr-sw="journal"]')
        accounts.get_by_role("button", name="Both", exact=True).click()
        page.evaluate("()=>{ v491Parking.set('journal.kpis'); lr5Render(); }")
        put(page)
        line = js(page, "()=>{ const s = document.querySelector('[data-xs1-line]'); return s ? {t: s.innerText.trim(), tone: s.dataset.xs1Tone, open: s.parentNode.open} : null; }")
        check(f"{tag} folded line 'Execution · placed 3/6 plans · alerts 4 → entered 1 · skips 2' (this month), amber below 80 %, folded by default",
              line and line["t"] == "Execution · placed 3/6 plans · alerts 4 → entered 1 · skips 2" and line["tone"] == "a" and not line["open"], line)
        check(f"{tag} the existing AU2 'Execution · goal' line is still there", page.locator("[data-au2-hist] summary").is_visible()
              and page.locator("[data-au2-hist] summary").inner_text().startswith("Execution · goal "))
        page.locator("[data-xs1-line]").click()
        for (per, scope), e in EXPECT.items():
            accounts.get_by_role("button", name={"main": "Main", "both": "Both"}[scope], exact=True).click()
            page.wait_for_timeout(250); put(page)
            page.click(f"[data-xs1-per-v='{per}']"); page.wait_for_timeout(200)
            g = js(page, GET)
            made, placed, dropped, un, med, fired, entered, skips, na, sh, sf, oavg, ocx = e
            ok = (f"made {made} · placed {placed} · dropped {dropped}" in g["plans"][0] and (f"not answered {un}" in g["plans"][0] if un else "not answered" not in g["plans"][0])
                  and g["days"][1] == ("—" if med is None else str(int(med) if med == int(med) else med))
                  and f"fired {fired} · entered {entered}" in g["alerts"][0] and g["skips"][1] == str(skips) and g["expired"][1] == str(na)
                  and f"{sf}/{sh}" in g["stocks"][0] and g["stocks"][1] == (str(round(sf / sh * 100)) + "%" if sh else "—")
                  and g["orders"][1] == ("—" if oavg is None else str(oavg)) and g["cancelled"][1] == str(ocx))
            check(f"{tag} {per}/{scope}: every number matches the hand count {e}", ok, g)
        # reasons + bars + colour
        accounts.get_by_role("button", name="Both", exact=True).click()
        page.wait_for_timeout(250); put(page)
        page.click("[data-xs1-per-v='month']"); page.wait_for_timeout(200)
        g = js(page, GET)
        check(f"{tag} dropped reasons listed (Hesitated 1, Invalidated 1)", "(" in g["plans"][0] and g["plans"][0].count(" 1") >= 2, g["plans"][0])
        bars = js(page, "()=>[...document.querySelectorAll('[data-xs1-bar]')].map(b=>[b.parentNode.dataset.xs1Row, b.className, +b.dataset.xs1Bar])")
        check(f"{tag} one small bar per ratio row · plans 50 % is amber (below goal), no chart library", any(x[0] == "plans" and x[2] == 50 and "a" in x[1].split() for x in bars) and not js(page, "()=>!!document.querySelector('[data-xs1] canvas, [data-xs1] svg')"), bars)
        check(f"{tag} Holdings row hidden (Near stop / Exit 50% actions are not logged)", js(page, "()=>!document.querySelector('[data-xs1-row=\"holdings\"]')"))
        lay = js(page, "()=>{ const x = document.querySelector('[data-xs1]'), all = [...x.querySelectorAll('*')]; const cut = all.filter(n=>{ const s = getComputedStyle(n); return s.textOverflow === 'ellipsis' || (n.scrollWidth > n.clientWidth + 1 && n.clientWidth > 0 && s.overflow !== 'visible'); }); const bad = all.filter(n=>/…/.test(n.textContent) && n.children.length === 0); return {ow: document.documentElement.scrollWidth <= innerWidth + 1, right: x.getBoundingClientRect().right <= innerWidth + 1, cut: cut.length, dots: bad.length, tap: Math.min(...[...x.querySelectorAll('.xs1-per button')].map(b=>b.getBoundingClientRect().height)), list: !!document.querySelector('[data-lr5-list]')?.getBoundingClientRect().height, kpi: !!document.querySelector('.lr5-kpis')?.getBoundingClientRect().height}; }")
        check(f"{tag} fits: no horizontal overflow, no ellipsis/“…”, period chips ≥ 44px; Journal list + KPIs unchanged", lay and lay["ow"] and lay["right"] and lay["cut"] == 0 and lay["dots"] == 0 and lay["tap"] >= 44 and lay["list"] and lay["kpi"], lay)
        check(f"{tag} no page errors", not pe, pe)
    finally:
        b.close()

if __name__ == "__main__":
    with sync_playwright() as pw:
        for w, h in ((1440, 900), (390, 844)):
            run(pw, w, h)
    bad = [r for r in results if not r[1]]
    print("SUMMARY xs1: %d checks, %d failing" % (len(results), len(bad)))
    for r in bad: print("FAIL", r[0], r[2:] if len(r) > 2 else "")
    sys.exit(1 if bad else 0)
