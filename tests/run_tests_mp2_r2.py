#!/usr/bin/env python3
"""Risk integration through live browser actions using the existing mock Firestore."""
from playwright.sync_api import sync_playwright
from re1d_common import check, js, results
import hf5_common as sat


def counters(page, account):
    return js(page, """acct=>{ re1Cache = {}; const k=re1L(acct).mp.counters;
      return {open:k.open, day:k.entriesDay, week:k.entriesWeek, unknown:k.unknownRisk}; }""", account)


def run(pw):
    browser, page, _, errors = sat.start(pw)
    try:
        page.set_default_timeout(5000)
        js(page, """()=>{for(const acct of ['main','fam']) {getBook(acct).trades=[]; saveBook(acct);}
          re1Cache={}; todayRefresh(true); }""")
        sat.mk(page, "isolated-lev", "XAUUSD", pb_acct="fam", accts={"main": {"lot": 0.2}})
        main_before, fam_before = counters(page, "main"), counters(page, "fam")
        js(page, "()=>pb2PlaceOpen('isolated-lev')")
        page.locator("[data-pb2-yes]:visible").click()
        page.wait_for_function("()=>!!sat7dIdea('isolated-lev')?.ln4?.snap?.['0']?.acct")
        snap = js(page, "()=>sat7dIdea('isolated-lev').ln4.snap['0']")
        check("Lev order snapshot owns the selected FAM account", snap["acct"] == "fam", snap)
        check("Lev Place increments only FAM risk counters",
              counters(page, "main") == main_before and
              counters(page, "fam")["day"] == fam_before["day"] + 1)
        js(page, "()=>pb2OpenEdit('isolated-lev','',true)")
        page.locator('[data-pb2-in="sl"]').fill("2670")
        page.locator("[data-pb2-save]:visible").click()
        page.wait_for_function("()=>sat7dIdea('isolated-lev')?.sl===2670")
        check("Saving a Lev plan alone keeps the original working order",
              js(page, "()=>sat7dIdea('isolated-lev').ln4.snap['0']") == snap)
        js(page, "()=>pb2OpenEdit('isolated-lev','',true)")
        page.locator('[data-mp-lev-replace]').check()
        page.locator('[data-pb2-in="sl"]').fill("2670")
        page.locator("[data-pb2-save]:visible").click()
        check("Increasing an existing Lev order beyond its budget is rejected before save",
              js(page, "()=>sat7dIdea('isolated-lev').ln4.snap['0'].sl") == snap["sl"] and
              page.locator("[data-pb2-save]:visible").count() == 1)
        page.locator('[data-pb2-in="sl"]').fill("2654")
        page.locator("[data-pb2-save]:visible").click()
        page.wait_for_function("()=>sat7dIdea('isolated-lev')?.ln4?.snap?.['0']?.sl===2654")
        reduced = js(page, "()=>sat7dIdea('isolated-lev').ln4.snap['0']")
        check("A Lev replacement persists the reduced stop at the same lot, owner and placement time",
              [reduced[key] for key in ("lot", "acct", "t")] == [snap[key] for key in ("lot", "acct", "t")])
        js(page, """()=>{ const idea=sat7dIdea('isolated-lev');
          sat7dWrite('satIdeas',idea.id,{pb_acct:'main'}); idea.pb_acct='main'; }""")
        js(page, "()=>pb2Filled('isolated-lev')")
        page.locator("[data-cl2-fillsave]:visible").click(timeout=15000)
        page.wait_for_function("""()=>getBook('fam').trades.some(t=>t.satIdea==='isolated-lev' && t.status==='open')""")
        trade = js(page, """()=>getBook('fam').trades.find(t=>t.satIdea==='isolated-lev')""")
        check("Lev Fill preserves the order quantity, account and time after a stale account change",
              trade["qty"] == snap["lot"] and trade["orderSnap"]["t"] == snap["t"] and
              counters(page, "main") == main_before and counters(page, "fam")["day"] == fam_before["day"] + 1)

        card = {"acct": "main", "ticker": "AAPL", "market": "US", "strategy": "W", "status": "plan",
                "plan": {"entry": 100, "stop": 90, "ps1": {"rows": [{"px": 100, "qty": 10}, {"px": 102, "qty": 10}]}},
                "ln4": {"placedLv": {"0": "2026-10-01T02:00:00.000Z"}}}
        js(page, """card=>{firebase.__mockDb.__seedDoc(['users','testuid','coreCards','r2-stock'],card);
          coreStop(); coreStart(); re1Cache={};}""", card)
        page.wait_for_function("()=>coreCardsList.some(c=>c.id==='r2-stock')")
        js(page, "()=>{const getItem=wlItemOf; wlItemOf=s=>getItem(s)||{ticker:s}; wl1HwDone=()=>true; ftHwDone=()=>true; bdRender(); efCorePlaceOpen('r2-stock',1);}")
        page.locator("[data-pb2-yes]:visible").click()
        page.wait_for_function("()=>coreCardsList.find(c=>c.id==='r2-stock')?.ln4?.placedLv?.[1] || document.querySelector('[data-hf3-block]')")
        assert not page.locator('[data-hf3-block]').count(), page.locator('[data-hf3-block]').all_text_contents()
        report = js(page, """()=>{re1Cache={};const L=re1L('main'), c=coreCardsList.find(x=>x.id==='r2-stock');
          const orders=L.ideas.find(x=>x.id==='c:r2-stock').workingOrders;
          const plan={...c.plan,stop:95};
          return {ids:orders.map(w=>w.id), snapshot:c.ln4.stockOrders?.[1],
            lower: mpStockEdit(c,plan), invalid: mpStockEdit(c,{...c.plan,stop:110})};}""")
        check("A second Stock level persists separate working terms and credits exact order IDs",
              report["ids"] == ["w:r2-stock:0", "w:r2-stock:1"] and
              report["snapshot"] == {"entry": 102, "stop": 90, "qty": 10}, report)
        check("Working-order edit permits verified reductions and rejects invalid stops",
              report["lower"]["ok"] and not report["invalid"]["ok"], report)

        js(page, "()=>{bdRender(); bdFill('r2-stock',0);}")
        page.locator("#cbQty").fill("4")
        page.locator("#cbSave").click()
        page.wait_for_function("()=>coreCardsList.find(c=>c.id==='r2-stock')?.ln4?.stockOrders?.[0]?.qty===6")
        partial = js(page, """()=>{re1Cache={}; const L=re1L('main'), i=L.ideas.find(x=>x.id==='c:r2-stock');
          return {date:i.entryAt, qty:i.tranches[0].qty, working:i.workingOrders.map(w=>w.qty)};}""")
        check("A partial fill reserves its remaining quantity and leaves the later order intact",
              partial["qty"] == 4 and partial["working"] == [6, 10] and isinstance(partial["date"], int), partial)
        js(page, "()=>{bdRender(); bdFill('r2-stock',0);}")
        page.locator("#caSave").click(timeout=15000)
        page.wait_for_function("()=>coreCardsList.find(c=>c.id==='r2-stock')?.lots?.length===1")
        held = js(page, """()=>{re1Cache={};const i=re1L('main').ideas.find(x=>x.id==='c:r2-stock');
          return {date:i.entryAt, qty:i.tranches[0].qty, orders:i.workingOrders.map(w=>w.id)};}""")
        check("Completing the partial fill retains one idea and the original placement timestamp",
              held == {"date":partial["date"], "qty":10, "orders":["w:r2-stock:1"]}, held)

        js(page, """()=>{const c=coreCardsList.find(x=>x.id==='r2-stock');
          c.ln4.stockOrders[1].qty=null; re1Cache={}; mpAcctSel='main'; todayRefresh(true); }""")
        check("Unknown exposure is visible on the affected Momentum header",
              "Exposure unknown" in js(page, "()=>mpHeaderHtml()") and not counters(page, "fam")["unknown"])
        check("No browser runtime errors", not errors, errors)
    finally:
        browser.close()


if __name__ == "__main__":
    with sync_playwright() as playwright:
        run(playwright)
    passed = sum(outcome for _, outcome, _ in results)
    print(f"SUMMARY MP2-R2 browser: {passed}/{len(results)}")
    raise SystemExit(0 if passed == len(results) else 1)
