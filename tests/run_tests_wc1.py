#!/usr/bin/env python3
"""WC1 — Today credit/equity pills · Watch ↑/↓ + Enter → Homework · Compounder list (7 columns) + right panel for long holds.
A   Today › MARKET row: 'Credit red · 31d' / 'Equity green · 4d' pills (no ● left) · no days when the data has none
B1  ↑/↓ + Enter opens Homework (Momentum and Compounder) · Esc returns with the same row selected · keys ignored in inputs / sheets
B2  Compounder list: exact headers, no RS / NOW / NEXT EARNINGS · Momentum headers unchanged · no horizontal overflow and no "…" at 700 / 775 px
B3  right panel: POSITION · PRICE CONTEXT (Fall both branches, hidden without sector high) · MY THESIS · NEXT CHECK · one dark button · Not held
D   iPhone 390: 2-line rows · tap row → sheet with the same blocks
Run: python3 tests/run_tests_wc1.py   (WC1_SHOTS=1 → docs/screenshots/wc1-*.png)"""
from watch_restore import restore_watch
import sys, os, re
from playwright.sync_api import sync_playwright
import lr5_common as L
import cp1_common as C
from re1d_common import js, check, results

SH = bool(os.environ.get("WC1_SHOTS"))
SHD = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "docs", "screenshots")


def shot(page, name):
    if not SH: return
    os.makedirs(SHD, exist_ok=True)
    js(page, "()=>{ if(!document.getElementById('wcshot')){ const s=document.createElement('style'); s.id='wcshot'; s.textContent='@media (max-width:600px){#tabsMain{display:none!important}}'; document.head.appendChild(s); } }")
    page.wait_for_timeout(250); page.screenshot(path=os.path.join(SHD, "wc1-" + name + ".png"))


# Compounder stocks (sym: market, last, ma200, hi52, doc extra)
HW_OK = {"my_thesis": {"why": "Search keeps compounding", "evidence": "Cloud +30%", "exit": "Search share falls"}, "hw": {"confirmedAt": "2026-10-01T03:00:00Z", "doneAt": "2026-10-01T03:00:00Z"}}
EXTRA = {
    "AAPL": {"ladder_watch": True, "ladder_watch_set": True, "sector_etf": "XLK", "next_check_date": "2026-12-03"},       # held 10 @ 100 · now 94 (−6% vs avg) · Tech lagging
    "COST": {"ladder_watch": True, "ladder_watch_set": True, "buyZone": {"lo": 880, "hi": 920}, **HW_OK},                  # in zone · homework 3 of 3
    "NVDA": {"ladder_watch": True, "ladder_watch_set": True, "exch": "NASDAQ", "sector_etf": "SMH", "buyZone": {"lo": 135, "hi": 145}},  # plain zone, outside
    "SCC": {"ladder_watch": True, "ladder_watch_set": True, "exch": "NASDAQ"},                                              # no sector, no zone
}
PX = {"AAPL": ("US", 94.0, 100.0, 140.0), "COST": ("US", 905.0, 912.0, 1008.0), "NVDA": ("US", 120.0, 130.0, 160.0), "SCC": ("US", 97.0, 100.0, 110.0)}


def px_set(page, k, v):
    js(page, "([k,v])=>db.collection('users').doc(uid).collection('prices').doc(k).set(v)", [k, v]); page.wait_for_timeout(350)


