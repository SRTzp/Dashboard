#!/usr/bin/env python3
"""TD6a — data half of TD6: Weekend 'Port strategy' step (replaces 'Pick assets for the week') · weekPlan[wk].ports · Sat-picks migration · idea port/type (+ inference, 'check port') · 10-wk average field · COMP teal.
Run: python3 tests/run_tests_td6a.py   (TD6_SHOTS=1 writes docs/screenshots/td6-weekend-{1440,390}.png)"""
from watch_restore import restore_watch
import sys, os, json
from playwright.sync_api import sync_playwright
from re1d_common import js, check, results
import vs1_common as V

SHOT = os.environ.get("TD6_SHOTS")


def week(page):
    js(page, "()=>{ serverConfirmed = true; stateFromServer = true; td3SetMode('w'); todayRefresh(true); }"); page.wait_for_timeout(500)


def weekend(pw, w):
    tag = "[%d]" % w
    b, page, pe = V.today(pw, w, 900 if w > 600 else 844)
    restore_watch(page, 'aiWorkbench')
    try:
        week(page)
        ids = js(page, "()=>td3WeekModel({today:thaiToday()}).items.map(i=>i.id)")   # WK2b: the row is gone from the Overview (the step stays in the model and in the Next step button)
        check(f"{tag} Weekend list has 'Port strategy' (wk_ports) and no 'Pick assets' (wk_assets)", "wk_ports" in ids and "wk_assets" not in ids, ids)
        txt = js(page, "()=>td3WeekModel({today:thaiToday()}).items.find(i=>i.id==='wk_ports').t")
        check(f"{tag} step label reads 'Port strategy'", "Port strategy" in txt and "Pick assets" not in txt, txt)
        ed = js(page, "()=>({ed:!!document.querySelector('[data-td6-ed]'), ports:[...document.querySelectorAll('[data-td6-port]')].map(e=>e.dataset.td6Port), cs:[...document.querySelectorAll('[data-td6-stance=comp] option')].map(o=>o.textContent), ms:[...document.querySelectorAll('[data-td6-stance=mom] option')].map(o=>o.textContent)})")
        check(f"{tag} editor: Compounder · Momentum · Satellite rows; stances Buy first / Add-on / Run · Selective / Bullish", ed["ed"] and ed["ports"] == ["comp", "mom", "sat"] and [x for x in ed["cs"] if x != "Pick…"] == ["Buy first", "Add-on / Run"] and [x for x in ed["ms"] if x != "Pick…"] == ["Selective", "Bullish"], ed)
        if SHOT: V.shot(page, "td6-weekend-%d" % w, full_page=False) if hasattr(V, "shot") else None
        if w == 1440:
            # save blocked without assets
            js(page, "()=>{ td6Draft = null; td6EdSave(); }")
            m = js(page, "()=>document.querySelector('[data-td6-msg]').textContent")
            check(f"{tag} Save without Satellite assets → message, nothing stored", "swing assets" in m and js(page, "()=>td6Ports(wpWeekKey()) === null || !td6Ports(wpWeekKey()).saved"), m)
            js(page, "()=>{ td6EdStance('comp', 'pullback'); td6EdStance('mom', 'riskoff'); td6EdSecAdd('XLP'); td6EdSecAdd('XLRE'); td6EdSecAdd('XLC'); td6EdAssetAdd('XAUUSD'); td6EdAssetAdd('BTCUSD'); td6EdAssetAdd('S50'); td6EdAssetDir('XAUUSD'); td6EdAssetDir('BTCUSD'); td6EdAssetDir('BTCUSD'); }")
            st = js(page, "()=>({assets:td6DraftGet().p.sat.assets, secs:td6DraftGet().p.mom.sectors})")
            check(f"{tag} swing assets max 2 (3rd ignored) · direction cycles ·→↑→↓→·", [a["k"] for a in st["assets"]] == ["XAUUSD", "BTCUSD"] and [a["dir"] for a in st["assets"]] == ["up", "down"] and st["secs"] == ["XLP", "XLRE", "XLC"], st)
            js(page, "()=>{ td6EdBig('k', 'XAUUSD'); td6EdBig('tf', 'Week'); }")
            nl = js(page, "()=>{ const i = document.querySelector('[data-td6-note=comp]'); i.value = 'x'.repeat(120); i.dispatchEvent(new Event('input', {bubbles:true})); return [i.maxLength, td6DraftGet().p.comp.note.length]; }")
            check(f"{tag} note ≤ 90 chars (input maxlength + store trim)", nl[0] == 90 and nl[1] == 90, nl)
            js(page, "()=>td6EdSave()"); page.wait_for_timeout(400)
            sv = js(page, "()=>({p:td6Ports(wpWeekKey()), pick:satWeekPickList(wpWeekKey()), done:td6PortsDone(), row:String(td3WeekModel({today:thaiToday()}).items.find(i=>i.id==='wk_ports').ok)})")
            p = sv["p"] or {}
            check(f"{tag} Save → weekPlan[wk].ports stored (stances · sectors · assets+dir · big move · note) and step ticks", p.get("saved") and p["comp"]["stance"] == "pullback" and p["mom"]["stance"] == "riskoff" and p["mom"]["sectors"] == ["XLP", "XLRE", "XLC"] and [a["k"] for a in p["sat"]["assets"]] == ["XAUUSD", "BTCUSD"] and p["sat"]["big"]["k"] == "XAUUSD" and p["sat"]["big"]["tf"] == "Week" and len(p["comp"]["note"]) == 90 and sv["row"] == "true", sv)
            check(f"{tag} swing assets are mirrored into satWeekPick (Plan / Sat keep working)", sv["pick"] == ["XAUUSD", "BTCUSD"], sv["pick"])
            # reopen: the editor shows the stored plan
            js(page, "()=>{ td6Draft = null; todayRefresh(true); }"); page.wait_for_timeout(300)
            re = js(page, "()=>({c:document.querySelector('[data-td6-stance=comp]').value, a:[...document.querySelectorAll('[data-td6-asset]')].map(e=>e.dataset.td6Asset), s:document.querySelector('[data-td6-save]').textContent})")
            check(f"{tag} editor re-opens from the stored plan ('Update plan ✓')", re["c"] == "pullback" and re["a"] == ["XAUUSD", "BTCUSD"] and "Update" in re["s"], re)
            # 13 weeks → only 12 kept
            js(page, "()=>{ for(let i=1;i<=13;i++){ const d = new Date(2026, 0, i * 7); td6PortsWrite(wpWeekKey(d), c=>{ c.comp.stance = 'riskon'; }); } }")
            n = js(page, "()=>Object.keys(td6WeekPlans()).length")
            check(f"{tag} only the last 12 weeks are kept", n == 12, n)
            # migration of old Sat picks
            js(page, "()=>{ const B = getBook(tdHome()); delete B.settings.weekPlan; delete B.settings.satWeekPick; saveBook(tdHome()); satWeekPickWrite(wpWeekKey(), ['BTCUSD','XAUUSD','S50']); }")
            r1 = js(page, "()=>[td6MigrateSatPicks(), td6Ports(wpWeekKey()).sat.assets.map(a=>a.k + ':' + a.dir)]")
            r2 = js(page, "()=>[td6MigrateSatPicks(), td6Ports(wpWeekKey()).sat.assets.map(a=>a.k)]")
            check(f"{tag} migration: old Sat picks → Swing assets (max 2) once; second run changes nothing", r1[0] is True and r1[1] == ["BTCUSD:null", "XAUUSD:null"] and r2[0] is False and r2[1] == ["BTCUSD", "XAUUSD"], [r1, r2])
            js(page, "()=>{ td6PortsWrite(wpWeekKey(), c=>{ c.sat.assets = [{k:'S50', dir:'up'}]; }); satWeekPickWrite(wpWeekKey(), ['BTCUSD']); }")
            r3 = js(page, "()=>[td6MigrateSatPicks(), td6Ports(wpWeekKey()).sat.assets.map(a=>a.k)]")
            check(f"{tag} migration never overwrites a plan SRTp already made", r3[0] is False and r3[1] == ["S50"], r3)
        ov = js(page, "()=>document.documentElement.scrollWidth - innerWidth")
        check(f"{tag} Weekend: no horizontal overflow", ov <= 0, ov)
        check(f"{tag} Weekend: no page errors", not pe, pe[:3])
    finally:
        b.close()


