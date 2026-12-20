#!/usr/bin/env python3
"""WC2 — Watch › Compounder layout clean-up + earnings warning (docs/briefs/WC2-brief.md · docs/mockups/wc2-mockup.html).
A  1440×900 list: 8 columns, one line each, no clipping, no document scroll, card + panel same top/height, one dark button, no per-row Homework ›
   MY POSITION (loss red / gain green / not held) · BUY ZONE 'not set · Set ›' · HOMEWORK pill (tap = Homework) · legend behind ⓘ · footer
B  right panel: one idea row (0 / 1 / 2 ideas) · own 'Compounder · hold' line · Room without the status words · red money · one thesis + next-check section
C  earnings warning (9 d · 9 d done · today · 18 d · no date · past date) in the list pill + panel strip
D  390×844: row cards · chips row scrolls · tap targets ≥ 44 · no "…" · full-screen sheet opens / closes without a page jump · sticky Do homework
Screenshots: tests/screenshots/wc2-{list-1440,panel-earn-1440,list-390,sheet-390}.png (also docs/screenshots/)
Run: python3 tests/run_tests_wc2.py"""
from watch_restore import restore_watch
import sys, os, re
from playwright.sync_api import sync_playwright
import lr5_common as L
import cp1_common as C
import nt1_common as N
import run_tests_wc1 as W
from re1d_common import js, check, results

HERE = os.path.dirname(os.path.abspath(__file__))
SHD = [os.path.join(HERE, "screenshots"), os.path.join(HERE, "..", "docs", "screenshots")]
TX = "(q)=>{ const e=document.querySelector(q); return e ? e.innerText.replace(/\\s+/g,' ').trim() : null; }"


def shot(page, name):
    js(page, "()=>{ if(!document.getElementById('wc2shot')){ const s=document.createElement('style'); s.id='wc2shot'; s.textContent='@media (max-width:600px){#tabsMain{display:none!important}}'; document.head.appendChild(s); } }")
    page.wait_for_timeout(250)
    for d in SHD:
        os.makedirs(d, exist_ok=True); page.screenshot(path=os.path.join(d, "wc2-" + name + ".png"))


def day_plus(page, n):
    return js(page, "(n)=>new Date(lr5Utc(thaiToday()) + n*86400000).toISOString().slice(0,10)", n)


def earn(page, rows):
    """rows: {TICKER: iso date}. The Screen data job is the source (rs2 rows .nx); state is set so the list does not reload it."""
    js(page, "(rows)=>{ rs2.rows = Object.keys(rows).map(t=>({t, nx: rows[t]})); rs2.state = 'ok'; rs2.at = Date.now(); renderWatchlist(); }", rows)
    page.wait_for_timeout(350)


def put_idea(page, id, d):
    page.evaluate("([i,d])=>firebase.firestore().collection('users').doc('testuid').collection('ideas_my').doc(i).set(d)", [id, d]); page.wait_for_timeout(450)


def idea(i, title, view="bull", check="2026-12-06"):
    d = N.my(i, ("stock", "AAPL"), title, view, None, {"tech": "x"}, check=check)
    d["syms"] = ["AAPL"]; return d


def sel(page, sym):
    js(page, "(s)=>{ wlSel=s; renderWatchlist(); }", sym); page.wait_for_timeout(350)


