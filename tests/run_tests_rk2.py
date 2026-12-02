#!/usr/bin/env python3
"""RK2 — Risk per idea: ONE SET PER ACCOUNT (docs/briefs/RK2-brief.md · mockup docs/mockups/rk2-mockup.html).
Fixture: Main week-start equity 5,000,000 · FAM 15,000,000.
(1) migration: flat RK1 set -> both accounts equal, FAM Sat seeded 0.40 once · second sync / reload changes nothing · absent store · 3rd account = own column with defaults
(2) money: FAM Sat 0.40 = 60,000 and Main Sat 0.25 = 12,500 in Place order · Plan card · Port room · Today tooltip · Settings line; changing one account never moves the other
(3) Compounder / Momentum per account · Sat week / month limits 4x / 16x of that account's Sat %
(4) saved plans identical before/after · sizing rounds down, risk <= budget
(5) Settings card at 1440 + 390: no overflow, no ellipsis, tap >= 44 px; screenshots tests/screenshots/rk2-settings-{1440,390}.png
Run: python3 tests/run_tests_rk2.py"""
import lib_phase39 as _P39
if __name__ == "__main__": _P39.TD6B_LEGACY = True   # TD6c: this suite checks the pre-TD6 Daily layout (dev hook dash.td6bLegacy) — see tests/TD6_retired.md
import sys, os, json
from playwright.sync_api import sync_playwright
from re1d_common import js, launch, check, results
import run_tests_lrf as LF
import hf5_common as H
import re1c_common as K

HERE = os.path.dirname(os.path.abspath(__file__)); SHOTS = os.path.join(HERE, "screenshots"); os.makedirs(SHOTS, exist_ok=True)
FLAT = {"compTotal": 1.2, "compFirst": 0.6, "mom": 0.5, "sat": 0.25}
BY = "()=>{ const S=sh(); S.riskPerIdea={byAcct:{main:{compTotal:1,compFirst:0.5,mom:0.4,sat:0.25}, fam:{compTotal:1,compFirst:0.5,mom:0.4,sat:0.40}}}; rk1Sync(S); re1Cache={}; }"
POL = "(a)=>{ const P=RiskEngine.policyFor(a); return {tot:P.comp.totalCapPct, first:P.comp.pilotPct, mom:P.mom.rptPct, sat:P.sat.stepRpt[0], satW:P.sat.weeklyPct, satM:P.sat.monthlyPct}; }"


def near(a, b, e=1e-6): return a is not None and abs(a - b) < e


