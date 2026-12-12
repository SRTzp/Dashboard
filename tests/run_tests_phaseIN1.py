#!/usr/bin/env python3
"""IN1 — one place per number (docs/briefs/IN1-brief.md). Equity is typed only in the weekly Equity snapshot sheet (Total + optional split).
Settings shows it read-only; port money without a split = allocation cap % x Total (shown with ≈); loss limits are automatic 2x / 4x / 16x of Sat %.
Run: python3 tests/run_tests_phaseIN1.py"""
import lib_phase39 as _P39
import sys, os, re, json
from playwright.sync_api import sync_playwright
from re1d_common import js, launch, check, results
import run_tests_lrf as LF
import re1c_common as K

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
OPEN = "()=>{ serverConfirmed = true; stateFromServer = true; re1Cache={}; openSettings(); const s=document.getElementById('ps1Sec'); if(s) s.open=true; }"
SAT_SET = "(v)=>{ const S=sh(); S.riskPerIdea={compTotal:1,compFirst:0.5,mom:0.4,sat:v}; rk1Sync(S); re1Cache={}; }"


def sheet_rows(page):
    return js(page, "()=>[...document.querySelectorAll('[data-aw1-snap-row]')].map(r=>({id:r.dataset.aw1SnapRow, due:r.dataset.due, split:!!r.querySelector('[data-in1-split-det]')}))")


