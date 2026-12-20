#!/usr/bin/env python3
"""JD1 — delete a closed Journal entry (⋯ → Delete entry… → confirm sheet → toast Undo) · bulk delete of test entries · soft copy book.deletedTrades purged after 7 days.
Run: python3 tests/run_tests_jd1.py"""
import sys
from playwright.sync_api import sync_playwright
from re1d_common import js, check, results
import lr5b_common as JC

def doc_with_tests():
    d = JC.doc()
    T = JC.T
    d["books"]["main"]["trades"] += [
        T(id="t1", sym="ETHUSD", port="satB", cur="USD", qty=1, mult=1, entry=100, sl=90, sl0=90, status="closed", exitPrice=95, date="2025-11-10", exitDate="2025-11-11", posGroup="t1", review={"why": "other", "lesson": "Testing the app", "at": "2025-11-11T10:00:00Z"}),
        T(id="t2", sym="SOLUSD", port="satB", cur="USD", qty=1, mult=1, entry=100, sl=90, sl0=90, status="closed", exitPrice=110, date="2025-10-10", exitDate="2025-10-11", posGroup="t2", review={"why": "other", "lesson": "ทดสอบระบบ", "at": "2025-10-11T10:00:00Z"}),
        T(id="t3", sym="DOGEUSD", port="satB", cur="USD", qty=1, mult=1, entry=100, sl=90, sl0=90, status="closed", exitPrice=110, date="2025-11-10", exitDate="2025-11-12", posGroup="t3", review={"why": "other", "lesson": "latest news moved it", "at": "2025-11-12T10:00:00Z"}),
    ]
    return d

SNAP = "()=>{ const B = getBook('main'); return {ids: B.trades.map(t=>t.id), del: (B.deletedTrades||[]).map(e=>e.trade.id)}; }"
ROWS = "()=>[...document.querySelectorAll('[data-lr5-row]')].map(r=>r.getAttribute('data-lr5-row'))"

def click_delete(page, key):
    page.locator(f'[data-lr5-row="{key}"]').click()
    review = page.locator(f'[data-lr5-review="{key}"]:visible')
    review.get_by_role("button", name="More", exact=True).click()
    review.get_by_role("menuitem", name="Delete entry…").click()