def migration(pw):
    d = K.doc_c(equity=5000000, fam_equity=15000000)
    b, page, ce, pe = launch(pw, 1440, 900, d=d, c=LF.cards_today())
    try:
        LF.today(page)
        js(page, "()=>{ const S=sh(); S.riskPerIdea = %s; rk1Sync(S); re1Cache={}; }" % json.dumps(FLAT))
        m, f = js(page, POL, "main"), js(page, POL, "fam")
        check("1 flat RK1 set -> MAIN keeps it (1.2 / 0.6 / 0.5 / 0.25)", near(m["tot"], 1.2) and near(m["first"], 0.6) and near(m["mom"], 0.5) and near(m["sat"], 0.25), m)
        check("1 flat RK1 set -> FAM equal except Sat seeded 0.40", near(f["tot"], 1.2) and near(f["first"], 0.6) and near(f["mom"], 0.5) and near(f["sat"], 0.40), f)
        check("1 Sat limits = 4x / 16x of each account's own Sat %", near(m["satW"], 1.0) and near(m["satM"], 4.0) and near(f["satW"], 1.6) and near(f["satM"], 6.4), [m, f])
        check("1 migration is read-time: nothing written to the store", js(page, "()=>sh().riskPerIdea") == FLAT, js(page, "()=>sh().riskPerIdea"))
        js(page, "()=>{ rk1Sig=''; rk1Sync(); re1Cache={}; }")
        check("1 second sync / load changes nothing", js(page, POL, "main") == m and js(page, POL, "fam") == f)
        # save from Settings -> byAcct, then the user's own FAM value (0.30) is never re-seeded
        js(page, "()=>{ serverConfirmed = true; stateFromServer = true; openSettings(); const s=document.getElementById('ps1Sec'); if(s) s.open=true; }"); page.wait_for_timeout(400)
        check("1 Settings shows MAIN 0.25 and FAM 0.40 (the seed)", js(page, "()=>[document.getElementById('rk2_main_sat').value, document.getElementById('rk2_fam_sat').value]") == ["0.25", "0.40"])
        page.fill("#rk2_fam_sat", "0.30"); page.wait_for_timeout(100); page.click("#setSaveBtn"); page.wait_for_timeout(500)
        st = js(page, "()=>sh().riskPerIdea")
        check("1 Save -> riskPerIdea.byAcct {main, fam} (own set each)", st and "byAcct" in st and st["byAcct"]["main"] == FLAT and st["byAcct"]["fam"]["sat"] == 0.3 and st["byAcct"]["fam"]["mom"] == 0.5, st)
        js(page, "()=>{ rk1Sig=''; rk1Sync(); re1Cache={}; }")
        check("1 reload after Save: FAM Sat stays 0.30 (seed is one-time) · MAIN 0.25", near(js(page, POL, "fam")["sat"], 0.30) and near(js(page, POL, "main")["sat"], 0.25))
        # absent store -> defaults, FAM Sat 0.40 seed
        js(page, "()=>{ delete sh().riskPerIdea; rk1Sig=''; rk1Sync(); re1Cache={}; }")
        m, f = js(page, POL, "main"), js(page, POL, "fam")
        check("1 no stored set: MAIN defaults 1.00 / 0.50 / 0.40 / 0.20 · FAM Sat 0.40", near(m["tot"], 1) and near(m["first"], .5) and near(m["mom"], .4) and near(m["sat"], .2) and near(f["sat"], .4) and near(f["mom"], .4), [m, f])
        # a 3rd account gets its own column + defaults
        js(page, "()=>{ acctList.push({id:'x3', name:'Third', ports:ACCT_PORT_KEYS.slice()}); rk1Sig=''; rk1Sync(); re1Cache={}; openSettings(); document.getElementById('ps1Sec').open=true; }"); page.wait_for_timeout(400)
        cols = js(page, "()=>({heads:[...document.querySelectorAll('[data-rk2-head]')].map(e=>e.getAttribute('data-rk2-head')), vals:['compTotal','compFirst','mom','sat'].map(k=>document.getElementById('rk2_x3_'+k).value), pol: RiskEngine.policyFor('x3').sat.stepRpt[0]})")
        check("1 3rd account: own column with default values (1.00 / 0.50 / 0.40 / 0.20), no FAM seed", cols["heads"] == ["main", "fam", "x3"] and cols["vals"] == ["1.00", "0.50", "0.40", "0.20"] and near(cols["pol"], 0.2), cols)
        check("1 no page errors", not pe, pe[:2])
    finally:
        b.close()