def run(pw, w, h, tag):
    d = K.doc_c(equity=5000000, fam_equity=15000000)
    for a in d["books"].values(): a["settings"]["equitySnapshots"][0]["bkkDate"] = "2026-09-21"   # last week → both accounts are due in the sheet
    b, page, ce, pe = launch(pw, w, h, d=d, c=LF.cards_today())
    js(page, "()=>{ window.prompt=(m,dd)=>String(dd); }")
    js(page, "(v)=>{ const S=sh(); S.riskPerIdea={compTotal:1,compFirst:0.5,mom:0.4,sat:0.4}; rk1Sync(S); re1Cache={}; }")
    js(page, OPEN); page.wait_for_timeout(500)
    # 1 · removed inputs are absent; read-only equity line shows the snapshot
    ids = js(page, "()=>['sCore','sSatB','sStrategicCash'].filter(i=>document.getElementById(i))")
    check(f"{tag} removed boxes absent (Core ฿ · Sat $ · Strategic Cash ฿)", ids == [], ids)
    line = js(page, "()=>(document.querySelector('[data-in1-eqline]')||{}).innerText||''")
    check(f"{tag} equity line = snapshot totals (M ฿5.0M · F ฿15.0M)", "5.0M" in line and "15.0M" in line, line)
    check(f"{tag} no split yet → no split line", js(page, "()=>document.querySelectorAll('[data-in1-splitline]').length") == 0)
    lbl = js(page, "()=>(document.querySelector('[data-pool-block] label')||{}).innerText||''")
    hint = js(page, "()=>(document.getElementById('poolHint')||{}).innerText||''")
    check(f"{tag} 'Pools %' renamed 'Allocation caps %' + helper, no ฿ pool hint", "Allocation caps %" in lbl and "max per port, not risk" in lbl and "฿" not in hint, [lbl, hint])
    pools = js(page, "()=>['sPoolW','sPoolL','sPoolS'].map(i=>+document.getElementById(i).value)")
    check(f"{tag} same stored values (50 / 30 / 20)", pools == [50, 30, 20], pools)
    # 2 · Update › opens the sheet
    js(page, "()=>document.querySelector('[data-in1-update]').click()"); page.wait_for_timeout(400)
    rows = sheet_rows(page)
    check(f"{tag} Update › opens the snapshot sheet with a split (✎) per account", len(rows) >= 2 and all(r["split"] for r in rows), rows)
    if w >= 1000:
        tp = js(page, "()=>[...document.querySelectorAll('[data-in1-split-det] summary')].map(s=>s.getBoundingClientRect().height)")
        check(f"{tag} ✎ split summary tap height >= 40px", tp and min(tp) >= 40, tp)
    # 3 · invalid split → amber line + Confirm disabled; valid split → saved
    js(page, "()=>{ document.querySelectorAll('[data-in1-split-det]').forEach(d=>d.open=true); }")
    js(page, """()=>{ const set=(id,v)=>{ const e=document.getElementById(id); e.value=v; e.dispatchEvent(new Event('input',{bubbles:true})); };
        set('aw1SnC_fam','10,000,000'); set('aw1SnS_fam','2,000,000'); set('aw1SnH_fam','2,000,000'); }""")
    warn = js(page, "()=>{ const w=document.getElementById('aw1SnW_fam'); return {t:w.textContent, vis:w.style.display!=='none', dis:(document.querySelector('[data-aw1-confirm=\"fam\"]')||{}).disabled, all:(document.getElementById('aw1SnAll')||{}).disabled}; }")
    check(f"{tag} split != Total → amber 'Split = ฿14,000,000, Total = ฿15,000,000' and Confirm disabled", warn["vis"] and "Split = ฿14,000,000, Total = ฿15,000,000" in warn["t"] and warn["dis"] is True and warn["all"] is True, warn)
    js(page, "()=>{ const e=document.getElementById('aw1SnH_fam'); e.value='3,000,000'; e.dispatchEvent(new Event('input',{bubbles:true})); }")
    ok = js(page, "()=>{ const w=document.getElementById('aw1SnW_fam'); return {vis:w.style.display!=='none', dis:(document.querySelector('[data-aw1-confirm=\"fam\"]')||{}).disabled}; }")
    check(f"{tag} split = Total (±฿1) → no warning, Confirm enabled", not ok["vis"] and not ok["dis"], ok)
    js(page, "()=>aw1SnapOne('fam')"); page.wait_for_timeout(400)
    saved = js(page, "()=>{ const s=in1Snap(getBook('fam').settings); return s && s.split; }")
    check(f"{tag} valid split saved on the snapshot (Core 10M · Sat 2M · Cash 3M, Total unchanged)", saved == {"core": 10000000, "sat": 2000000, "cash": 3000000} and js(page, "()=>in1Snap(getBook('fam').settings).equity") == 15000000, saved)
    js(page, "()=>coreSheetClose()")
    sp = js(page, "()=>(document.querySelector('[data-in1-splitline=\"fam\"]')||{}).innerText||''")
    check(f"{tag} Settings shows the split: 'F: Core ฿10.0M · Sat ฿2.0M · Cash ฿3.0M'", "Core ฿10.0M" in sp and "Sat ฿2.0M" in sp and "Cash ฿3.0M" in sp, sp)
    # 4 · risk numbers use Total only (same Total → same numbers; split / capital / pools never move them)
    r1 = js(page, "()=>JSON.stringify(hf9Budget('fam'))")
    js(page, "()=>{ const s=getBook('fam').settings; s.capital={core:1,satB:2}; s.strategicCash=3; s.pools={winner:10,ladder:10,sat:80,reviewed:true}; re1Cache={}; }")
    r2 = js(page, "()=>JSON.stringify(hf9Budget('fam'))")
    check(f"{tag} risk budget identical with the same Total (old capital fields / pools ignored)", r1 == r2 and json.loads(r1)["base"] == 15000000, [r1[:120], r2[:120]])
    # 5 · port money: split → exact; none → cap % x Total with ≈
    pm = js(page, "()=>({fc:in1PortTHB('fam','core'), fs:in1PortTHB('fam','satB'), mc:in1PortTHB('main','core'), ms:in1PortTHB('main','satB')})")
    check(f"{tag} FAM (split) port money exact: Core 10M · Sat 2M, no ≈", pm["fc"]["thb"] == 10000000 and pm["fs"]["thb"] == 2000000 and not pm["fc"]["est"] and not pm["fs"]["est"], pm)
    js(page, "()=>{ const s=getBook('main').settings; s.pools={winner:50,ladder:30,sat:20,reviewed:true}; }")
    pm = js(page, "()=>({mc:in1PortTHB('main','core'), ms:in1PortTHB('main','satB')})")
    check(f"{tag} Main (no split) = cap % x Total: Core (50+30)% = 4.0M · Sat 20% = 1.0M · est", pm["mc"]["thb"] == 4000000 and pm["ms"]["thb"] == 1000000 and pm["mc"]["est"] and pm["ms"]["est"], pm)
    js(page, "()=>{ switchTab('mix'); renderPortfolioMix(); }"); page.wait_for_timeout(500)
    flags = js(page, "()=>({mainCore:ln3Holdings('sym',['main'],'core').est, famCore:ln3Holdings('sym',['fam'],'core').est, mainSat:ln3Holdings('sym',['main'],'satB').est, famSat:ln3Holdings('sym',['fam'],'satB').est})")
    check(f"{tag} Port page data: Main (no split) estimated, FAM (split) exact", flags["mainCore"] is True and flags["mainSat"] is True and flags["famCore"] is False and flags["famSat"] is False, flags)
    est = js(page, """()=>{ const h=document.createElement('div'); h.innerHTML='<div id="t_c"></div><div id="t_l"></div>'; document.body.appendChild(h);
        renderPieChart('t_c','t_l',Object.assign([{label:'AAA',value:50},{label:'Cash',value:50,isCash:true}],{est:true}),false,false);
        const a=document.querySelector('#t_l [data-in1-est]'); const o={n:document.querySelectorAll('#t_l [data-in1-est]').length, tip:a?a.title:''};
        renderPieChart('t_c','t_l',Object.assign([{label:'AAA',value:50}],{est:false}),false,false); o.none=document.querySelectorAll('#t_l [data-in1-est]').length; h.remove(); return o; }""")
    check(f"{tag} ≈ before each estimated % with the tooltip; none when exact", est["n"] == 2 and est["tip"] == "estimated from allocation caps — add a split in the Equity snapshot for exact" and est["none"] == 0, est)
    # 6 · automatic Sat loss limits
    js(page, OPEN); page.wait_for_timeout(300)
    lim = js(page, "()=>({l:(document.getElementById('in1Limits')||{}).innerText||'', r:(document.getElementById('in1SatRisk')||{}).innerText||'', fn:in1SatLimits('main')})")
    check(f"{tag} limits = 2x / 4x / 16x of Sat % (0.4 → 0.8 / 1.6 / 6.4) · shown read-only for M and F", lim["fn"]["day"] == 0.8 and lim["fn"]["week"] == 1.6 and lim["fn"]["month"] == 6.4 and "1.6%" in lim["l"] and "0.40%" in lim["r"], lim)
    js(page, SAT_SET, 0.25); js(page, "()=>{ openSettings(); }"); page.wait_for_timeout(300)
    lim = js(page, "()=>({l:(document.getElementById('in1Limits')||{}).innerText||'', fn:in1SatLimits('main')})")
    check(f"{tag} changing the RK2 Sat % updates the limits (0.25 → 0.5 / 1.0 / 4.0)", lim["fn"]["day"] == 0.5 and lim["fn"]["week"] == 1.0 and lim["fn"]["month"] == 4.0 and "week 1%" in lim["l"].replace("1.0%", "1%"), lim)
    # 7 · no snapshot → "No snapshot yet · Set ›", never the old boxes
    js(page, "()=>{ getBook('fam').settings.equitySnapshots=[]; re1Cache={}; openSettings(); }"); page.wait_for_timeout(300)
    t = js(page, "()=>({l:(document.querySelector('[data-in1-eqline]')||{}).innerText||'', pm:in1PortTHB('fam','core'), tot:in1TotalTHB('fam')})")
    check(f"{tag} no snapshot → 'No snapshot yet' for that account, port money 0, no fallback to old capital", "no snapshot" in t["l"].lower() and t["pm"]["thb"] == 0 and t["tot"] == 0, t)
    # 8 · layout
    ov = js(page, "()=>({sw:document.documentElement.scrollWidth, iw:innerWidth, so:(document.getElementById('setOverlay')||{}).scrollWidth, ow:(document.getElementById('setOverlay')||{}).clientWidth})")
    check(f"{tag} Settings: no horizontal overflow", ov["sw"] <= ov["iw"] + 1 and ov["so"] <= ov["ow"] + 1, ov)
    if w < 600:
        upd = js(page, "()=>{ const a=document.querySelector('[data-in1-update]'); const r=a.getBoundingClientRect(); const l=document.querySelector('[data-in1-eqline]').getBoundingClientRect(); return {h:r.height, stacked:r.top>=l.bottom-2}; }")
        check(f"{tag} iPhone: label above value (stacked), Update › tap height >= 40", upd["stacked"] and upd["h"] >= 40, upd)
        page.screenshot(path=os.path.join(ROOT, "tests", "screenshots", "in1-settings-390.png"))
    check(f"{tag} no console / page errors", not ce and not pe, [ce[:2], pe[:2]])
    b.close()


