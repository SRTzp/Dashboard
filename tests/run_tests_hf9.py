#!/usr/bin/env python3
"""HF9 — one risk base for Compounder, Momentum and Sat (docs/briefs/HF9-brief.md).
Fixture: FAM week-start snapshot ฿12,000,000 · Main ฿5,000,000 · Risk % Mom 0.4 / Sat 0.4 / Comp 1.0.
Budget = Risk % × the owner's week-start equity. Pools / capital / Split % never enter it. Main and FAM stay apart. Saved plans keep their stored numbers.
Run: python3 tests/run_tests_hf9.py"""
import lib_phase39 as _P39
if __name__ == "__main__": _P39.TD6B_LEGACY = True   # TD6c: this suite checks the pre-TD6 Daily layout (dev hook dash.td6bLegacy) — see tests/TD6_retired.md
import sys, os, json
from playwright.sync_api import sync_playwright
from re1d_common import js, launch, check, results
import run_tests_lrf as LF
import hf5_common as H
import re1c_common as K

SETUP = "()=>{ const S=sh(); S.riskPerIdea={compTotal:1,compFirst:0.5,mom:0.4,sat:0.4}; S.mp1={version:2,byAcct:{main:{risk:0.4,levRisk:0.4,weekPct:1.2},fam:{risk:0.4,levRisk:0.4,weekPct:1.2}},maxOpen:10,maxLev:10,perDay:10,perWeek:30}; rk1Sync(S);   /* MP1: Momentum risk is the shared setting */ re1Cache={}; }"