def run(pw, w, h):
    tag = "[%s]" % w
    b, page, pe = JC.open_journal(pw, w, h, doc_=doc_with_tests())
    try:
        check(f"{tag} default Journal keeps bulk deletion behind Filter",
              page.get_by_role("button", name="Filter ›").is_visible()
              and not page.locator("[data-jd1-tests]").is_visible())
        click_delete(page, "main:b1")
        check(f"{tag} the default trade review exposes a visible delete confirmation",
              page.locator("[data-jd1-sheet]").is_visible())
        page.locator("[data-jd1-cancel]").click()
        page.get_by_role("button", name="Filter ›").click()
        page.evaluate("()=>{ v491Parking.set('journal.inlineReview'); lr5Render(); }")
        page.locator('[data-lr-sw="journal"] [data-lr-sw-v="both"]').click()
        page.locator("[data-lr5-plabel]").click()
        page.locator('[data-lr5-per-v="all"]').click()
        before = js(page, SNAP); rows0 = js(page, ROWS)
        stats0 = js(page, "()=>{ const s = lr5Stats(lr5Collect(), []); return [s.n, s.rSum, s.thb]; }")
        # one entry
        click_delete(page, "main:b1")
        sheet = js(page, "()=>{ const s = document.querySelector('[data-jd1-sheet]'); if(!s) return null; const bt = [...s.querySelectorAll('button')].map(x=>[x.innerText.trim(), x.getBoundingClientRect().height, x.getBoundingClientRect().right]); return {h: s.querySelector('h3').innerText, t: s.innerText, bt, ow: document.documentElement.scrollWidth <= innerWidth + 1, br: s.getBoundingClientRect().right <= innerWidth + 1}; }")
        check(f"{tag} 1 confirm sheet title 'Delete BTCUSD SAT · 12 Nov · −1.0R · −$297?'", sheet and sheet["h"] == "Delete BTCUSD SAT · 12 Nov · −1.0R · −$297?", sheet and sheet["h"])
        check(f"{tag} 1 sheet text says it removes from Journal, stats and R totals", sheet and "This removes it from Journal, stats and R totals." in sheet["t"], sheet and sheet["t"])
        check(f"{tag} 1 buttons Cancel + Delete ≥ 44px, fit the screen, no horizontal overflow", sheet and [x[0] for x in sheet["bt"]] == ["Cancel", "Delete"] and all(x[1] >= 44 for x in sheet["bt"]) and sheet["ow"] and sheet["br"], sheet)
        # cancel keeps data
        page.click("[data-jd1-cancel]"); page.wait_for_timeout(200)
        check(f"{tag} 1 Cancel deletes nothing", js(page, SNAP) == before)
        click_delete(page, "main:b1"); page.click("[data-jd1-confirm]"); page.wait_for_timeout(500)
        after = js(page, SNAP); rows1 = js(page, ROWS)
        check(f"{tag} 1 delete: trade gone from the book, soft copy kept", "b1" not in after["ids"] and after["del"] == ["b1"], after)
        check(f"{tag} 1 delete: row gone from Journal", "main:b1" not in rows1 and len(rows1) == len(rows0) - 1, rows1)
        stats1 = js(page, "()=>{ const s = lr5Stats(lr5Collect(), []); return [s.n, s.rSum, s.thb]; }")
        check(f"{tag} 1 delete: stats and R totals recomputed (n −1, R sum +1.0)", stats1[0] == stats0[0] - 1 and abs(stats1[1] - (stats0[1] + 1.0)) < 0.01, [stats0, stats1])
        toast = js(page, "()=>{ const t = document.getElementById('td3Toast'); return t && t.style.display !== 'none' ? t.innerText : null; }")
        check(f"{tag} 1 toast 'Deleted' + Undo", toast and "Deleted" in toast and "Undo" in toast, toast)
        orig = [t for t in doc_with_tests()["books"]["main"]["trades"] if t["id"] == "b1"][0]
        page.click("[data-td3-undo]"); page.wait_for_timeout(500)
        back = js(page, "()=>getBook('main').trades.find(t=>t.id==='b1')")
        check(f"{tag} 1 Undo restores the trade exactly (same id and fields)", back and all(back.get(k) == v for k, v in orig.items()), back)
        check(f"{tag} 1 Undo: row back, soft copy removed, stats equal", js(page, ROWS) == rows0 and js(page, SNAP)["del"] == [] and js(page, "()=>{ const s = lr5Stats(lr5Collect(), []); return [s.n, s.rSum, s.thb]; }") == stats0)
        # link unlink / relink
        js(page, "()=>{ coreCardsList = [{id:'cc1', acct:'main', trade_id:'b1', status:'closed', ticker:'BTCUSD'}]; window.__w = []; coreWrite = function(id, p){ window.__w.push([id, p]); return Promise.resolve(true); }; }")
        click_delete(page, "main:b1"); page.click("[data-jd1-confirm]"); page.wait_for_timeout(400)
        w1 = js(page, "()=>window.__w")
        check(f"{tag} 1 delete unlinks the plan card (trade_id → null), nothing else touched", w1 == [["cc1", {"trade_id": None}]], w1)
        page.click("[data-td3-undo]"); page.wait_for_timeout(400)
        w2 = js(page, "()=>window.__w")
        check(f"{tag} 1 Undo re-links the plan card to the same trade id", w2[-1] == ["cc1", {"trade_id": "b1"}], w2)
        # bulk
        bulk = page.locator("[data-jd1-tests]")
        link = bulk.inner_text() if bulk.is_visible() else None
        check(f"{tag} 2 link '2 test entries · Delete…' (Testing + ทดสอบ; 'latest' is not a match)", link == "2 test entries · Delete…", link)
        page.click("[data-jd1-tests]"); page.wait_for_timeout(250)
        bs = js(page, "()=>{ const s = document.querySelector('[data-jd1-sheet]'); return {t: s.innerText, n: s.querySelectorAll('[data-jd1-li]').length, red: [...s.querySelectorAll('button')].map(x=>x.innerText.trim()), h: [...s.querySelectorAll('button')].map(x=>x.getBoundingClientRect().height), ow: document.documentElement.scrollWidth <= innerWidth + 1}; }")
        check(f"{tag} 2 sheet lists exactly the 2 test entries · buttons Cancel / Delete 2 ≥ 44px · no overflow", bs and bs["n"] == 2 and "ETHUSD" in bs["t"] and "SOLUSD" in bs["t"] and "DOGEUSD" not in bs["t"] and bs["red"] == ["Cancel", "Delete 2"] and all(x >= 44 for x in bs["h"]) and bs["ow"], bs)
        page.click("[data-jd1-confirm]"); page.wait_for_timeout(500)
        a2 = js(page, SNAP)
        check(f"{tag} 2 Delete 2 removes exactly those (t1, t2)", "t1" not in a2["ids"] and "t2" not in a2["ids"] and "t3" in a2["ids"] and sorted(a2["del"]) == ["t1", "t2"], a2)
        check(f"{tag} 2 no test-entries link left", js(page, "()=>!document.querySelector('[data-jd1-tests]')"))
        page.click("[data-td3-undo]"); page.wait_for_timeout(500)
        a3 = js(page, SNAP)
        check(f"{tag} 2 one Undo restores both", "t1" in a3["ids"] and "t2" in a3["ids"] and a3["del"] == [], a3)
        # purge after 7 days
        js(page, "()=>{ const B = getBook('main'); B.deletedTrades = [{trade: {id:'old1'}, at: new Date(Date.now() - 8*864e5).toISOString(), b:'x'}, {trade: {id:'new1'}, at: new Date(Date.now() - 6*864e5).toISOString(), b:'y'}]; const r = buildStateFromBook(JSON.parse(JSON.stringify(B)), true, 'main'); window.__p = (r.deletedTrades||[]).map(e=>e.trade.id); }")
        check(f"{tag} 3 on load: soft copies older than 7 days are purged, newer kept", js(page, "()=>window.__p") == ["new1"], js(page, "()=>window.__p"))
        check(f"{tag} no page errors", not pe, pe)
    finally:
        b.close()

if __name__ == "__main__":
    with sync_playwright() as pw:
        for w, h in ((1440, 900), (390, 844)):
            run(pw, w, h)
    bad = [r for r in results if not r[1]]
    print("SUMMARY jd1: %d checks, %d failing" % (len(results), len(bad)))
    for r in bad: print("FAIL", r[0], r[2:] if len(r) > 2 else "")
    sys.exit(1 if bad else 0)