def money(pw):
    d = K.doc_c(equity=5000000, fam_equity=15000000)
    b, page, ce, pe = launch(pw, 1440, 900, d=d, c=LF.cards_today())
    try:
        js(page, "()=>{ window.prompt=(m,d)=>String(d); }")
        LF.today(page)
        js(page, BY)
        js(page, "()=>satWeekPickWrite(wpWeekKey(), ['XAUUSD','BTCUSD','S50','BRENT'])")
        fam, mn = js(page, "()=>hf9Budget('fam')"), js(page, "()=>hf9Budget('main')")
        check("2 FAM base 15,000,000 · Sat 0.40 = 60,000 · Mom 60,000 · Comp 150,000 (first 75,000)", fam and fam["base"] == 15000000 and near(fam["sat"]["money"], 60000) and near(fam["mom"]["money"], 60000) and near(fam["comp"]["money"], 150000) and near(fam["comp"]["firstMoney"], 75000), fam)
        check("2 Main base 5,000,000 · Sat 0.25 = 12,500 · Mom 20,000 · Comp 50,000", mn and mn["base"] == 5000000 and near(mn["sat"]["money"], 12500) and near(mn["mom"]["money"], 20000) and near(mn["comp"]["money"], 50000), mn)
        # engine limits per account
        lim = js(page, "()=>{ const f=re1L('fam'), m=re1L('main'); return {fw:f.sat.budget.weekCap, fm:f.sat.budget.monthCap, mw:m.sat.budget.weekCap, mm:m.sat.budget.monthCap, fmo:f.mom.chk.money && f.mom.chk.money.weekCap, mmo:m.mom.chk.money && m.mom.chk.money.weekCap}; }")
        check("3 Sat week/month limits: FAM 1.6% / 6.4% of 15M · Main 1.0% / 4.0% of 5M", near(lim["fw"], 240000) and near(lim["fm"], 960000) and near(lim["mw"], 50000) and near(lim["mm"], 200000), lim)
        check("3 Momentum weekly limit 4 x 0.40% per account: FAM 240,000 · Main 80,000", near(lim["fmo"], 240000) and near(lim["mmo"], 80000), lim)
        # Place order sheet (FAM Sat)
        H.mk(page, "t1", "XAUUSD", "Long", pb_acct="fam")
        js(page, "(id)=>{ pb2PlaceOpen(id); }", "t1"); page.wait_for_timeout(400)
        js(page, "()=>{ const d=document.querySelector('[data-ef-more]'); if(d) d.open=true; }")
        sheet = js(page, "()=>{ const e=document.getElementById('bdPop'); return e ? e.innerText : '' }")
        check("2 Place order (FAM Sat) shows ฿60,000", "฿60,000" in sheet, sheet[-300:])
        js(page, "()=>bdPopClose()")
        H.mk(page, "t2", "XAUUSD", "Long", pb_acct="main")
        js(page, "(id)=>{ pb2PlaceOpen(id); }", "t2"); page.wait_for_timeout(400)
        js(page, "()=>{ const d=document.querySelector('[data-ef-more]'); if(d) d.open=true; }")
        sheet = js(page, "()=>{ const e=document.getElementById('bdPop'); return e ? e.innerText : '' }")
        check("2 Place order (Main Sat) shows ฿12,500 and not ฿60,000", "฿12,500" in sheet and "฿60,000" not in sheet, sheet[-300:])
        js(page, "()=>bdPopClose()")
        js(page, "()=>{ switchTab('today'); todayRefresh(true); }"); page.wait_for_timeout(400)
        ttl = js(page, "()=>[...document.querySelectorAll('[data-re2-chip=sat]')].map(e=>e.title)")
        check("2 Today SAT chip tooltips: FAM ฿60,000 · Main ฿12,500", any("Budget per idea ฿60,000" in t for t in ttl) and any("Budget per idea ฿12,500" in t for t in ttl), ttl)
        js(page, "()=>{ switchTab('port'); }"); page.wait_for_timeout(500)
        port = js(page, "()=>[...document.querySelectorAll('[data-re1-port]')].map(e=>e.innerText.replace(/\\s+/g,' '))")
        fb = [p for p in port if "15,000,000" in p]; mb = [p for p in port if "5,000,000" in p and "15,000,000" not in p]
        check("2 Port risk room FAM: Sat 0.4% = ฿60,000 · week 1.6%", fb and "0.4% = ฿60,000" in fb[0] and "of 1.6%" in fb[0], port)
        check("2 Port risk room Main: Sat 0.25% = ฿12,500 · week 1%", mb and "0.25% = ฿12,500" in mb[0] and "of 1%" in mb[0], port)
        js(page, "()=>{ switchTab('plan'); bdRender(); }"); page.wait_for_timeout(300)
        r1 = js(page, "(id)=>{ const it=bdById(id); const pv=posView(it); return pvRowsFor(it,pv).filter(r=>r[0]==='Budget') }", "t1")
        r2 = js(page, "(id)=>{ const it=bdById(id); const pv=posView(it); return pvRowsFor(it,pv).filter(r=>r[0]==='Budget') }", "t2")
        check("2 Plan card Budget row: FAM ฿60,000 · Main ฿12,500", r1 and "฿60,000" in r1[0][1] and r2 and "฿12,500" in r2[0][1], [r1, r2])
        js(page, "()=>{ openSettings(); document.getElementById('ps1Sec').open=true; }"); page.wait_for_timeout(500)
        mon = js(page, "()=>Object.fromEntries([...document.querySelectorAll('[data-rk2-mon]')].map(e=>[e.getAttribute('data-rk2-mon'), e.textContent.trim()]))")
        base = js(page, "()=>Object.fromEntries([...document.querySelectorAll('[data-rk2-base]')].map(e=>[e.getAttribute('data-rk2-base'), e.textContent.trim()]))")
        check("2 Settings lines: Sat FAM = ฿60,000 · week max 1.6% / Main = ฿12,500 · week max 1.0%", "= ฿60,000 · week max 1.6%" == mon["fam|sat"] and "= ฿12,500 · week max 1.0%" == mon["main|sat"], mon)
        check("3 Settings lines: Compounder / Momentum per account", mon["main|comp"] == "= ฿50,000 · first ฿25,000" and mon["fam|comp"] == "= ฿150,000 · first ฿75,000" and mon["main|mom"] == "= ฿20,000" and mon["fam|mom"] == "= ฿60,000", mon)
        check("2 header base: MAIN ฿5.0M · FAM ฿15.0M", "5.0M" in base["main"] and "15.0M" in base["fam"], base)
        # live while typing: FAM Sat -> 0.20 moves FAM only
        page.fill("#rk2_fam_sat", "0.20"); page.wait_for_timeout(150)
        mon2 = js(page, "()=>Object.fromEntries([...document.querySelectorAll('[data-rk2-mon]')].map(e=>[e.getAttribute('data-rk2-mon'), e.textContent.trim()]))")
        check("2 typing FAM Sat 0.20 updates FAM line live (฿30,000 · 0.8%) and leaves every Main line alone", mon2["fam|sat"] == "= ฿30,000 · week max 0.8%" and all(mon2[k] == mon[k] for k in mon if k.startswith("main|")), mon2)
        page.fill("#rk2_main_mom", "0.60"); page.wait_for_timeout(150)
        mon3 = js(page, "()=>Object.fromEntries([...document.querySelectorAll('[data-rk2-mon]')].map(e=>[e.getAttribute('data-rk2-mon'), e.textContent.trim()]))")
        check("2 typing Main Momentum 0.60 -> ฿30,000 and FAM Momentum unchanged", mon3["main|mom"] == "= ฿30,000" and mon3["fam|mom"] == mon["fam|mom"], mon3)
        # saving FAM / Main separately: the other account's engine numbers do not move
        page.click("#setSaveBtn"); page.wait_for_timeout(500)
        f2, m2 = js(page, "()=>hf9Budget('fam')"), js(page, "()=>hf9Budget('main')")
        check("2 after Save FAM Sat ฿30,000 / FAM Mom ฿60,000 unchanged · Main Mom ฿30,000 / Main Sat ฿12,500 unchanged", near(f2["sat"]["money"], 30000) and near(f2["mom"]["money"], 60000) and near(m2["mom"]["money"], 30000) and near(m2["sat"]["money"], 12500), [f2, m2])
        check("5 no console / page errors", not ce and not pe, [ce[:2], pe[:2]])
    finally:
        b.close()