def run(pw):
    d = K.doc_c(equity=5000000, fam_equity=12000000)
    b, page, ce, pe = launch(pw, 1440, 900, d=d, c=LF.cards_today())
    js(page, "()=>{ window.prompt=(m,d)=>String(d); }")
    LF.today(page)
    js(page, SETUP)
    js(page, "()=>satWeekPickWrite(wpWeekKey(), ['XAUUSD','BTCUSD','S50','BRENT'])")
    # 1 · one helper, per owner
    fam = js(page, "()=>hf9Budget('fam')"); mn = js(page, "()=>hf9Budget('main')")
    check("FAM base = its own snapshot 12,000,000", fam and fam["base"] == 12000000, fam)
    check("Sat budget FAM = 48,000 (0.4% x 12M)", fam and abs(fam["sat"]["money"] - 48000) < 1e-6, fam)
    check("Momentum budget FAM = 48,000 · Compounder per idea = 120,000 (own Risk %)", fam and abs(fam["mom"]["money"] - 48000) < 1e-6 and abs(fam["comp"]["money"] - 120000) < 1e-6, fam)
    check("Main base = its own 5,000,000 · Sat/Mom 20,000 · Comp 50,000 (no FAM mixed in)", mn and mn["base"] == 5000000 and abs(mn["sat"]["money"] - 20000) < 1e-6 and abs(mn["comp"]["money"] - 50000) < 1e-6, mn)
    # 2 · pools / capital never move the budget
    js(page, "()=>{ const s=getBook('fam').settings; s.capital={core:3000000, satB:777}; s.pools={winner:10,ladder:10,sat:80,reviewed:true}; re1Cache={}; }")
    fam2 = js(page, "()=>hf9Budget('fam')")
    check("capital + Split % changes do not move the budget", fam2 and fam2["sat"]["money"] == 48000 and fam2["base"] == 12000000, fam2)
    js(page, "()=>{ const s=getBook('fam').settings; s.cashFlows=[{id:'d1', bkkDate: thaiToday(), amount: 500000}]; re1Cache={}; }")
    check("mid-week deposit does not change this week's base", js(page, "()=>hf9Budget('fam').base") == 12000000)
    js(page, "()=>{ getBook('fam').settings.cashFlows=[]; re1Cache={}; }")
    # 3 · sizing: rounded down, risk <= budget
    for asset, bias in (("XAUUSD", "Long"), ("S50", "Long"), ("BTCUSD", "Short")):
        H.mk(page, "t_" + asset, asset, bias, pb_acct="fam")
        r = js(page, "(id)=>{ const i=sat7dIdea(id); const c=pb2Calc(i,pb2AcctOf(i)); const m=c.c&&c.c.re1; return m?{money:m.money, qty:m.qty, ok:m.ok, lotStep:(m.sizing||{}).lotStep}:null }", "t_" + asset)
        check("%s sized: actual risk <= 48,000 and > 0" % asset, r and 0 < r["money"] <= 48000 + 1e-6, r)
        step = js(page, "(id)=>{ const i=sat7dIdea(id); const c=pb2Calc(i,pb2AcctOf(i)); const z=c.c.re1.sizing; return z&&z.qty>0 ? z.actualRisk/z.qty : null }", "t_" + asset)
        if r and step: check("%s rounded DOWN: one more unit would break the budget" % asset, r["money"] + step * 1 > 48000 - 1e-6 or r["qty"] < 1, {"r": r, "unit": step})
    # 4 · every view shows 48,000
    H.mk(page, "t1", "XAUUSD", "Long", pb_acct="fam")
    js(page, "(id)=>{ pb2PlaceOpen(id); }", "t1"); page.wait_for_timeout(400)
    js(page, "()=>{ const d=document.querySelector('[data-ef-more]'); if(d) d.open=true; }")
    sheet = js(page, "()=>{ const e=document.getElementById('bdPop'); return e ? e.innerText : '' }")
    check("Place order sheet shows ฿48,000", "฿48,000" in sheet, sheet[-300:])
    check("no pool-based '% of Sat' figure", "of Sat)" not in sheet and "of Sat pool" not in sheet)
    js(page, "()=>bdPopClose()")
    js(page, "()=>{ acctSwitch('fam'); switchTab('today'); todayRefresh(true); }"); page.wait_for_timeout(400)
    ttl = js(page, "()=>[...document.querySelectorAll('[data-re2-chip=sat]')].map(e=>e.title)")
    check("Today SAT chip: FAM 48,000 · Main 20,000", "Budget per idea ฿48,000" in ttl and "Budget per idea ฿20,000" in ttl, ttl)
    js(page, "()=>{ switchTab('port'); }"); page.wait_for_timeout(500)
    port = js(page, "()=>[...document.querySelectorAll('[data-re1-port]')].map(e=>e.innerText.replace(/\\s+/g,' '))")
    fam_blk = [p for p in port if "12,000,000" in p]
    check("Port risk room (FAM): Sat 0.4% = ฿48,000 · Momentum ฿48,000 · Compounder ฿120,000", fam_blk and all(x in fam_blk[0] for x in ("0.4% = ฿48,000", "budget ฿48,000 per idea", "budget ฿120,000 per idea")), port)
    js(page, "()=>{ switchTab('plan'); bdRender(); }"); page.wait_for_timeout(300)
    row = js(page, "(id)=>{ const it=bdById(id); const pv=posView(it); return pvRowsFor(it,pv).filter(r=>r[0]==='Budget') }", "t1")
    check("Plan card Budget row = ฿48,000", row and "฿48,000" in row[0][1], row)
    js(page, "()=>{ openSettings(); }"); page.wait_for_timeout(500)
    hint = js(page, "()=>({sat:(document.querySelector('[data-mp1-mon=\"fam|risk\"]')||{}).textContent, base:(document.querySelector('[data-mp1-base=\"fam\"]')||{}).textContent})")   # MP1: the shared Momentum risk card   # RK2: the budget line moved under every box (per account)
    check("Settings line (FAM column) Sat = ฿48,000 · base ฿12.0M", "฿48,000" in (hint["sat"] or "") and "12.0M" in (hint["base"] or ""), hint)
    js(page, "()=>{ switchTab('today'); }")
    # 5 · saved plans unchanged when the base moves
    snap = "()=>JSON.stringify({ideas:(satIdeasList||[]).map(i=>[i.id,i.entry,i.sl,i.tp,i.accts]), cards:(coreCardsList||[]).map(c=>[c.id,c.plan,c.lots]), trades:Object.keys(acctBooks||{}).map(k=>[k,(acctBooks[k].trades||[]).map(t=>[t.id,t.qty,t.entry,t.sl])])})"
    before = js(page, snap)
    js(page, "()=>{ const s=getBook('fam').settings; s.equitySnapshots=(s.equitySnapshots||[]).concat([{id:'new',bkkDate:thaiToday(),at:Date.now(),equity:15000000,confirmed:true,kind:'manual',fx:33}]); re1Cache={}; }")
    after = js(page, snap); newb = js(page, "()=>hf9Budget('fam').base")
    check("a mid-week snapshot does not move this week base; saved plans/trades stored values identical (before/after diff)", before == after and newb == 12000000, {"base": newb})
    check("no console / page errors", not ce and not pe, [ce[:2], pe[:2]])
    b.close()


if __name__ == "__main__":
    with sync_playwright() as pw: run(pw)
    bad = [r for r in results if not r[1]]
    print(f"SUMMARY hf9: {len(results) - len(bad)}/{len(results)}")
    sys.exit(1 if bad else 0)