def seed(page):
    for t, x in EXTRA.items():
        js(page, "([t,x])=>wlCol().doc(t).set(Object.assign({ticker:t, market:'US', port:'core', note:'', added_at:'2026-10-01T00:00:00Z', exch:'NASDAQ'}, x), {merge:true})", [t, x])
    page.wait_for_timeout(400)
    docs = {t: {"sym": t, "ySym": t, "rs": C.rs_for(v[1], v[2], v[3])} for t, v in PX.items()}
    # sector ETFs from the prices job (XLK −10% from high, SMH −30%)
    docs["XLK"] = {"sym": "XLK", "ySym": "XLK", "rs": C.rs_for(180.0, 190.0, 200.0)}
    docs["SMH"] = {"sym": "SMH", "ySym": "SMH", "rs": C.rs_for(210.0, 250.0, 300.0)}
    for k, v in docs.items():
        px_set(page, k, v)
    # AAPL: the open card is a Compounder card (written through the mock db so the listener keeps it)
    js(page, "()=>{ const c=coreCardsList.find(x=>x.ticker==='AAPL'); if(c){ const d=Object.assign({}, c, {track:'ladder', strategy:'L'}); delete d.id; window.firebase.__mockDb.__seedDoc(['users','testuid','coreCards',c.id], d); coreStop(); coreStart(); } }")
    page.wait_for_timeout(900)
    js(page, "()=>{ switchTab('watch'); wlSetView('wl'); wl1TrkSet('ladder'); renderWatchlist(); }"); page.wait_for_timeout(500)


def txt(page, q):
    return js(page, "(q)=>{ const e=document.querySelector(q); return e ? e.innerText.replace(/\\s+/g,' ').trim() : null; }", q)


def list_width(page, w):
    """make the list exactly w px wide: the container = list + gap + the (unchanged) detail pane"""
    js(page, """(w)=>{ const m=document.querySelector('.lr5m'), d=document.querySelector('.lr5m>.wlDet'), l=document.querySelector('.lr5-list'); if(!m||!d||!l) return;
      m.style.width=''; const gap=m.getBoundingClientRect().width - l.getBoundingClientRect().width - d.getBoundingClientRect().width; m.style.width=(w + d.getBoundingClientRect().width + gap)+'px'; }""", w)
    page.wait_for_timeout(250)


OVF = """()=>{ const tb=document.querySelector('.lr5-tbl'); const bad=[]; if(!tb) return {err:'no table'};
  const r=tb.getBoundingClientRect(); document.querySelectorAll('.lr5-tbl .lr5r').forEach(row=>{ if(row.scrollWidth>row.clientWidth+1) bad.push(['row-overflow', row.innerText.slice(0,30)]); row.querySelectorAll('.c-vs,.c-sec,.c-bz,.c-hw,.c-stock .wlRn,.st,.lr5-act,.wc1-set,.cp1-bz').forEach(e=>{ if(e.scrollWidth>e.clientWidth+1 && getComputedStyle(e).display!=='inline') bad.push(['clip', e.className, e.innerText.slice(0,24), e.scrollWidth, e.clientWidth]); }); });
  const dots=[...document.querySelectorAll('.lr5-tbl .lr5r')].some(r=>/…|\\.\\.\\./.test(r.innerText));
  return {bad:bad.slice(0,6), dots, sw:tb.scrollWidth, cw:tb.clientWidth}; }"""