def plans(pw):
    d = K.doc_c(equity=5000000, fam_equity=15000000)
    b, page, ce, pe = launch(pw, 1440, 900, d=d, c=LF.cards_today())
    try:
        js(page, "()=>{ window.prompt=(m,d)=>String(d); }")
        LF.today(page); js(page, BY)
        js(page, "()=>satWeekPickWrite(wpWeekKey(), ['XAUUSD','BTCUSD','S50','BRENT'])")
        for asset, bias in (("XAUUSD", "Long"), ("S50", "Long"), ("BTCUSD", "Short")):
            H.mk(page, "t_" + asset, asset, bias, pb_acct="fam")
            r = js(page, "(id)=>{ const i=sat7dIdea(id); const c=pb2Calc(i,pb2AcctOf(i)); const m=c.c&&c.c.re1; return m?{money:m.money, qty:m.qty}:null }", "t_" + asset)
            step = js(page, "(id)=>{ const i=sat7dIdea(id); const c=pb2Calc(i,pb2AcctOf(i)); const z=c.c.re1.sizing; return z&&z.qty>0 ? z.actualRisk/z.qty : null }", "t_" + asset)
            check("4 FAM %s sized: 0 < risk <= 60,000" % asset, r and 0 < r["money"] <= 60000 + 1e-6, r)
            if r and step: check("4 FAM %s rounded DOWN (one more unit would break the budget)" % asset, r["money"] + step > 60000 - 1e-6 or r["qty"] < 1, {"r": r, "unit": step})
        H.mk(page, "m1", "XAUUSD", "Long", pb_acct="main")
        r = js(page, "(id)=>{ const i=sat7dIdea(id); const c=pb2Calc(i,pb2AcctOf(i)); const m=c.c&&c.c.re1; return m?{money:m.money, qty:m.qty}:null }", "m1")
        check("4 Main XAUUSD sized: 0 < risk <= 12,500", r and 0 < r["money"] <= 12500 + 1e-6, r)
        snap = "()=>JSON.stringify({ideas:(satIdeasList||[]).map(i=>[i.id,i.entry,i.sl,i.tp,i.accts]), cards:(coreCardsList||[]).map(c=>[c.id,c.plan,c.lots]), trades:Object.keys(acctBooks||{}).map(k=>[k,(acctBooks[k].trades||[]).map(t=>[t.id,t.qty,t.entry,t.sl])])})"
        before = js(page, snap)
        js(page, "()=>{ const S=sh(); S.riskPerIdea={byAcct:{main:{compTotal:1.5,compFirst:0.7,mom:0.6,sat:0.40}, fam:{compTotal:0.5,compFirst:0.5,mom:0.2,sat:0.10}}}; rk1Sync(S); re1Cache={}; }")
        after = js(page, snap)
        check("4 saved plans / holdings / trades identical before and after a risk change", before == after)
        f = js(page, "()=>hf9Budget('fam')")
        check("4 new numbers follow the new per-account set (FAM Sat 0.10 = 15,000)", near(f["sat"]["money"], 15000), f)
        check("5 no console / page errors", not ce and not pe, [ce[:2], pe[:2]])
    finally:
        b.close()