def ideas(pw):
    b, page, pe = V.today(pw)
    restore_watch(page, 'aiWorkbench')
    tag = "[ideas]"
    try:
        js(page, "()=>{ serverConfirmed = true; stateFromServer = true; }")
        js(page, """()=>{ window.__w = []; ideaCol = ()=>({doc:id=>({set:(p,o)=>{ window.__w.push([id, p]); return Promise.resolve(); }, update:(p)=>{ window.__w.push([id, {user:Object.fromEntries(Object.entries(p).map(([k,v])=>[k.replace('user.',''), v]))}]); return Promise.resolve(); }})}); ideaLoaded = true; ideaSrvOk = true; ideaErr = null;
          const mk = (id, o)=>({id, idea:{schema:'idea@1', id, name:id, candidates:(o.t||[]).map(s=>({sym:s})), user_notes:{tickers:[]}}, log:[], user:Object.assign({status:null, pick:{}, cand:{}, gaps:{}, updated_at:'', snoozeTo:null, done:false, port:'', type:'', portChk:false}, o.u||{})});
          ideaList = [mk('theme-macro', {t:[]}), mk('gold', {t:['XAUUSD']}), mk('nvda-plan', {t:['NVDA']}), mk('keep', {t:['AAPL'], u:{port:'sat', type:'bigmove'}}), mk('mixed', {t:['XAUUSD','NVDA']})];
          tradeList = [{id:'t1', kind:'trade', ai:null, me:{asset_hint:'XAUUSD'}, log:[], user:{status:'draft', product:'', ack:{}, sat_key:'XAUUSD', week:'', expires:'', plan_id:'', updated_at:'', snoozeTo:null, done:false, port:'', type:'', portChk:false}},
                       {id:'t2', kind:'trade', ai:null, me:{asset_hint:'KOSPI'}, log:[], user:{status:'draft', product:'', ack:{}, sat_key:'', week:'', expires:'', plan_id:'', updated_at:'', snoozeTo:null, done:false, port:'', type:'', portChk:false}}];
          window.td6HasPlan = s=>s === 'NVDA'; window.td6IsComp = s=>s === 'GOOGL'; }""")
        n1 = js(page, "()=>td6IdeasMigrate()")
        got = js(page, "()=>Object.fromEntries(td6IdeaAll().map(d=>[d.id, [d.user.port, d.user.type, d.user.portChk]]))")
        check(f"{tag} inference: theme without stocks → general/view · XAU → sat · stock with plan → mom/trade · trade idea with asset → sat/trade", got["theme-macro"] == ["general", "view", False] and got["gold"] == ["sat", "view", False] and got["nvda-plan"] == ["mom", "trade", False] and got["t1"] == ["sat", "trade", False], got)
        check(f"{tag} unsure → 'check port' flag (mixed Sat + stock · trade idea with unknown asset)", got["mixed"][2] is True and got["t2"][2] is True, got)
        check(f"{tag} an idea that already has port/type is left alone", got["keep"] == ["sat", "bigmove", False] and not any(w[0] == "keep" for w in js(page, "()=>window.__w")), got["keep"])
        n2 = js(page, "()=>td6IdeasMigrate()"); w2 = js(page, "()=>window.__w.length")
        check(f"{tag} migration is idempotent (second run writes nothing)", n1 == 6 and n2 == 0 and w2 == 6, [n1, n2, w2])
        js(page, "()=>{ switchTab('watch'); wlSetView('idea'); renderWatchlist(); }"); page.wait_for_timeout(500)
        chip = js(page, "()=>({ports:[...document.querySelectorAll('[data-td6-iport]')].length, chk:[...document.querySelectorAll('[data-td6-chkc]')].length})")
        check(f"{tag} idea rows show the port tag and a 'check port' chip where unsure", chip["ports"] >= 1, chip)
        js(page, "()=>{ ideaSel = 'mixed'; ideaKind = 'all'; renderWatchlist(); }"); page.wait_for_timeout(400)
        bar = js(page, "()=>({bar:!!document.querySelector('[data-td6-pt]'), chk:!!document.querySelector('[data-td6-chk]')})")
        check(f"{tag} idea detail: Port + Type dropdowns and a 'check port ✓' button", bar["bar"] and bar["chk"], bar)
        js(page, "()=>td6IdeaSet('mixed', 'port', 'mom')")
        u = js(page, "()=>td6IdeaAll().find(d=>d.id==='mixed').user")
        check(f"{tag} choosing a port clears the check flag", u["port"] == "mom" and u["portChk"] is False, u)
        js(page, "()=>{ ideaNewOpen(); }"); page.wait_for_timeout(200)
        f = js(page, "()=>({port:[...document.querySelectorAll('#td6NewPort option')].map(o=>o.value), type:[...document.querySelectorAll('#td6NewType option')].map(o=>o.value), first:document.querySelector('#ltModal .f').hasAttribute('data-td6-new')})")
        check(f"{tag} new idea form: Port + Type dropdowns come first", f["port"] == ["comp", "mom", "sat", "general"] and f["type"] == ["view", "trade", "bigmove"] and f["first"], f)
        js(page, "()=>{ document.getElementById('td6NewPort').value = 'comp'; document.getElementById('td6NewType').value = 'trade'; document.getElementById('ideaNewName').value = 'My test idea'; document.getElementById('ideaNewIdea').value = 'one sentence'; ideaNewSave(); }")
        w = js(page, "()=>window.__w[window.__w.length - 1]")
        check(f"{tag} new idea stores the chosen port/type in its user part", w[1]["user"]["port"] == "comp" and w[1]["user"]["type"] == "trade", w)
        check(f"{tag} no page errors", not pe, pe[:3])
    finally:
        b.close()