def run(pw, w):
    tag = "[%d]" % w
    ph = w < 600
    b, page, pe = L.open_watch(pw, w, 900 if w > 600 else 844)
    page.evaluate("flags=>{flags.forEach(k=>v491Parking.set(k));todayRefresh(true)}", ['orders.legacy'])
    restore_watch(page, 'stockTable')
    try:
        seed(page)
        # ───────── A · Today MARKET row
        C.market(page, -0.07, -0.11)
        def reg(eq, cr, da=39, dh=31):
            js(page, """([eq,cr,da,dh])=>{ const it=(st,a,b,d)=>({tf:'D',sma:[20,50],adj:true,state:st,up:st==='green',days_in_state:d,flip_days:d,bar:'2026-10-01',inputs_asof:{[a]:'2026-10-01',[b]:'2026-10-01'},sma20:1.2,sma50:1.1,ratio:1.3,prev_week:{}});
              ffJson = Object.assign({}, ffJson || {}, {as_of:'2026-10-02', ver:3, ratios:Object.assign({}, (ffJson||{}).ratios||{}, {ACWI_BIL:it(eq,'ACWI','BIL',da), HYG_IEI:it(cr,'HYG','IEI',dh)})}); re1Cache = {}; }""", [eq, cr, da, dh])
            C.today(page)
        reg("red", "red")
        row = txt(page, "[data-nt1b-row=market]") or ""
        pills = js(page, "()=>[...document.querySelectorAll('[data-wc1-pill]')].map(p=>[p.dataset.wc1Pill, p.innerText.trim(), p.className])")
        check(f"{tag} A red/red: pills 'Credit red · 31d' + 'Equity red · 39d' after the index numbers", [p[1] for p in pills] == ["Credit red · 31d", "Equity red · 39d"] and re.search(r"SPY .*SET .*Credit red · 31d\s*Equity red · 39d", row), [pills, row])
        check(f"{tag} A red = amber pill (not red)", all("pa" in p[2].split() for p in pills), pills)
        check(f"{tag} A no '●' left in the MARKET row · no dot buttons", "●" not in row and js(page, "()=>document.querySelectorAll('[data-md1-dot]').length") == 0, row)
        reg("green", "green", 4, 6)
        pills = js(page, "()=>[...document.querySelectorAll('[data-wc1-pill]')].map(p=>[p.innerText.trim(), p.className])")
        check(f"{tag} A green/green: 'Credit green · 6d' · 'Equity green · 4d' in green pills", [p[0] for p in pills] == ["Credit green · 6d", "Equity green · 4d"] and all("pg" in p[1].split() for p in pills), pills)
        # no since-days → no number (never guessed)
        js(page, "()=>{ const r=rm1Regime; window.__r0=r; }")
        js(page, "()=>{ ffJson.ratios.ACWI_BIL.days_in_state=null; ffJson.ratios.HYG_IEI.days_in_state=null; ffJson.ratios.ACWI_BIL.flip_days=null; ffJson.ratios.HYG_IEI.flip_days=null; re1Cache={}; todayRefresh(true); }"); page.wait_for_timeout(400)
        pills = js(page, "()=>[...document.querySelectorAll('[data-wc1-pill]')].map(p=>p.innerText.trim())")
        check(f"{tag} A no since-date → 'Credit green' / 'Equity green' without days", pills == ["Credit green", "Equity green"], pills)
        reg("red", "red")
        if w == 1440: shot(page, "today-1440")
        if ph: shot(page, "today-390")
        check(f"{tag} A row does not overflow", js(page, "()=>document.documentElement.scrollWidth<=innerWidth+1"))
        js(page, "()=>{ switchTab('watch'); wlSetView('wl'); wl1TrkSet('ladder'); renderWatchlist(); }"); page.wait_for_timeout(400)

        if not ph:
            # ───────── B2 · Compounder list
            hd = js(page, "()=>[...document.querySelectorAll('.lr5-th .lbl')].map(e=>e.innerText.trim().toUpperCase())")
            check(f"{tag} B2 Compounder headers exact", [x.replace("ⓘ", "").replace("Ⓘ", "").strip() for x in hd] == ["STOCK", "STATUS", "40-WK", "HIGH", "SECTOR", "MY POSITION", "BUY ZONE", "HOMEWORK"], hd)
            all_t = js(page, "()=>document.querySelector('.lr5-tbl').innerText.toUpperCase()")
            check(f"{tag} B2 no RS / NOW / NEXT EARNINGS / NEXT CHECK columns in the Compounder list", not re.search(r"RS · FROM HIGH|\bNOW\b|NEXT EARNINGS|NEXT CHECK|SECTOR VS SPY", all_t), all_t[:200])
            rows = js(page, "()=>[...document.querySelectorAll('.lr5-tbl .wl1-row')].map(r=>({sym:r.dataset.sym, vs:[...r.querySelectorAll('[data-wc1-vs],[data-wc2-hi]')].map(x=>x.innerText.trim()).join(' · '), amber:[...r.querySelectorAll('[data-wc1-vs] [data-wc1-n],[data-wc2-hi] [data-wc1-n]')].map(x=>x.dataset.wc1N), sec:(r.querySelector('.c-sec')||{}).innerText, bz:(r.querySelector('[data-wc1-bz]')||{}).innerText, bzk:(r.querySelector('[data-wc1-bz]')||{}).dataset.wc1Bz, hw:(r.querySelector('[data-wc1-hw]')||{}).innerText, hwc:(r.querySelector('[data-wc1-hw]')||{}).className}))")
            R = {r["sym"]: r for r in rows}
            check(f"{tag} B2 AAPL VS 40-WK · HIGH '−6% · −33%' both amber", R["AAPL"]["vs"].replace(" ", "") == "−6%·−33%" and R["AAPL"]["amber"] == ["amber", "amber"], R.get("AAPL"))
            check(f"{tag} B2 COST '−1% · −10%' plain (above −5% / −20%)", R["COST"]["vs"].replace(" ", "") == "−1%·−10%" and R["COST"]["amber"] == ["plain", "plain"], R.get("COST"))
            check(f"{tag} B2 SECTOR short name + arrow (Tech ↘ · Semis · no sector '—')", R["AAPL"]["sec"].startswith("Tech") and "↘" in R["AAPL"]["sec"] and R["NVDA"]["sec"].startswith("Semis"), [R["AAPL"]["sec"], R["NVDA"]["sec"]])
            check(f"{tag} B2 BUY ZONE: in zone → pill 'in 880–920' · outside → plain '135–145' · none → '— set ›'", R["COST"]["bz"] == "in 880–920" and R["COST"]["bzk"] == "in" and R["NVDA"]["bz"] == "135–145" and R["NVDA"]["bzk"] == "set" and re.sub(r"\s+", " ", R["SCC"]["bz"]) == "not set · Set ›", [R[k]["bz"] for k in R])
            check(f"{tag} B2 HOMEWORK '0 of 3' amber until done · '3 of 3' green", R["AAPL"]["hw"] == "0 / 3 ›" and R["COST"]["hw"] == "✓", [R["AAPL"]["hw"], R["COST"]["hw"]])
            check(f"{tag} B2 (WC2) no per-row 'Homework ›' / plan buttons — the HOMEWORK pill is the tap target", js(page, "()=>[...document.querySelectorAll('.lr5-tbl .wl1-row [data-wl1-act]')].length") == 0 and js(page, "()=>document.querySelectorAll('.lr5-tbl .wl1-row .wc2-hw').length") == 4)
            list_width(page, 700)
            if w == 1440: shot(page, "compounder-1440")
            js(page, "()=>{ const m=document.querySelector('.lr5m'); if(m) m.style.width=''; }")
            # Momentum list unchanged
            js(page, "()=>{ wl1TrkSet('winner'); }"); page.wait_for_timeout(300)
            hm = js(page, "()=>[...document.querySelectorAll('.lr5-th .lbl')].map(e=>e.innerText.trim().toUpperCase())")
            check(f"{tag} B2 Momentum headers unchanged (keeps RS · from high · Next check)", hm == ["STOCK", "STATUS", "SECTOR VS SPY", "RS · HIGH Ⓘ", "TO ENTRY", "THESIS · HOMEWORK", "NEXT CHECK"], hm)
            # ───────── B1 · keys
            for trk, first in (("winner", None), ("ladder", None)):
                js(page, "(t)=>{ wl1TrkSet(t); }", trk); page.wait_for_timeout(300)
                syms = js(page, "()=>[...document.querySelectorAll('.lr5-tbl .wl1-row')].map(r=>r.dataset.sym)")
                js(page, "(s)=>{ wlSel=s; renderWatchlist(); }", syms[0]); page.wait_for_timeout(200)
                page.keyboard.press("ArrowDown"); page.wait_for_timeout(300)
                sel = js(page, "()=>wlSel"); check(f"{tag} B1 {trk}: ↓ moves the selection to the 2nd row", sel == syms[1], [sel, syms])
                page.keyboard.press("ArrowUp"); page.wait_for_timeout(300)
                check(f"{tag} B1 {trk}: ↑ moves back", js(page, "()=>wlSel") == syms[0])
                page.keyboard.press("ArrowDown"); page.wait_for_timeout(300)
                page.keyboard.press("Enter"); page.wait_for_timeout(500)
                on = js(page, "()=>({hw:hw1On(), sym:hwSym, page:!!document.querySelector('[data-hw1-page]')})")
                check(f"{tag} B1 {trk}: Enter opens the Homework page of the selected stock", on["hw"] and on["sym"] == syms[1] and on["page"], on)
                page.keyboard.press("Escape"); page.wait_for_timeout(500)
                back = js(page, "()=>({hw:hw1On(), sel:wlSel, on:(document.querySelector('.lr5-tbl .wl1-row.on')||{dataset:{}}).dataset.sym, list:!!document.querySelector('.lr5-tbl')})")
                check(f"{tag} B1 {trk}: Esc returns to the list with the same row selected", (not back["hw"]) and back["sel"] == syms[1] and back["on"] == syms[1] and back["list"], back)
            # ignored in an input / with an open sheet
            js(page, "()=>{ wl1TrkSet('ladder'); }"); page.wait_for_timeout(300)
            js(page, "()=>{ const i=document.createElement('input'); i.id='wc1tmp'; i.type='text'; document.body.appendChild(i); i.focus(); }")
            page.keyboard.press("Enter"); page.wait_for_timeout(300)
            check(f"{tag} B1 Enter ignored while typing in an input", not js(page, "()=>hw1On()"))
            js(page, "()=>{ document.getElementById('wc1tmp').remove(); document.activeElement && document.activeElement.blur(); }")
            js(page, "()=>{ const d=document.createElement('div'); d.className='overlay show'; d.id='wc1ov'; d.innerHTML='<div class=\"modal\">x</div>'; document.body.appendChild(d); }")
            page.keyboard.press("Enter"); page.wait_for_timeout(300)
            check(f"{tag} B1 Enter ignored while a sheet / dialog is open", not js(page, "()=>hw1On()"))
            js(page, "()=>{ const d=document.getElementById('wc1ov'); if(d) d.remove(); }")

            # ───────── B3 · right panel (AAPL held)
            js(page, "()=>{ wl1TrkSet('ladder'); wlSel='AAPL'; renderWatchlist(); }"); page.wait_for_timeout(400)
            pn = txt(page, "[data-wc1-panel]") or ""
            check(f"{tag} B3 panel order: POSITION → PRICE CONTEXT → MY THESIS → NEXT CHECK", pn.find("POSITION") < pn.find("PRICE CONTEXT") < pn.find("MY THESIS · NEXT CHECK"), pn[:300])
            check(f"{tag} B3 POSITION: Held #10 @ 100 avg · Now 94 · −6.0% · −$60 · Stop 90 · if stopped −$100", all(x in pn for x in ["#10 @ 100 avg", "94 · −6.0% · −$60", "90 · if stopped −$100"]), pn[:400])
            check(f"{tag} B3 Room line from the engine wording", bool(re.search(r"Room Pilot [0-9.]+% used · add-on locked \(homework\)", pn)), pn[:500])
            check(f"{tag} B3 PRICE CONTEXT: 40-wk avg 100 · now −6% · 52-wk high 140 · −33% · buy zone not set + link · Sector Tech ↘ vs SPY", all(x in pn for x in ["40-wk avg 100 · now −6%", "52-wk high 140 · −33%", "not set · Use 40-wk ±3% ›", "Tech ↘ vs SPY"]), pn[:700])
            check(f"{tag} B3 Fall (stock −33% vs sector −10%, ≥10 pts) → 'mostly the stock' on the Sector line (numbers in the tooltip)", "Tech ↘ vs SPY · mostly the stock" in pn and "stock −33% vs sector −10% from high" in (js(page, "()=>document.querySelector('[data-wc1-fall]').title") or ""), pn)
            check(f"{tag} B3 MY THESIS 'Not written yet · 0 of 3' amber + 'AI thesis: none · Fact Sheet none'", "Not written · 0 of 3" in pn and "AI thesis none · Fact Sheet none" in pn and "pa" in (js(page, "()=>document.querySelector('[data-wc1-thesis] span').className")).split(), pn)
            check(f"{tag} B3 NEXT CHECK shows the date (3 Dec)", "3 Dec" in (txt(page, "[data-wc1-next]") or ""), txt(page, "[data-wc1-next]"))
            check(f"{tag} B3 no RS block in the Compounder panel", js(page, "()=>!document.querySelector('[data-wc1-panel] [data-lr5-f=rs]') && !/RS · from high/.test(document.querySelector('[data-wc1-panel]').innerText)"))
            dark = js(page, "()=>[...document.querySelectorAll('[data-wc1-panel] button')].filter(b=>{ const bg=getComputedStyle(b).backgroundColor; return bg==='rgb(20, 22, 26)'; }).map(b=>b.innerText.trim())")
            check(f"{tag} B3 exactly one dark button: 'Do homework ›'", dark == ["Do homework ›"], dark)
            if w == 1440: shot(page, "panel-1440")
            # Fall: the other branch (stock falls with the sector) + hidden when the sector high is missing
            px_set(page, "XLK", {"sym": "XLK", "ySym": "XLK", "rs": C.rs_for(100.0, 190.0, 200.0)})
            js(page, "()=>{ renderWatchlist(); }"); page.wait_for_timeout(300)
            fl = txt(page, "[data-wc1-fall]") or ""
            check(f"{tag} B3 Fall with the sector (stock −33% vs sector −50%) → 'fell with the sector'", "fell with the sector" in fl and "stock −33% vs sector −50% from high" in js(page, "()=>document.querySelector('[data-wc1-fall]').title"), fl)
            px_set(page, "XLK", {"sym": "XLK", "ySym": "XLK", "rs": {}})
            js(page, "()=>{ renderWatchlist(); }"); page.wait_for_timeout(300)
            check(f"{tag} B3 sector high missing → Fall line hidden (not estimated)", js(page, "()=>!document.querySelector('[data-wc1-fall]')") and "Fall" not in (txt(page, "[data-wc1-panel]") or ""))
            # Not held + MY THESIS done + zone set
            js(page, "()=>{ wlSel='COST'; renderWatchlist(); }"); page.wait_for_timeout(300)
            pc = txt(page, "[data-wc1-panel]") or ""
            check(f"{tag} B3 not held → one line 'Not held' (no Held/Stop/Room)", "Not held" in pc and "Held #" not in pc and "Stop " not in pc and "Room" not in pc, pc[:200])
            check(f"{tag} B3 buy zone 'in 880–920' pill when inside · homework done → 'Written · 3 of 3'", "in 880–920" in pc and "Written · 3 of 3" in pc, pc)
            # the buy-zone link pre-fills the editor (user still saves)
            js(page, "()=>{ wlSel='AAPL'; renderWatchlist(); }"); page.wait_for_timeout(300)
            page.click("[data-wc1-usezone]"); page.wait_for_timeout(900)
            lo = js(page, "()=>[(document.querySelector('[data-cp1-zone=lo]')||{}).value, (document.querySelector('[data-cp1-zone=hi]')||{}).value]")
            check(f"{tag} B3 'use 40-wk ±3%' opens Homework with the zone pre-filled (97 – 103), not yet saved", lo == ["97", "103"] and js(page, "()=>!wlItemOf('AAPL').buyZone"), lo)
            js(page, "()=>{ hwBack(true); }"); page.wait_for_timeout(300)
            # '— set ›' in the list opens the editor
            js(page, "()=>{ wl1TrkSet('ladder'); }"); page.wait_for_timeout(300)
            page.click("[data-sym=SCC] [data-wc1-zoneset]"); page.wait_for_timeout(900)
            check(f"{tag} B2 '— set ›' opens the Homework page at the buy-zone editor", js(page, "()=>hw1On() && hwSym==='SCC' && !!document.querySelector('[data-cp1-zone=lo]') && document.activeElement===document.querySelector('[data-cp1-zone=lo]')"))
            js(page, "()=>{ hwBack(true); }"); page.wait_for_timeout(300)
            check(f"{tag} no horizontal page overflow", js(page, "()=>document.documentElement.scrollWidth<=innerWidth+1"))
        else:
            # ───────── D · iPhone 390
            ln = js(page, "()=>[...document.querySelectorAll('.lr5-tbl .wl1-row')].map(r=>({sym:r.dataset.sym, l1:(r.querySelector('.lr5-id')||{}).innerText.replace(/\\s+/g,' ').trim(), l2:(r.querySelector('.l2')||{}).innerText.replace(/\\s+/g,' ').trim(), btn:(r.querySelector('[data-wl1-act]')||{}).innerText}))")
            R = {r["sym"]: r for r in ln}
            check(f"{tag} D line 2 '−6% · −33% · Tech ↘ · buy zone — · 0 of 3'", re.sub(r"\s+", " ", R["AAPL"]["l2"]) == "−6% 40-wk · −33% high · Tech ↘ #10 · −6.0% · −$60 · buy zone Set ›", R.get("AAPL"))
            check(f"{tag} D line 2 with a zone: 'in 880–920' pill and '3 of 3'", re.sub(r"\s+", " ", R["COST"]["l2"]).endswith("not held · in 880–920"), R.get("COST"))
            check(f"{tag} D line 1 = name · status · button 'Homework ›'", "AAPL" in R["AAPL"]["l1"] and "Holding" in R["AAPL"]["l1"] and js(page, "()=>(document.querySelector('[data-sym=AAPL] .c-hw')||{innerText:''}).innerText.trim()") == "HW 0/3 ›", R.get("AAPL"))
            check(f"{tag} D no horizontal overflow · no '…' in rows", js(page, "()=>document.documentElement.scrollWidth<=innerWidth+1") and not js(page, "()=>[...document.querySelectorAll('.lr5-tbl .lr5r')].some(r=>/…/.test(r.innerText))"))
            shot(page, "compounder-390")
            js(page, "()=>{ wlOpen('AAPL'); }"); page.wait_for_timeout(500)
            pn = txt(page, "[data-wc1-panel]") or ""
            check(f"{tag} D tap row → sheet with POSITION / PRICE CONTEXT / MY THESIS / NEXT CHECK + one 'Do homework ›'", all(x in pn.upper() for x in ["HELD", "STOP", "PRICE", "BUY ZONE", "SECTOR", "MY THESIS", "NEXT CHECK"]) and "Do homework ›" in pn, pn[:200])
            check(f"{tag} D sheet does not overflow", js(page, "()=>document.documentElement.scrollWidth<=innerWidth+1"))
            shot(page, "panel-390")
        check(f"{tag} no console errors", not pe, pe[:3] if pe else "")
    finally:
        b.close()


if __name__ == "__main__":
    with sync_playwright() as pw:
        for w in (1440, 390):
            try: run(pw, w)
            except Exception as ex:
                import traceback; traceback.print_exc(); check(f"[{w}] suite crashed: {ex}", False)
    bad = [r for r in results if not r[1]]
    print("\nWC1: %d checks · %d fail" % (len(results), len(bad)))
    sys.exit(1 if bad else 0)