def layout(pw, w, h):
    tag = "[%s]" % w
    d = K.doc_c(equity=5000000, fam_equity=15000000)
    b, page, ce, pe = launch(pw, w, h, d=d, c=LF.cards_today())
    try:
        LF.today(page); js(page, BY)
        js(page, "()=>{ serverConfirmed = true; stateFromServer = true; openSettings(); const s=document.getElementById('ps1Sec'); s.open=true; s.scrollIntoView({block:'start'}); }"); page.wait_for_timeout(500)
        page.add_style_tag(content="@media (max-width:600px){#tabsMain{display:none!important}}")
        ov = js(page, "()=>document.documentElement.scrollWidth - innerWidth")
        check(f"{tag} 5 Settings: no horizontal overflow", ov <= 0, ov)
        g = js(page, """()=>{ const host=document.querySelector('[data-rk1]'); const hr=host.getBoundingClientRect(); const els=[...host.querySelectorAll('input,.rk2-mon,.rk2-lab,.rk2-who,.rk2-h-a')].filter(e=>e.getClientRects().length);
          const out=els.filter(e=>{const r=e.getBoundingClientRect(); return r.right>hr.right+0.5||r.left<hr.left-0.5||(e.scrollWidth>e.clientWidth+1&&e.tagName!=='INPUT')}).map(e=>e.className||e.tagName);
          const ell=[...host.querySelectorAll('*')].filter(e=>e.getClientRects().length&&getComputedStyle(e).textOverflow==='ellipsis').length;
          return {out, ell, dots: host.innerText.includes('…'), inputs:[...host.querySelectorAll('input')].map(e=>Math.round(e.getBoundingClientRect().height)), n:host.querySelectorAll('input').length}; }""")
        check(f"{tag} 5 nothing cut (no overflow inside the card) · no ellipsis · no '…' text", not g["out"] and g["ell"] == 0 and not g["dots"], g)
        check(f"{tag} 5 8 boxes (2 accounts x Compounder 2 + Momentum + Sat)", g["n"] == 8, g)
        if w <= 600:
            check(f"{tag} 5 every box tap height >= 44px", min(g["inputs"]) >= 44, g["inputs"])
            lay = js(page, "()=>({head: !![...document.querySelectorAll('.rk2-head')].find(e=>e.getClientRects().length), who:[...document.querySelectorAll('.rk2-row[data-rk2-row=sat] .rk2-who')].map(e=>e.innerText.trim()), sub:(document.querySelector('[data-rk2-sub]')||{}).innerText})")
            check(f"{tag} 5 phone: account inline (M MAIN / F FAM), no column header, base line shown", not lay["head"] and len(lay["who"]) == 2 and "MAIN" in lay["who"][0] and "FAM" in lay["who"][1] and "5.0M" in (lay["sub"] or "") and "15.0M" in (lay["sub"] or ""), lay)
        else:
            lay = js(page, "()=>({cols:[...document.querySelectorAll('[data-rk2-head]')].map(e=>Math.round(e.getBoundingClientRect().left)), cells:[...document.querySelectorAll('.rk2-row[data-rk2-row=sat] .rk2-cell')].map(e=>Math.round(e.getBoundingClientRect().left))})")
            check(f"{tag} 5 desktop: MAIN | FAM columns line up with their boxes", len(lay["cols"]) == 2 and all(abs(a - c) <= 2 for a, c in zip(lay["cols"], lay["cells"])), lay)
        js(page, "()=>{ window.__hid=[]; const k=document.querySelector('[data-rk1]'); document.querySelectorAll('#setOverlay *').forEach(e=>{ const p=getComputedStyle(e).position; if((p==='sticky'||p==='fixed') && !e.contains(k)){ window.__hid.push([e,e.style.visibility]); e.style.visibility='hidden'; } }); k.scrollIntoView({block:'start'}); }")   # screenshot only: hide the sticky header / Save bar
        page.wait_for_timeout(200)
        page.locator("[data-rk1]").screenshot(path=os.path.join(SHOTS, "rk2-settings-%d.png" % w))
        js(page, "()=>{ (window.__hid||[]).forEach(x=>{ x[0].style.visibility=x[1]; }); }")
        check(f"{tag} no page errors", not pe, pe[:2])
    finally:
        b.close()


if __name__ == "__main__":
    with sync_playwright() as pw:
        migration(pw); money(pw); plans(pw); layout(pw, 1440, 900); layout(pw, 390, 844)
    bad = [r for r in results if not r[1]]
    print("SUMMARY rk2: %d checks, %d failing" % (len(results), len(bad)))
    for r in bad: print("FAIL", r[0])
    sys.exit(1 if bad else 0)