def misc(pw):
    b, page, pe = V.today(pw)
    restore_watch(page, 'aiWorkbench')
    tag = "[misc]"
    try:
        r = js(page, "()=>({teal:getComputedStyle(document.documentElement).getPropertyValue('--port-comp').trim(), rel:(function(){ const o = cp1Rel({ticker:'ZZZZ', market:'US'}); return [o.ma10, o.vs10]; })()})")
        check(f"{tag} COMP teal = #187566 (4.5:1 on white and on its tint)", r["teal"] == "#187566", r)
        check(f"{tag} 10-wk average: null until the prices job writes ma50 (never a made-up number)", r["rel"] == [None, None], r)
        js(page, "()=>{ pxAuto = pxAuto || {}; pxAuto['ZZZZ'] = {rs:{last:110, ma200:100, ma50:105, vsMa50:0.0476}}; }")
        r2 = js(page, "()=>{ const o = cp1Rel({ticker:'ZZZZ', market:'US'}); return [o.ma10, o.vs10]; }")
        check(f"{tag} 10-wk average shows when the job wrote it", r2[0] == 105 and abs(r2[1] - 0.0476) < 1e-6, r2)
    finally:
        b.close()


if __name__ == "__main__":
    with sync_playwright() as pw:
        weekend(pw, 1440); weekend(pw, 390); ideas(pw); misc(pw)
    bad = [r for r in results if not r[1]]
    print("SUMMARY td6a: %d checks, %d failing" % (len(results), len(bad)))
    for r in bad: print("FAIL", r[0])
    sys.exit(1 if bad else 0)