def grep_check():
    src = open(os.path.join(ROOT, "index.html"), encoding="utf-8").read()
    lines = src.split("\n")
    body = "\n".join(lines[:7000] + lines[9400:])   # outside the synced engine / adapter copy (that copy never receives capital: in1NoCap)
    pat = re.compile(r"capital\.(core|satB)|capital\[|\.strategicCash|satCapUsd|coreCap\b|cashReserve")
    scrub = re.sub(r"/\*.*?\*/", lambda m: re.sub(r"[^\n]", " ", m.group(0)), src, flags=re.S).split("\n")   # comments blanked, line numbers kept
    hits = []
    for i, ln in enumerate(scrub, 1):
        if not pat.search(ln): continue
        hits.append((i, ln.strip()[:110]))
    allowed = ("capital:{core:", "strategicCash:0", "capital: old.capital", "strategicCash: old.strategicCash", "Stored settings.capital")
    bad = [h for h in hits if not any(a in h[1] for a in allowed) and not (8000 < h[0] < 9400)]
    check("grep: no code reads capital.core / capital.satB / strategicCash / old Sat cap for any calculation (only defaults + save pass-through)", not bad, bad[:6])
    check("grep: the engine adapter never receives capital (in1NoCap)", "settings:in1NoCap(B.settings || {})" in src)
    check("grep: no tactical risk / old loss-limit input in Settings", not re.search(r'id="sTacRisk"|id="sLossDay"|id="sLossWeek"|id="sLossMonth"', src))


if __name__ == "__main__":
    grep_check()
    with sync_playwright() as pw:
        run(pw, 1440, 900, "[1440]")
        run(pw, 390, 844, "[390]")
    bad = [r for r in results if not r[1]]
    print(f"SUMMARY IN1: {len(results) - len(bad)}/{len(results)}")
    sys.exit(1 if bad else 0)