def run(pw, w):
    tag = "[%d]" % w
    ph = w < 600
    b, page, pe = L.open_watch(pw, w, 900 if w > 600 else 844)
    restore_watch(page, 'stockTable')
    try:
        W.seed(page)
        js(page, "(flags)=>flags.forEach(flag=>v491Parking.set(flag))",
           ["watch.coreKeyboardHint", "watch.coreToolbarScroll"])
        js(page, "()=>{ rs2.rows = []; rs2.state = 'ok'; rs2.at = Date.now(); }")
        sel(page, "AAPL")
        if not ph:
            # ───────── A · list
            hd = js(page, "()=>[...document.querySelectorAll('.lr5-th .lbl')].map(e=>e.innerText.replace('ⓘ','').trim().toUpperCase())")
            check(f"{tag} A headers: STOCK · STATUS · 40-WK · HIGH · SECTOR · MY POSITION · BUY ZONE · HOMEWORK", hd == ["STOCK", "STATUS", "40-WK", "HIGH", "SECTOR", "MY POSITION", "BUY ZONE", "HOMEWORK"], hd)
            m = js(page, """()=>{ const d=document.documentElement; const l=document.querySelector('.wc2-list').getBoundingClientRect(), p=document.querySelector('[data-wc1-panel]').getBoundingClientRect();
              const bad=[]; document.querySelectorAll('.lr5-tbl .lr5r, .lr5-tbl .lr5r *').forEach(e=>{ if(e.closest('.lr5-arch') || e.matches('.l1,.lr5-fs,.lr5-rm,.c-end')) return; const cs=getComputedStyle(e); if(cs.display==='inline'||cs.display==='contents') return; if(e.scrollWidth>e.clientWidth+1) bad.push([e.className, (e.innerText||'').slice(0,20), e.scrollWidth, e.clientWidth]); });
              const th=document.querySelector('.lr5-th'); const hdrWrap=[...th.querySelectorAll('.lbl')].some(x=>x.getBoundingClientRect().height>20);
              const tb=document.querySelector('.topbar'), tbb=tb?tb.getBoundingClientRect().bottom:0;
              const dark=[...document.querySelectorAll('button')].filter(x=>{ const r=x.getBoundingClientRect(); return r.width>0&&r.height>0&&r.top>=tbb-1&&getComputedStyle(x).backgroundColor==='rgb(20, 22, 26)'; }).map(x=>x.innerText.trim());
              return {sh:d.scrollHeight, ih:innerHeight, bsh:document.body.scrollHeight, lt:l.top, pt:p.top, lh:l.height, ph:p.height, bad:bad.slice(0,5), hdrWrap, dark, rowBtn:document.querySelectorAll('.lr5-tbl [data-wl1-act]').length, rowHw:[...document.querySelectorAll('.lr5-tbl button')].filter(x=>/^Homework/.test(x.innerText.trim())).length, ow:d.scrollWidth<=innerWidth+1, lw:l.width, pw:p.width}; }""")
            check(f"{tag} A no document scroll at 1440×900", m["sh"] <= m["ih"] and m["bsh"] <= m["ih"] + 1, m)
            check(f"{tag} A list card + right panel: same top (±1px) and same height (±1px)", abs(m["lt"] - m["pt"]) <= 1 and abs(m["lh"] - m["ph"]) <= 1, m)
            check(f"{tag} A no cell with scrollWidth > clientWidth · headers one line · no horizontal page overflow", not m["bad"] and not m["hdrWrap"] and m["ow"], m)
            check(f"{tag} A exactly 1 dark button under the top bar ('Do homework ›')", m["dark"] == ["Do homework ›"], m["dark"])
            check(f"{tag} A no 'Homework ›' / action buttons in the rows", m["rowBtn"] == 0 and m["rowHw"] == 0, m)
            rows = js(page, """()=>[...document.querySelectorAll('.lr5-tbl .wl1-row')].map(r=>{ const q=s=>{const e=r.querySelector(s); return e?e.innerText.replace(/\\s+/g,' ').trim():null}; const c=s=>{const e=r.querySelector(s); return e?getComputedStyle(e).color:null};
              return {sym:r.dataset.sym, vs:q('.c-vs'), hi:q('.c-hi'), pos:q('.c-pos'), posC:c('[data-wc2-pos] span'), bz:q('.c-bz'), hw:q('.c-hw'), hwc:(r.querySelector('.wc2-hw')||{}).className, hwbg:r.querySelector('.wc2-hw>span:not([style*=none])')?getComputedStyle(r.querySelector('.wc2-hw .lg')).backgroundColor:null, setC:c('.wc2-lnk')}; })""")
            R = {r["sym"]: r for r in rows}
            check(f"{tag} A 40-WK and HIGH are separate cells ('−6%' · '−33%')", R["AAPL"]["vs"] == "−6%" and R["AAPL"]["hi"] == "−33%", R.get("AAPL"))
            check(f"{tag} A MY POSITION holding: '#10 · −6.0% · −$60' in red", R["AAPL"]["pos"] == "#10 · −6.0% · −$60" and R["AAPL"]["posC"] == "rgb(192, 54, 44)", R.get("AAPL"))
            check(f"{tag} A MY POSITION watching: 'not held' grey", R["NVDA"]["pos"] == "not held" and R["SCC"]["pos"] == "not held", [R["NVDA"]["pos"], R["SCC"]["pos"]])
            W.px_set(page, "AAPL", {"sym": "AAPL", "ySym": "AAPL", "rs": C.rs_for(110.0, 100.0, 140.0)}); sel(page, "AAPL")
            g = js(page, "()=>{ const e=document.querySelector('[data-sym=AAPL] [data-wc2-pos] span'); return [e.innerText.trim(), getComputedStyle(e).color]; }")
            check(f"{tag} A MY POSITION gain: '+10.0% · +$100' in green (same numbers as the panel)", g[0] == "+10.0% · +$100" and g[1] == "rgb(15, 122, 77)" and "+10.0% · +$100" in (js(page, TX, "[data-wc1-now]") or ""), [g, js(page, TX, "[data-wc1-now]")])
            W.px_set(page, "AAPL", {"sym": "AAPL", "ySym": "AAPL", "rs": C.rs_for(94.0, 100.0, 140.0)}); sel(page, "AAPL")
            check(f"{tag} A BUY ZONE not set → 'not set · Set ›' with an amber link; set zone unchanged", R["SCC"]["bz"] == "not set · Set ›" and R["SCC"]["setC"] == "rgb(154, 91, 0)" and R["COST"]["bz"] == "in 880–920" and R["NVDA"]["bz"] == "135–145", [R[k]["bz"] for k in R])
            check(f"{tag} A HOMEWORK pill: '0 / 3 ›' amber · done '✓' green", R["AAPL"]["hw"] == "0 / 3 ›" and "pa" in R["AAPL"]["hwc"].split() and R["COST"]["hw"] == "✓" and "pg" in R["COST"]["hwc"].split(), [R["AAPL"], R["COST"]])
            js(page, "()=>{ wlSel='SCC'; renderWatchlist(); }"); page.wait_for_timeout(300)
            page.click("[data-sym=SCC] [data-wc1-zoneset]"); page.wait_for_timeout(900)
            check(f"{tag} A 'Set ›' opens the buy-zone editor (Homework page)", js(page, "()=>hw1On() && hwSym==='SCC' && document.activeElement===document.querySelector('[data-cp1-zone=lo]')"))
            js(page, "()=>{ hwBack(true); }"); page.wait_for_timeout(300)
            page.click("[data-sym=NVDA] .wc2-hw"); page.wait_for_timeout(700)
            check(f"{tag} A tap on the whole HOMEWORK pill opens Homework (same handler as the old button)", js(page, "()=>hw1On() && hwSym==='NVDA'"))
            js(page, "()=>{ hwBack(true); }"); page.wait_for_timeout(300)
            # legend behind ⓘ · footer
            lg = js(page, "()=>{ const vis=e=>{ const r=e.getBoundingClientRect(); return r.width>0 && r.height>0 && getComputedStyle(e).visibility!=='hidden'; }; return {inList:[...document.querySelectorAll('.wc2-list [data-wl2-legend], .wc2-list .ideaLegend')].filter(e=>vis(e)).length, pop:vis(document.querySelector('[data-wc2-pop]'))}; }")
            check(f"{tag} A legend lines are hidden until ⓘ is pressed", lg["inList"] == 0 and not lg["pop"], lg)
            page.click("[data-wc2-info]"); page.wait_for_timeout(250)
            pt = js(page, TX, "[data-wc2-pop]") or ""
            check(f"{tag} A ⓘ popover holds the legend (−6% / −21% / −42% · new high)", all(x in pt for x in ["−6%", "−21%", "−42%", "new high"]), pt)
            page.keyboard.press("Escape"); page.wait_for_timeout(200)
            check(f"{tag} A Esc closes the popover", js(page, "()=>document.querySelector('[data-wc2-pop]').hidden"))
            ft = js(page, """()=>{ const f=document.querySelector('[data-wc2-foot]'), l=document.querySelector('.wc2-list').getBoundingClientRect(), r=f.getBoundingClientRect(), a=f.querySelector('summary'), k=f.querySelector('[data-wc2-keys]').getBoundingClientRect(); return {txt:f.innerText.replace(/\\s+/g,' ').trim(), bottom:Math.abs(l.bottom-r.bottom)<=2, empty:!a, kr:k.right}; }""")
            check(f"{tag} Footer keeps shortcuts and hides empty archive", ft["bottom"] and ft["empty"] and "Archived (0)" not in ft["txt"] and ft["txt"].endswith("↑↓ move · Enter = homework"), ft)
            shot(page, "list-1440")
            # ───────── B · panel
            sel(page, "AAPL")
            hdr = js(page, "()=>{ const p=document.querySelector('[data-wc1-panel]'); const h=p.querySelector('.lr5-dh'), s=p.querySelector('[data-wc2-sub]'); return {l1:h.innerText.replace(/\\s+/g,' ').trim(), sub:s.innerText.trim(), sameRow:s.getBoundingClientRect().top > h.getBoundingClientRect().bottom - 2, subH:s.getBoundingClientRect().height}; }")
            check(f"{tag} B line 1 = ticker + status + ⋯ · line 2 = 'Core · hold 6 m – 3 y' on its own line, one line high", hdr["l1"].startswith("AAPL Holding") and hdr["sub"] == "Core · hold 6 m – 3 y" and hdr["sameRow"] and hdr["subH"] < 24, hdr)
            ideas = lambda: js(page, "()=>({n:document.querySelectorAll('[data-wc1-panel] [data-wc2-idea]').length, old:document.querySelectorAll('[data-wc1-panel] [data-nt1-ctx], [data-wc1-panel] [data-ic1-sl]:not([data-wc2-idea-open])').length, tx:(document.querySelector('[data-wc1-panel] [data-wc2-idea]')||{innerText:''}).innerText.replace(/\\s+/g,' ').trim(), h:(document.querySelector('[data-wc1-panel] [data-wc2-idea]')||{getBoundingClientRect:()=>({height:0})}).getBoundingClientRect().height})")
            i0 = ideas()
            check(f"{tag} B 0 ideas → one row 'No ideas yet' + '+ Idea'", i0["n"] == 1 and i0["old"] == 0 and i0["tx"] == "No ideas yet + Idea", i0)
            put_idea(page, "w1", idea(1, "Key Zone")); sel(page, "AAPL")
            i1 = ideas()
            check(f"{tag} B 1 idea → 'Idea · Key Zone · Bull · 6 Dec › + Idea' in one row (no ticker repeat, no second idea row)", i1["n"] == 1 and i1["old"] == 0 and i1["tx"] == "Idea · Key Zone · Bull · 6 Dec › + Idea" and i1["h"] < 60, i1)
            put_idea(page, "w2", idea(2, "Earnings gap", "bear")); sel(page, "AAPL")
            i2 = ideas()
            check(f"{tag} B 2 ideas → the latest one + '+1'", i2["n"] == 1 and i2["old"] == 0 and "+1 ›" in i2["tx"] and i2["tx"].startswith("Idea · Key Zone"), i2)
            page.click("[data-wc1-panel] [data-wc2-idea-open]"); page.wait_for_timeout(600)
            check(f"{tag} B tap the idea row → opens the idea page", js(page, "()=>activeTab==='watch' && wlView==='idea' && mySel==='w1'"))
            js(page, "()=>{ switchTab('watch'); wlSetView('wl'); wl1TrkSet('ladder'); }"); sel(page, "AAPL")
            page.click("[data-wc1-panel] [data-wc2-idea-add]"); page.wait_for_timeout(400)
            check(f"{tag} B '+ Idea' (outline button) opens the idea sheet", js(page, "()=>!!document.querySelector('.ui-sheet, [data-nt1-sheet]') && !/Do homework/.test((document.querySelector('.ui-sheet')||{innerText:''}).innerText)"))
            page.keyboard.press("Escape"); js(page, "()=>{ document.querySelectorAll('.ui-sheet-backdrop').forEach(n=>n.remove()); const o=document.getElementById('ltOverlay'); if(o) o.classList.remove('show'); }"); page.wait_for_timeout(200)
            put_idea(page, "w1", {**idea(1, "Key Zone"), "dropped": True}); put_idea(page, "w2", {**idea(2, "Earnings gap"), "dropped": True}); sel(page, "AAPL")
            pn = js(page, TX, "[data-wc1-panel]") or ""
            check(f"{tag} B Room = room text only for Holding; money losses red (Now · if stopped)", "Room Pilot 0.5% used · add-on locked (homework)" in pn and js(page, "()=>[...document.querySelectorAll('[data-wc1-now] .wc2-r, [data-wc1-stop] .wc2-r')].map(e=>e.innerText.trim()+getComputedStyle(e).color).join('|')") == "−6.0% · −$60rgb(192, 54, 44)|−$100rgb(192, 54, 44)", pn[:500])
            js(page, "()=>{ window.__ws = window.wl5Status; window.wl5Status = it=>Object.assign({}, window.__ws(it), {k:'addon', label:'Add-on planned'}); renderWatchlist(); }"); page.wait_for_timeout(300)
            room = js(page, TX, "[data-wc1-room]")
            check(f"{tag} B Room for 'Add-on planned' drops the repeated status words → 'Pilot 0.5% used'", room == "Pilot 0.5% used", room)
            js(page, "()=>{ window.wl5Status = window.__ws; renderWatchlist(); }"); page.wait_for_timeout(300)
            th = js(page, """()=>{ const b=document.querySelector('[data-wc1-blk=thesis]'); const secs=[...document.querySelectorAll('[data-wc1-panel] .wc1-blk .k')].map(e=>e.innerText.trim()); const p=b.querySelector('.wc2-pill'); return {k:b.querySelector('.k').innerText.trim(), secs, kv:b.querySelector('.kv').innerText.replace(/\\s+/g,' ').trim(), pill:p.innerText.trim(), pc:getComputedStyle(p).color, pb:getComputedStyle(p).backgroundColor}; }""")
            check(f"{tag} B ONE section 'MY THESIS · NEXT CHECK' (no separate NEXT CHECK) · amber filled pill 'Not written · 0 of 3' · Sources line", th["k"] == "MY THESIS · NEXT CHECK" and "NEXT CHECK" not in th["secs"] and th["pill"] == "Not written · 0 of 3" and th["pc"] == "rgb(154, 91, 0)" and th["pb"] != "rgba(0, 0, 0, 0)" and "Sources AI thesis none · Fact Sheet none" in th["kv"], th)
            sel(page, "SCC")
            nx = js(page, "()=>{ const e=document.querySelector('[data-wc1-next]'); const b=e.querySelector('[data-wc2-next-set]'); return {t:e.innerText.trim(), c:b?getComputedStyle(b).color:null}; }")
            check(f"{tag} B no next-check date → 'no date · Set ›' (amber link)", nx["t"] == "no date · Set ›" and nx["c"] == "rgb(154, 91, 0)", nx)
            page.click("[data-wc2-next-set]"); page.wait_for_timeout(900)
            check(f"{tag} B 'Set ›' opens the existing next-check date picker", js(page, "()=>hw1On() && hwSym==='SCC' && document.activeElement===document.querySelector('[data-wl-nc-date]')"))
            js(page, "()=>{ hwBack(true); }"); page.wait_for_timeout(300)
            sel(page, "COST")
            pc = js(page, "()=>{ const p=document.querySelector('[data-wc1-thesis] .wc2-pill'); return [p.innerText.trim(), getComputedStyle(p).color]; }")
            check(f"{tag} B thesis done → green pill 'Written · 3 of 3'", pc == ["Written · 3 of 3", "rgb(14, 107, 76)"], pc)
            sel(page, "AAPL")
            dk = js(page, "()=>[...document.querySelectorAll('[data-wc1-panel] button')].filter(b=>getComputedStyle(b).backgroundColor==='rgb(20, 22, 26)').map(b=>b.innerText.trim())")
            check(f"{tag} B one dark 'Do homework ›' at the bottom of the panel", dk == ["Do homework ›"] and js(page, "()=>{ const p=document.querySelector('[data-wc1-panel]').getBoundingClientRect(), b=document.querySelector('[data-wc1-panel] .lr5-main').getBoundingClientRect(); return p.bottom - b.bottom < 40; }"), dk)

            # ───────── C · earnings warning
            d9, d0, d18, dm1 = day_plus(page, 9), day_plus(page, 0), day_plus(page, 18), day_plus(page, -1)
            day9 = js(page, "(d)=>wc2Day(d)", d9)
            check(f"{tag} C date text 'Tue 9 Dec' style (weekday · day · month)", bool(re.fullmatch(r"(Mon|Tue|Wed|Thu|Fri|Sat|Sun) \d{1,2} [A-Z][a-z]{2}", day9)), day9)
            earn(page, {"AAPL": d9, "COST": d9, "NVDA": d0, "SCC": d18}); sel(page, "AAPL")
            ep = lambda s: js(page, "(s)=>{ const e=document.querySelector('[data-sym='+s+'] .wc2-hw'); return e ? [e.innerText.replace(/\\s+/g,' ').trim(), e.className, getComputedStyle(e.querySelector('.lg')).color] : null; }", s)
            check(f"{tag} C 9 d, homework 0/3 → amber pill '0 / 3 · earnings 9 d ›'", ep("AAPL")[0] == "0 / 3 · earnings 9 d ›" and "pa" in ep("AAPL")[1].split() and ep("AAPL")[2] == "rgb(154, 91, 0)", ep("AAPL"))
            check(f"{tag} C 9 d, homework done → blue pill '✓ · earnings 9 d' (no ›)", ep("COST")[0] == "✓ · earnings 9 d" and "pb" in ep("COST")[1].split() and ep("COST")[2] == "rgb(37, 87, 184)", ep("COST"))
            check(f"{tag} C day 0 → 'earnings today'", ep("NVDA")[0] == "0 / 3 · earnings today ›", ep("NVDA"))
            check(f"{tag} C 18 d → nothing extra in the pill", ep("SCC")[0] == "0 / 3 ›", ep("SCC"))
            st = lambda: js(page, "()=>{ const e=document.querySelector('[data-wc1-panel] [data-wc2-ew]'); if(!e) return null; const r=e.getBoundingClientRect(); const lh=parseFloat(getComputedStyle(e).lineHeight); return {t:e.innerText.replace(/\\s+/g,' ').trim(), c:getComputedStyle(e).color, h:r.height, oneLine:r.height < lh*1.6+20 && !/…/.test(e.innerText), sw:e.scrollWidth<=e.clientWidth+1, top:r.top, sub:document.querySelector('[data-wc2-sub]').getBoundingClientRect().bottom}; }")
            s1 = st()
            check(f"{tag} C panel strip (not done): amber '⚠ Earnings 9 d · {day9} · homework first' · one line · under the hold line", s1 and s1["t"] == f"⚠ Earnings 9 d · {day9} · homework first" and s1["c"] == "rgb(154, 91, 0)" and s1["oneLine"] and s1["sw"] and s1["top"] >= s1["sub"] - 1, s1)
            shot(page, "panel-earn-1440")
            sel(page, "COST"); s2 = st()
            check(f"{tag} C panel strip (done): blue 'Earnings 9 d · {day9} · re-check after' · one line", s2 and s2["t"] == f"Earnings 9 d · {day9} · re-check after" and s2["c"] == "rgb(37, 87, 184)" and s2["oneLine"], s2)
            sel(page, "NVDA"); s3 = st()
            check(f"{tag} C day 0 strip says 'Earnings today' · one line", s3 and s3["t"].startswith("⚠ Earnings today ·") and s3["oneLine"], s3)
            sel(page, "SCC")
            check(f"{tag} C 18 d → no strip", st() is None)
            earn(page, {"AAPL": dm1}); sel(page, "AAPL")
            check(f"{tag} C past date → nothing (pill + strip)", ep("AAPL")[0] == "0 / 3 ›" and st() is None, [ep("AAPL"), st()])
            earn(page, {}); sel(page, "AAPL")
            check(f"{tag} C no date → nothing (pill + strip)", ep("AAPL")[0] == "0 / 3 ›" and st() is None)
            earn(page, {"AAPL": day_plus(page, 14), "NVDA": day_plus(page, 15)}); sel(page, "AAPL")
            check(f"{tag} C EARN_WARN_DAYS = 14: 14 d shows, 15 d does not", js(page, "()=>EARN_WARN_DAYS") == 14 and ep("AAPL")[0] == "0 / 3 · earnings 14 d ›" and ep("NVDA")[0] == "0 / 3 ›", [ep("AAPL"), ep("NVDA")])
            earn(page, {})
        else:
            # ───────── D · iPhone 390
            earn(page, {"AAPL": day_plus(page, 9)})
            pg = js(page, "()=>({sx:document.documentElement.scrollWidth<=innerWidth+1, dots:/…|\\.\\.\\./.test(document.querySelector('[data-lr5]').innerText)})")
            check(f"{tag} D no horizontal overflow · no '…' on the page", pg["sx"] and not pg["dots"], pg)
            ln = js(page, """()=>[...document.querySelectorAll('.lr5-tbl .wl1-row')].map(r=>{ const t=e=>e?e.innerText.replace(/\\s+/g,' ').trim():null; return {sym:r.dataset.sym, l1:t(r.querySelector('.lr5-id .c-stock'))+' | '+t(r.querySelector('.lr5-id .st')), hw:t(r.querySelector('.c-hw')), hwR:r.querySelector('.c-hw').getBoundingClientRect().right, rowR:r.getBoundingClientRect().right, l2:t(r.querySelector('[data-wc2-pl="2"]')), l3:t(r.querySelector('[data-wc2-pl="3"]'))}; })""")
            R = {r["sym"]: r for r in ln}
            check(f"{tag} D line 1 = ticker + status, pill 'HW 0/3 · earn 9 d ›' at the right", R["AAPL"]["l1"] == "AAPL | Holding" and R["AAPL"]["hw"] == "HW 0/3 · earn 9 d ›" and R["AAPL"]["rowR"] - R["AAPL"]["hwR"] < 24, R.get("AAPL"))
            check(f"{tag} D line 2 '−6% 40-wk · −33% high · Tech ↘' · line 3 '#10 · −6.0% · −$60 · buy zone Set ›'", R["AAPL"]["l2"] == "−6% 40-wk · −33% high · Tech ↘" and R["AAPL"]["l3"] == "#10 · −6.0% · −$60 · buy zone Set ›", R.get("AAPL"))
            check(f"{tag} D watching row: 'not held · buy zone Set ›' · HW pill '0/3 ›' · done 'HW ✓'", R["SCC"]["l3"] == "not held · buy zone Set ›" and R["SCC"]["hw"] == "HW 0/3 ›" and R["COST"]["hw"] == "HW ✓", [R["SCC"], R["COST"]])
            tt = js(page, """()=>{ const bad=[]; const q='[data-wc2-chips] button,[data-wc2-chips] select,.lr5-tbl .wl1-row button,.lr5-tbl .wl1-row a,.lr5-tbl .wl1-row [role=link],.wc2-foot summary,.wc2-foot button'; document.querySelectorAll(q).forEach(e=>{ let r=e.getBoundingClientRect(); if(r.width===0||r.height===0) return;
              if(e.classList.contains('lr5-fs')){ const a=getComputedStyle(e,'::after'), n=v=>Math.abs(parseFloat(v)||0); r={width:r.width+n(a.left)+n(a.right), height:r.height+n(a.top)+n(a.bottom)}; }   /* UX3 F star: 24px glyph + ::after hit area = ≥ 44px */ if(r.width<43.5||r.height<43.5) bad.push([e.className||e.tagName, (e.innerText||'').slice(0,14), Math.round(r.width), Math.round(r.height)]); }); return bad.slice(0,8); }""")
            check(f"{tag} D tap targets ≥ 44px (chips row · row buttons · Archived)", not tt, tt)
            ch = js(page, "()=>{ const c=document.querySelector('[data-wc2-chips]'); const last=[...c.children].pop().getBoundingClientRect(); return {scrolls:c.scrollWidth>c.clientWidth+1, pageOk:document.documentElement.scrollWidth<=innerWidth+1, txt:c.innerText.replace(/\\s+/g,' ').trim()}; }")
            check(f"{tag} D chips row scrolls sideways (Ideas · Mom · Comp · Screen · actions at its end) without moving the page", ch["scrolls"] and ch["pageOk"] and "Clean up" in ch["txt"], ch)
            shot(page, "list-390")
            y0 = js(page, "()=>window.scrollY")
            page.click("[data-sym=AAPL] .lr5-id .c-stock"); page.wait_for_timeout(600)
            op = js(page, """()=>{ const d=document.querySelector('.lr5-det').getBoundingClientRect(); const cta=document.querySelector('[data-wc1-panel] .lr5-main').getBoundingClientRect(); return {open:document.querySelector('.lr5').classList.contains('open'), top:Math.round(d.top), h:Math.round(d.height), ih:innerHeight, ctaBottom:Math.round(cta.bottom), ctaH:Math.round(cta.height), y:window.scrollY, sx:document.documentElement.scrollWidth<=innerWidth+1}; }""")
            check(f"{tag} D tap row → full-screen sheet (top 0, full height) · sticky Do homework inside the viewport · page did not jump", op["open"] and op["top"] == 0 and op["h"] == op["ih"] and op["ctaBottom"] <= op["ih"] and op["y"] == y0 and op["sx"], op)
            sh = js(page, """()=>{ const p=document.querySelector('[data-wc1-panel]'); const labs=[...p.querySelectorAll('.wc2-ph .kv>span:nth-child(odd)')].map(e=>e.innerText.trim().toUpperCase()); const bad=[]; p.querySelectorAll('button').forEach(e=>{ const r=e.getBoundingClientRect(); if(r.width===0||r.height===0) return; if(r.width<43.5||r.height<43.5) bad.push([e.className, (e.innerText||'').slice(0,14), Math.round(r.width), Math.round(r.height)]); });
              const dark=[...p.querySelectorAll('button')].filter(b=>getComputedStyle(b).backgroundColor==='rgb(20, 22, 26)').map(b=>b.innerText.trim()); return {labs, bad:bad.slice(0,6), dark, dsk:getComputedStyle(p.querySelector('.wc2-dsk')).display, dots:/…/.test(p.innerText), t:p.innerText.replace(/\\s+/g,' ').trim(), strip:(p.querySelector('[data-wc2-ew]')||{innerText:''}).innerText.replace(/\\s+/g,' ').trim()}; }""")
            check(f"{tag} D sheet rows: Held · Stop · Price · Buy zone · Sector · My thesis · Next check (merged as mockup C), desktop blocks hidden, one dark button", sh["labs"] == ["HELD", "STOP", "PRICE", "BUY ZONE", "SECTOR", "MY THESIS", "NEXT CHECK"] and sh["dsk"] == "none" and sh["dark"] == ["Do homework ›"] and not sh["dots"], sh)
            check(f"{tag} D sheet earnings strip (wrap allowed, never '…')", sh["strip"].startswith("⚠ Earnings 9 d ·") and sh["strip"].endswith("· homework first"), sh["strip"])
            check(f"{tag} D sheet tap targets ≥ 44px (✕ · ⋯ · + Idea · Set › · Do homework)", not sh["bad"], sh["bad"])
            shot(page, "sheet-390")
            page.click("[data-wc1-panel] [data-lr5-close]"); page.wait_for_timeout(500)
            cl = js(page, "()=>({open:document.querySelector('.lr5').classList.contains('open'), y:window.scrollY, list:!!document.querySelector('.lr5-tbl .wl1-row')})")
            check(f"{tag} D ✕ closes the sheet · list back · page did not jump", not cl["open"] and cl["y"] == y0 and cl["list"], cl)
            js(page, "()=>{ wlSel='SCC'; wlOpen('SCC'); }"); page.wait_for_timeout(500)
            nm = js(page, "()=>{ const e=document.querySelector('[data-wc1-panel] [data-wc2-next-set-ph]'); return e ? e.innerText.trim() : null; }")
            check(f"{tag} D no next-check date → 'no date · Set ›' in the sheet", nm == "Set ›", nm)
            js(page, "()=>{ wlBack(); }"); page.wait_for_timeout(300)
            check(f"{tag} D Momentum tab: header unchanged (no chips row wrapper)", (js(page, "()=>{ wl1TrkSet('winner'); return !document.querySelector('[data-wc2-chips]'); }")))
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
    print("\nWC2: %d checks · %d fail" % (len(results), len(bad)))
    sys.exit(1 if bad else 0)
