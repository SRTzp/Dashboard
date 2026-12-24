#!/usr/bin/env python3
"""TD6c — Today matches the TD6 mockup (fix-up). phaseTD6c:
  no Act row · Do now = one row of 3 (one dark button) · no Ideas / To do / Risk room / Details blocks · To do = one line · Holding → Ordered → Planned → Ideas · row actions (≤ 12 chars, one line, each opens something real)
  · filled stance pills · no outlined buttons in the cards · per-port focus (sort + key number) · Market line · 1440×900 without page scroll · 390 / 375 without overflow or "…".
Run: python3 tests/run_tests_td6c.py   (TD6C_SHOTS=1 writes docs/screenshots/td6c-{today-1440,today-390}.png)"""
import sys, os, re
from playwright.sync_api import sync_playwright
from re1d_common import js, check, results
import td6c_common as T

SHOT = os.environ.get("TD6C_SHOTS")
STANCES = [("comp", "pullback"), ("comp", "riskon"), ("mom", "riskoff"), ("mom", "riskon")]


def shot(page, name):
    if SHOT: page.screenshot(path=os.path.join(T.SHOTS, name + ".png"), full_page=True)


L1_JS = """()=>{ const out = []; document.querySelectorAll('.td6c-row .l1, [data-td6b-l1]').forEach(l=>{ if(!l.getClientRects().length) return; const card = l.closest('.td6b-card').getBoundingClientRect(); const kids = [...l.children].filter(c=>c.getClientRects().length);
    const t = l.querySelector('.t'), lh = t ? (parseFloat(getComputedStyle(t).lineHeight) || 18) : 18, h = t ? t.getBoundingClientRect().height : l.getBoundingClientRect().height;
    const tops = kids.map(c=>Math.round(c.getBoundingClientRect().top + c.getBoundingClientRect().height / 2)), spread = tops.length ? Math.max(...tops) - Math.min(...tops) : 0;
    out.push({head:!!t, lines:h/lh, k:l.closest('.td6b-card').dataset.td6bCard, txt:l.innerText.replace(/\\s+/g, ' ').slice(0, 60), wrap:t ? h > lh * 1.4 : spread > 12, clipped:l.scrollWidth > l.clientWidth + 1 || !!(t && t.scrollWidth > t.clientWidth + 1), past:kids.some(c=>c.getBoundingClientRect().right > card.right + 0.5)}); });
  return out; }"""
ELL_JS = """()=>{ const bad = []; document.querySelectorAll('.td6b-card *, .td6b-do *').forEach(e=>{ if(!e.getClientRects().length) return; const cs = getComputedStyle(e); if(cs.textOverflow === 'ellipsis') bad.push(e.className || e.tagName); if(/…|\\.\\.\\./.test(e.childElementCount ? '' : e.textContent)) bad.push('text:' + e.textContent.slice(0, 30)); }); return bad; }"""


def structure(pw):
    b, page, pe = T.open_today(pw, 1440)
    js(page, "()=>{v491Parking.set('today.compactLayout',true);v491Parking.set('orders.legacy',true);v491Parking.set('weekend.portLayout',true);v491Parking.set('today.navBadges',true);todayRefresh(true);}")
    t = "[1440]"
    try:
        T.setplan(page, comp="pullback", mom="riskoff", notes=("Add only after homework is done", "", ""))
        order = js(page, "()=>[...document.querySelectorAll('[data-td6b-do],[data-td6b-market],[data-td6b-cards],[data-td6c-todo]')].map(e=>e.hasAttribute('data-td6b-do') ? 'do' : e.hasAttribute('data-td6b-market') ? 'market' : e.hasAttribute('data-td6c-todo') ? 'todo' : 'cards')")
        check(f"{t} order: Do now · 3 port cards · Market · To do line", order == ["do", "cards", "market", "todo"], order)
        check(f"{t} ports in the fixed order Compounder · Momentum · Satellite", js(page, "()=>[...document.querySelectorAll('[data-td6b-card]')].map(e=>e.dataset.td6bCard)") == ["comp", "mom", "sat"])
        # 1 — no Act row; numbers moved to the title line
        check(f"{t} 1: no Act row (no 'Act' head, no Main + Family badge, no Normal/Locked state row)", js(page, "()=>!document.querySelector('[data-td6b-acth], [data-lr2-bdg], [data-re2-strip]') && ![...document.querySelectorAll('b')].some(b=>b.textContent.trim() === 'Act')"))
        ti = js(page, "()=>{ const h = document.querySelector('[data-lr2-title]'); const r = h.closest('.lr2-viewrow'); return {t:(document.querySelector('[data-td6c-title]')||{innerText:''}).innerText.replace(/\\s+/g, ' '), sameRow:Math.abs(document.querySelector('[data-td6c-title]').getBoundingClientRect().top - h.getBoundingClientRect().top) < 40, sw:!!r.querySelector('[data-td3-sw]')}; }")
        check(f"{t} 1: title line = Week risk M … · F … / cap · Placed n/m · (limit chip) · Goal · Daily / Weekend", "Week risk" in ti["t"] and "Placed" in ti["t"] and ti["sameRow"] and ti["sw"], ti)
        lim = js(page, "()=>{ const b = document.querySelector('[data-mp-mom] [data-mp-hdr] [data-mp-weeklimit]'); return b ? {t:b.innerText, bg:getComputedStyle(b).backgroundColor} : null; }")
        check(f"{t} 1: Momentum week limit reached → red pill in the shared Momentum header 'Week limit hit · new entries Mon' (BL2)", lim and lim["t"].strip() == "Week limit hit · new entries Mon", lim)
        js(page, "()=>{ window.__td6cRe2 = re2State; re2State = a=>({t:'Normal', c:'g', cause:null, ab:{}}); todayRefresh(true); }")
        check(f"{t} 1: Normal → no state chip at all", js(page, "()=>!document.querySelector('[data-td6c-title] [data-lr2-state]')"))
        js(page, "()=>{ re2State = window.__td6cRe2; todayRefresh(true); }")
        # 3 — old blocks gone
        check(f"{t} 3: no Ideas card, To do card, Risk room card or Details fold under the cards", js(page, "()=>!document.querySelector('[data-nt1b-ideas], [data-lr2-risk], [data-td6b-details], .lr2-todo, [data-td6b-acth], [data-td6b-foot]')"))
        # 2 — Do now one row, 3 equal columns, one dark button
        di = js(page, "()=>[...document.querySelectorAll('[data-td6b-di]')].map(e=>{ const r = e.getBoundingClientRect(); return {top:Math.round(r.top), left:Math.round(r.left), bottom:Math.round(r.bottom), w:Math.round(r.width), h:Math.round(r.height), right:Math.round(r.right), clip:e.scrollWidth > e.clientWidth + 1, kids:[...e.children].map(c=>[Math.round(c.getBoundingClientRect().top), Math.round(c.getBoundingClientRect().right)])}; })")
        check(f"{t} 2: Do now highlights the first task beside two stacked follow-ups",
              len(di) == 3 and di[0]["right"] < di[1]["left"] and di[1]["left"] == di[2]["left"]
              and di[1]["bottom"] <= di[2]["top"] + 1 and di[0]["top"] < di[2]["bottom"]
              and di[0]["bottom"] > di[1]["top"], di)
        check(f"{t} 2: follow-ups share a width and all task content fits",
              len(di) == 3 and di[1]["w"] == di[2]["w"] and not any(x["clip"] for x in di)
              and all(k[1] <= x["right"] + 1 for x in di for k in x["kids"]), di)
        dark = js(page, "()=>[...document.querySelectorAll('button.btn.pri, button.primary')].filter(b=>b.getClientRects().length && !b.closest('#hdrPlanBtn') && b.id !== 'hdrPlanBtn' && !b.closest('header, #tabsMain, .hdr, .tb-r')).map(b=>b.innerText.trim())")
        check(f"{t} 2: exactly ONE dark button on the page under the top bar (Do now item 1)", len(dark) == 1, dark)
        dl = js(page, "()=>[...document.querySelectorAll('[data-td6b-di]')].map(e=>{ const b = e.querySelector('[data-td6c-doact]'); return [b.className, getComputedStyle(b).borderTopWidth, getComputedStyle(b).boxShadow]; })")
        check(f"{t} 2: items 2–3 are plain text links (no outlined button, no box-shadow ring)", all(("btn" not in x[0]) and x[1] == "0px" and x[2] == "none" for x in dl[1:]), dl)
        lbl = js(page, "()=>[...document.querySelectorAll('[data-td6b-di]')].map(e=>({chip:e.querySelector('.pill').innerText, act:e.querySelector('[data-td6c-doact]').innerText.trim(), words:e.querySelector('.pc .m').innerText.trim().split(/\\s+/).length}))")
        check(f"{t} 2: item = time chip · port bar · ticker · ≤ 4 words detail · short action (no 'Homework → unlocks adds')", all((x["words"] <= 4 or x["act"] in ("Open ›", "Check")) and len(x["act"]) <= 12 and x["chip"] in ("now", "today") or x["chip"].startswith("before ") for x in lbl) and all("→" not in x["act"] for x in lbl), lbl)
        # 4 — order of the sections
        sec = js(page, "()=>[...document.querySelectorAll('[data-td6b-card]')].map(c=>[...c.querySelectorAll('[data-td6b-sec]')].map(s=>s.dataset.td6bSec))")
        rank = {"plan": 0, "hold": 1, "ord": 2, "ideas": 3}   # TD6d: Planned → Holding → Ordered → Ideas
        check(f"{t} 4: every card lists Planned → Holding → Ordered → Ideas (empty sections hidden)", all([rank[s] for s in x] == sorted(rank[s] for s in x) for x in sec) and sec[0] == ["hold", "plan", "ideas"] if False else all([rank[s] for s in x] == sorted(rank[s] for s in x) for x in sec), sec)
        check(f"{t} 4: Compounder card = these sections only (no boxed 'COMPOUNDER FIRST' block, no summary line)", js(page, "()=>{ const c = document.querySelector('[data-td6b-card=comp]'); return !c.querySelector('.cp1-grp, [data-cp1-group], [data-cp1-sum], .cp1-sum') && !/COMPOUNDER FIRST/i.test(c.innerText); }"))
        # 5 — row anatomy: no outlined buttons, no COMP tag, no "Long" on Compounder rows
        ob = js(page, "()=>[...document.querySelectorAll('.td6b-card button')].filter(b=>b.getClientRects().length).filter(b=>{ const cs = getComputedStyle(b); return b.classList.contains('btn') || parseFloat(cs.borderTopWidth) > 0 || (cs.boxShadow && cs.boxShadow !== 'none'); }).map(b=>b.className + '|' + b.innerText.trim())")
        check(f"{t} 5: the only outlined control in the cards is Lev’s Swing control",
              len(ob) == 1 and ob[0].startswith("v49-swing|Swing ") and js(page,
                  "()=>!!document.querySelector('[data-td6b-card=sat] button.v49-swing')"), ob)
        check(f"{t} 5: no COMP tag and real Long direction on Compounder position rows", js(page, "()=>{ const c = document.querySelector('[data-td6b-card=comp]'); return !c.querySelector('.tag') && [...c.querySelectorAll('[data-vs-side]')].every(e=>e.dataset.vsSide==='Long' && ['LONG','↑ LONG'].includes(e.innerText.toUpperCase())); }"))
        # 6 — stance = filled pill
        pl = js(page, "()=>[...document.querySelectorAll('.td6b-hd .td6b-l1 .pill')].map(p=>({t:p.innerText, bg:getComputedStyle(p).backgroundColor, br:parseFloat(getComputedStyle(p).borderTopLeftRadius)}))")
        check(f"{t} 6: stance is a FILLED pill on all three cards (Buy first blue · Selective amber · Swing grey)", len(pl) == 3 and all(p["bg"] not in ("rgba(0, 0, 0, 0)", "transparent") and p["br"] >= 10 for p in pl) and [p["t"] for p in pl] == ["Buy first", "Selective", "Swing"], pl)
        cols = {p["t"]: p["bg"] for p in pl}
        check(f"{t} 6: colours — Buy first blue · Selective amber · Swing grey", cols.get("Buy first") == "rgb(232, 239, 251)" and cols.get("Selective") == "rgb(251, 240, 220)" and cols.get("Swing") == "rgb(239, 240, 243)", cols)
        T.setplan(page, comp="riskon", mom="riskon")
        pl2 = js(page, "()=>[...document.querySelectorAll('.td6b-hd .td6b-l1 .pill')].map(p=>[p.innerText, getComputedStyle(p).backgroundColor])")
        check(f"{t} 6: Add-on / Run and Bullish = green", pl2[0] == ["Add-on / Run", "rgb(229, 243, 236)"] and pl2[1] == ["Bullish", "rgb(229, 243, 236)"], pl2)
        T.setplan(page, comp="pullback", mom="riskoff", notes=("Add only after homework is done", "", ""))
        # 7 — Market line
        js(page, """()=>{ window.__td6cPb = pbLatestActive; pbLatestActive = ()=>({assets:{XAUUSD:{stance:'up'}, BTC:{stance:'none'}, US:{stance:'down_flat'}}}); window.__tg = td6cGeneral; td6cGeneral = ()=>[{name:'US 30', kind:'theme', late:25, dt:'', fn:'void 0'}, {name:'Oil', kind:'theme', late:0, dt:'2026-10-20', fn:'void 0'}, {name:'Gold', kind:'idea', late:3, dt:'', fn:'void 0'}]; todayRefresh(true); }""")
        mk = js(page, """()=>{ const m = document.querySelector('[data-td6b-market]'), l = m.querySelector('[data-td6b-mkl]'), mt = m.querySelector('[data-td6b-mkt]'), pb = m.querySelector('[data-td6b-playbook]'), r = m.getBoundingClientRect();
          return {t:l.innerText.replace(/\\s+/g, ' '), h:Math.round(m.getBoundingClientRect().height), gap:Math.round(r.right - pb.getBoundingClientRect().right), sameLine:Math.abs(mt.getBoundingClientRect().top - pb.getBoundingClientRect().top) < 6, late:[...m.querySelectorAll('.pill.pa')].map(p=>p.innerText)}; }""")
        check(f"{t} 7: Market line has macro arrows 'macro XAU ▲ · BTC – · US ▼'", "macro XAU ▲ · BTC – · US ▼" in mk["t"], mk)
        check(f"{t} 7: general ideas on the Market line: 'theme US 30 25 d late ›' (amber pill), max 2 then '+1 ›'", "theme US 30 25 d late ›" in mk["t"] and "+1 ›" in mk["t"] and "Gold" not in mk["t"] and mk["late"] == ["25 d late"], mk)
        check(f"{t} 7: ▸ and Playbook › sit at the end of the line (not floating at the card edge), one line", mk["sameLine"] and mk["gap"] > 60 and mk["h"] <= 60, mk)
        js(page, "()=>{ pbLatestActive = window.__td6cPb; td6cGeneral = window.__tg; todayRefresh(true); }")
        # 9 — fits 1440×900
        sh = js(page, "()=>[document.documentElement.scrollHeight, innerHeight]")
        check(f"{t} 9: 1440×900 shows the whole page with SRTp's data (3 Do now · 1 idea · 1 planned · 2 holding / 6 Mom ideas / Sat empty) — no page scroll", sh[0] <= sh[1], sh)
        mom = js(page, "()=>({ideas:[...document.querySelectorAll('[data-td6b-card=mom] [data-td6b-sec=ideas] .td6c-row')].length, more:(document.querySelector('[data-td6b-more=momideas]')||{}).innerText, sat:(document.querySelector('[data-td6b-card=sat] [data-td6b-body]')||{}).innerText})")
        check(f"{t} 8: Momentum Ideas = max 3 rows + '+3 ›'; Satellite empty = one grey line", mom["ideas"] == 3 and mom["more"] == "+3 ›" and "Nothing here" in mom["sat"], mom)
        check(f"{t} no 'not placed' / 'in Do now ↑' words in the cards", js(page, "()=>!/not placed|in Do now/.test(document.querySelector('[data-td6b-cards]').innerText)"))
        check(f"{t} no ellipsis cut in cards / Do now", js(page, ELL_JS) == [], js(page, ELL_JS))
        shot(page, "td6c-today-1440")
        check(f"{t} no page errors", not pe, pe[:3])
    finally:
        b.close()


def todo_line(pw):
    b, page, pe = T.open_today(pw, 1440)
    js(page, "()=>{v491Parking.set('today.compactLayout',true);v491Parking.set('orders.legacy',true);v491Parking.set('weekend.portLayout',true);v491Parking.set('today.navBadges',true);todayRefresh(true);}")
    t = "[1440 to do]"
    try:
        r = js(page, "()=>{ const s = document.querySelector('[data-td6c-todo]'); const l = s.querySelector('.td6c-tl'); return {txt:l.innerText.replace(/\\s+/g, ' '), h:Math.round(l.getBoundingClientRect().height), tags:[...l.querySelectorAll('button')].map(b=>b.innerText.trim())}; }")
        check(f"{t} To do = one line, no empty counts, add always available", r["h"] <= 48 and "News 0" not in r["txt"] and "Mine 0" not in r["txt"] and "+" in r["txt"], r)
        js(page, """()=>{ window.__ti = ln4TodoItems; ln4TodoItems = M=>[{c:'a', g:'ft', gl:'homework', id:'ft:A', sym:'AAA', t:'AAA homework due today', fn:"void 0"}, {c:'a', g:'ft', gl:'homework', id:'ft:B', sym:'BBB', t:'BBB homework due today', fn:"void 0"}, {c:'g', g:'lt', gl:'living-thesis', gn:6, id:'sk:x', t:'living-thesis 6 more', fn:"void 0"}, {c:'r', id:'r1', t:'Fix the stop on NVDA before the open now please', fn:"void 0"}, {c:'a', id:'r2', t:'playbook: 2026Q4 missing', fn:"void 0"}]; todayRefresh(true); }""")
        r = js(page, "()=>{ const l = document.querySelector('[data-td6c-todo] .td6c-tl'); return {txt:l.innerText.replace(/\\s+/g, ' '), h:Math.round(l.getBoundingClientRect().height)}; }")
        check(f"{t} groups read 'Comp homework 2 ›' · 'living-thesis 6 ›' and the other items sit behind 'Other 2 ›' (one line)", "Comp homework 2 ›" in r["txt"] and "living-thesis 6 ›" in r["txt"] and "Other 2 ›" in r["txt"] and r["h"] <= 48, r)
        js(page, "()=>document.querySelector('[data-td6c-todo] [data-ln4-todomore]').click()"); page.wait_for_timeout(200)
        check(f"{t} 'Other 2 ›' opens the list under the line (same section — no new block)", js(page, "()=>document.querySelectorAll('[data-td6c-todo] [data-ln4-todolist=other] button').length") == 2)
        js(page, "()=>{ ln4TodoItems = window.__ti; td6bTodoAll = false; todayRefresh(true); }")
        js(page, "()=>document.querySelector('[data-td6c-mine], [data-td5-plus]').click()"); page.wait_for_timeout(200)
        check(f"{t} my to-dos stay reachable: Mine or + opens the list inside the To do section", js(page, "()=>!!document.querySelector('[data-td6c-todo] [data-td6c-minelist]')"))
        js(page, "()=>{ td6cMineOpen = false; td5Open = false; todayRefresh(true); }")
        js(page, "()=>{ window.__ex = ln4Exec; ln4Exec = ()=>({x:2, y:2}); todayRefresh(true); }")
        check(f"{t} Exec 2/2 ✓ sits on the same line", "Exec 2/2 ✓" in js(page, "()=>document.querySelector('[data-td6c-todo] .td6c-tl').innerText"))
        check(f"{t} no page errors", not pe, pe[:3])
    finally:
        b.close()


def rows(pw):
    b, page, pe = T.open_today(pw, 1440, full=True)
    js(page, "()=>{v491Parking.set('today.compactLayout',true);v491Parking.set('orders.legacy',true);v491Parking.set('weekend.portLayout',true);v491Parking.set('today.navBadges',true);todayRefresh(true);}")
    t = "[1440 rows]"
    try:
        T.setplan(page)
        act = js(page, "()=>[...document.querySelectorAll('.td6c-row')].map(r=>({card:r.closest('[data-td6b-card]').dataset.td6bCard, sec:r.closest('[data-td6b-sec]').dataset.td6bSec, sym:r.querySelector('.sym').innerText, a:r.querySelector('.td6c-act').innerText.trim(), tone:r.querySelector('.td6c-act').classList.contains('a') ? 'amber' : 'grey', qty:r.querySelector('.vs2-qty')?.innerText, l2:r.querySelector('.l2').innerText.replace(/\\s+/g, ' ')}))")
        by = {(x["card"], x["sym"]): x for x in act}
        check(f"{t} labels ≤ 12 characters on every row action", all(len(x["a"]) <= 12 for x in act), [x["a"] for x in act])
        check(f"{t} Holding: price within 0.5R of the stop → amber 'Near stop ›' + 'SL 55 · 0.2R from stop · −$…'", by[("mom", "NSTP")]["a"] == "Near stop ›" and by[("mom", "NSTP")]["tone"] == "amber" and re.search(r"SL\s*55\b.*0\.2R from stop · −\$", by[("mom", "NSTP")]["l2"]), by.get(("mom", "NSTP")))
        check(f"{t} Holding: 3R reached (Momentum) → amber 'Sell ⅓ ›' + '3R 75 hit'", by[("mom", "PLTR")]["a"] == "Sell ⅓ ›" and by[("mom", "PLTR")]["tone"] == "amber" and by[("mom", "PLTR")]["l2"].endswith("3R 75 hit"), by.get(("mom", "PLTR")))
        check(f"{t} Holding: Compounder add-on locked by homework → amber 'Homework ›' + '#15 · SL 250 · −$… · adds locked'", by[("comp", "GOOGL")]["a"] == "Homework ›" and by[("comp", "GOOGL")]["tone"] == "amber" and by[("comp", "GOOGL")]["qty"] == "#15" and re.search(r"SL\s*250\b.*−\$", by[("comp", "GOOGL")]["l2"]) and by[("comp", "GOOGL")]["l2"].endswith("adds locked"), by.get(("comp", "GOOGL")))
        check(f"{t} Ordered: 'Filled? ›' (amber from 1 day) + 'limit 120 · waiting 1 d'", by[("mom", "NVDA")]["a"] == "Filled? ›" and by[("mom", "NVDA")]["tone"] == "amber" and by[("mom", "NVDA")]["l2"] == "Entry 120 Stop 110 Size #50 3R 150 · −$500 · waiting 1 d", by.get(("mom", "NVDA")))
        check(f"{t} Planned: saved, not placed → amber 'Place ›' + 'Entry 70 SL 64 Size #36 · −$216' (no 'not placed' word)", by[("comp", "CCC")]["a"] == "Place ›" and by[("comp", "CCC")]["tone"] == "amber" and re.match(r"Entry\s*70\s*Stop\s*64\s*Size\s*#36\s*5R 100 · −\$", by[("comp", "CCC")]["l2"]), by.get(("comp", "CCC")))
        check(f"{t} Planned (not near entry, nothing due): grey 'Open ›' · Ideas (no plan): grey 'Plan ›' (Compounder) / 'Homework ›' (Momentum)", by[("mom", "ANET")]["tone"] == "grey" and by[("comp", "SCC.BK")]["a"] == "Plan ›" and by[("comp", "SCC.BK")]["tone"] == "grey" and by[("mom", "ASML")]["a"] == "Homework ›", [by.get(("mom", "ANET")), by.get(("comp", "SCC.BK")), by.get(("mom", "ASML"))])
        check(f"{t} Ideas: SCC.BK = 'Near 40-wk' pill · '−3%' · 'no zone · homework 0/3' (no boxed COMPOUNDER FIRST block)", by[("comp", "SCC.BK")]["l2"] == "−3% · no zone · homework 0/3" and js(page, "()=>{ const r = [...document.querySelectorAll('.td6c-row')].find(x=>x.querySelector('.sym').innerText === 'SCC.BK'); return /Near 40-wk/.test(r.innerText) && /−3%/.test(r.querySelector('[data-td6c-key]').innerText); }"))
        # click per row type — each opens something real
        def click(sel, probe, name):
            js(page, "()=>{ ['bdDrawer', 'bdPop'].forEach(i=>{ const e = document.getElementById(i); if(e) e.remove(); }); try{ coreSheetClose(); }catch(e){} try{ switchTab('today'); }catch(e){} }")
            page.wait_for_timeout(150)
            js(page, "(s)=>{ window.__hit = null; document.querySelector(s).click(); }", sel); page.wait_for_timeout(450)
            ok = js(page, probe)
            check(f"{t} click: {name}", ok, js(page, "()=>({tab:activeTab, drawer:!!document.querySelector('#bdDrawer.on'), sheet:!!document.querySelector('.core-sheet, #bdPop, #ltOverlay.show')})"))
        row = lambda sym: f"[data-td6b-it] [data-td6b-act]:is([data-td6b-act$=':{sym}'])"
        def sel(key): return f"[data-td6b-act='{key}']"
        keys = js(page, "()=>td6bItems().map(x=>[x.sym, x.key])"); K = {s: k for s, k in keys}
        click(sel(K["NSTP"]), "()=>!!document.querySelector('#bdDrawer.on')", "Near stop › → the Manage sheet (plan drawer) opens")
        click(sel(K["ANET"]), "()=>!!document.querySelector('#bdDrawer.on')", "Open › (Planned, nothing due) → the plan drawer")
        click(sel(K["PLTR"]), "()=>!!document.querySelector('[data-mt1-qty], #mt1Qty')", "Sell ⅓ › → the MT1 sell-⅓ sheet")
        click(sel(K["NVDA"]), "()=>!!document.querySelector('.core-sheet') && coreDlg && coreDlg.kind === 'buy1'", "Filled? › → the Record-fill sheet")
        click(sel(K["CCC"]), "()=>!!document.querySelector('#bdPop')", "Place › → the Place order sheet")
        click(sel(K["GOOGL"]), "()=>activeTab === 'watch' || !!document.querySelector('[data-hw1], [data-hw-page], #hwPage')", "Homework › → the Homework page")
        click(sel(K["SCC.BK"]), "()=>!!document.querySelector('#cnTicker') && document.querySelector('#cnTicker').value.replace(/\\.BK$/, '') === 'SCC'", "Plan › → New plan prefilled with the ticker")
        # spy for the ones that need engine state: the link must call the intended opener (Exit 50% / Move stop / Check)
        js(page, """()=>{ window.__calls = []; ['rxExit50Open', 're1SatStopOpen', 'coreStopOpen', 'mt1Open', 'rxCloseRest', 'nt1OpenMy', 'bdAddon', 'td3Screen'].forEach(n=>{ const o = window[n]; window[n] = function(){ window.__calls.push(n); }; }); }""")
        mk = lambda label, fn, tone='a': {"label": label, "fn": fn, "tone": tone}
        js(page, """()=>{ const base = td6bItems(); const mkA = (key, label, fn, extra)=>{ const x = Object.assign({}, base.find(y=>y.key === key)); x._a = Object.assign({label, tone:'a', fn, l2:'x', detail:'d', dn:12}, extra || {}); return x; };
          window.__syn = [mkA(base.find(y=>y.sym === 'GOOGL').key, 'Exit 50% ›', "rxExit50Open('x')"), mkA(base.find(y=>y.sym === 'AAPL').key, 'Move stop ›', "coreStopOpen('y')"), mkA(base.find(y=>y.sym === 'NSTP').key, 'Close rest ›', "rxCloseRest('z')")];
          const keep = base.filter(y=>!window.__syn.some(s=>s.key === y.key)); td6bItems = ()=>keep.concat(window.__syn); todayRefresh(true); }""")
        for lb, fnn in (("Exit 50% ›", "rxExit50Open"), ("Move stop ›", "coreStopOpen"), ("Close rest ›", "rxCloseRest")):
            js(page, "()=>{ window.__calls = []; }")
            js(page, "(l)=>{ [...document.querySelectorAll('.td6c-act')].find(b=>b.innerText.trim() === l).click(); }", lb)
            check(f"{t} click: {lb} calls {fnn} (the existing sheet)", js(page, "()=>window.__calls") == [fnn], js(page, "()=>window.__calls"))
        check(f"{t} no page errors", not pe, pe[:3])
    finally:
        b.close()


def focus(pw):
    b, page, pe = T.open_today(pw, 1440, watch=False)
    js(page, "()=>{v491Parking.set('today.compactLayout',true);v491Parking.set('orders.legacy',true);v491Parking.set('weekend.portLayout',true);v491Parking.set('today.navBadges',true);todayRefresh(true);}")
    t = "[1440 focus]"
    try:
        T.seed_watch(page, mom=[("AAA", 80, "XLK"), ("BBB", 97, "XLP"), ("CCC", 91, "XLV"), ("DDD", 91, "XLC")], comp=[("KO", "US", -0.10), ("PEP", "US", 0.01), ("SCC", "TH", -0.03)])
        js(page, "()=>{ window.__hs = ln4HotSectors; ln4HotSectors = ()=>[{etf:'XLC'}]; todayRefresh(true); }")
        rows_ = lambda card: js(page, "(c)=>[...document.querySelectorAll('[data-td6b-card=' + c + '] [data-td6b-sec=ideas] .td6c-row')].map(r=>[r.querySelector('.sym').innerText, (r.querySelector('[data-td6c-key]')||{innerText:''}).innerText.trim()])", card)
        mom = rows_("mom"); comp = rows_("comp")
        check(f"{t} Momentum ideas sort by RS (highest first; hot-sector names first on a tie) · key number 'RS 97'", [x[0] for x in mom] == ["BBB", "DDD", "CCC"] and mom[0][1] == "RS 97", mom)
        check(f"{t} Compounder ideas sort by |% vs 40-wk| (closest first) · key number '−3%' (plain)", [x[0] for x in comp] == ["PEP", "SCC.BK", "KO"] and comp[1][1] == "−3%" and comp[0][1] == "+1%", comp)
        js(page, "()=>{ ln4HotSectors = window.__hs; todayRefresh(true); }")
        check(f"{t} no page errors", not pe, pe[:3])
    finally:
        b.close()


def narrow(pw, w):
    b, page, pe = T.open_today(pw, w, 900 if w > 600 else 844, full=True)
    js(page, "()=>{v491Parking.set('today.compactLayout',true);v491Parking.set('orders.legacy',true);v491Parking.set('weekend.portLayout',true);v491Parking.set('today.navBadges',true);todayRefresh(true);}")
    t = "[%d]" % w
    try:
        js(page, """()=>{ const base = td6bItems(); const mk = (key, sec, label, tone, l2, dn)=>({port:'sat', sec, it:{id:key, kind:'sat', ref:{bias:'Short'}, sym:'XAUUSD', status:sec, entry:2400, sl:2412, pct:1, R:null, acct:tdHome()}, o:null, dist:1, sym:'XAUUSD', key:'b:' + key, _a:{label, tone, fn:'void 0', l2, detail:'d', dn}});
          const sat = [mk('s1', 'hold', 'Manage ›', 'g', 'stop 2,412 · <span class="b">0.6R to TP1</span>', null), mk('s2', 'ord', 'Filled? ›', 'a', 'limit 2,380 · waiting 2 d', 20), mk('s3', 'plan', 'Place ›', 'a', 'buy #0.19 @ 2,380 · <span class="td6b-r">−$285</span>', 30)];
          sat[1].sym = 'BTCUSD'; sat[2].sym = 'BRENT'; td6bItems = ()=>base.concat(sat); todayRefresh(true); }""")
        for comp, mom in (("pullback", "riskoff"), ("riskon", "riskon")):
            T.setplan(page, comp=comp, mom=mom, big={"k": "XAUUSD", "dir": "up", "tf": "Day", "idea": ""})
            if w <= 600: js(page, "()=>{ ['comp','mom','sat'].forEach(p=>{ td6bOpen[p] = true; }); todayRefresh(true); }")
            res = js(page, L1_JS)
            bad = [x for x in res if x["clipped"] or x["past"] or (x["lines"] > 2.1 if x["head"] else x["wrap"])]
            check(f"{t} {comp}/{mom}: card headings may wrap to two lines; row labels stay on one line and fit", res and not bad, bad[:3])
        if w > 600:
            di = js(page, "()=>[...document.querySelectorAll('[data-td6b-di]')].map(e=>({left:Math.round(e.getBoundingClientRect().left),right:Math.round(e.getBoundingClientRect().right),top:Math.round(e.getBoundingClientRect().top),bottom:Math.round(e.getBoundingClientRect().bottom), clip:e.scrollWidth > e.clientWidth + 1, pc:(()=>{ const p = e.querySelector('.pc'); return p.scrollWidth > p.clientWidth + 1; })()}))")
            check(f"{t} Do now keeps the lead task beside two stacked follow-ups without clipping", len(di) == 3 and di[0]["right"] < di[1]["left"] and di[1]["left"] == di[2]["left"] and di[1]["bottom"] <= di[2]["top"] + 1 and not any(x["clip"] or x["pc"] for x in di), di)
        sat = js(page, "()=>[...document.querySelectorAll('[data-td6b-card=sat] [data-td6b-sec]')].map(s=>s.dataset.td6bSec)")
        check(f"{t} Satellite card lists Planned → Holding → Ordered (rows exist for the one-line check)", sat == ["plan", "hold", "ord"], sat)
        if w <= 600:
            check(f"{t} no horizontal overflow", js(page, "()=>document.documentElement.scrollWidth <= innerWidth + 1"))
            st = js(page, "()=>{ const c = [...document.querySelectorAll('.td6b-card')].map(x=>x.getBoundingClientRect()); return c.every((r, i)=>i === 0 || r.top >= c[i-1].bottom - 1) && c.every(r=>Math.abs(r.width - c[0].width) < 2); }")
            check(f"{t} cards stacked", st)
            dg = js(page, "()=>[...document.querySelectorAll('[data-td6b-di]')].map(e=>Math.round(e.getBoundingClientRect().left))")
            check(f"{t} Do now stacked (one item per row), same rules", len(set(dg)) == 1 and len(dg) == 3, dg)
        check(f"{t} no ellipsis cut in cards / Do now", js(page, ELL_JS) == [], js(page, ELL_JS))
        small = js(page, "()=>[...document.querySelectorAll('[data-td6b-card] .td6c-act, [data-td6b-di] button')].filter(b=>b.getClientRects().length).map(b=>{ const r = b.getBoundingClientRect(); return [b.innerText.trim(), Math.round(r.height)]; })")
        if w <= 600: check(f"{t} tap targets ≥ 44 px (row links + Do now buttons; IPH1 hit areas count)", all(h >= 43 for _, h in small), small)
        if w == 390: shot(page, "td6c-today-390")
        check(f"{t} no page errors", not pe, pe[:3])
    finally:
        b.close()


def phone_fixture(pw):
    b, page, pe = T.open_today(pw, 390, 844)
    js(page, "()=>{v491Parking.set('today.compactLayout',true);v491Parking.set('orders.legacy',true);v491Parking.set('weekend.portLayout',true);v491Parking.set('today.navBadges',true);todayRefresh(true);}")
    try:
        T.setplan(page, comp="pullback", mom="riskoff")
        js(page, "()=>{ td6bOpen = {}; todayRefresh(true); const s = document.createElement('style'); s.textContent = '@media (max-width:600px){#tabsMain{display:none!important}}'; document.head.appendChild(s); }")
        page.wait_for_timeout(300)
        shot(page, "td6c-today-390")
    finally:
        b.close()


def classic_parity(pw):
    # Check the default mockup presentation before any parked layout is restored.
    for w, h in ((1440,900), (390,844), (375,667), (320,640)):
        b, page, pe = T.open_today(pw,w,h)
        try:
            T.setplan(page)
            current = js(page, """()=>({
                cards:[...document.querySelectorAll('#tabToday .dailyDE .matrix .portblock')].map(e=>e.dataset.td6bCard),
                width:document.documentElement.scrollWidth,
                actions:!!document.querySelector('#tabToday .dailyDE [data-td6b-do]'),
                budget:!!document.querySelector('#tabToday .dailyDE .dailyBudget')
            })""")
            check(f"[{w}] current Today shows actions, budget and three portfolios without overflow",
                  current["cards"]==["comp","mom","sat"] and current["actions"] and current["budget"] and current["width"]<=w,current)
            page.locator("#tabToday .dailyTools .newPlanDE").click(timeout=4000)
            form = page.locator("#deDraft")
            form.wait_for(state="visible",timeout=4000)
            check(f"[{w}] new plan strategy and account selectors fit",
                  all(form.locator(f'select[name="{name}"]').is_visible() for name in ("strategy","account"))
                  and form.evaluate("f=>f.getBoundingClientRect().left>=0 && f.getBoundingClientRect().right<=innerWidth"))
            page.keyboard.press("Escape")
            form.wait_for(state="hidden",timeout=4000)
            page.evaluate("()=>{v491Parking.set('orders.legacy');todayRefresh(true)}")
            T.setplan(page)
            layout = js(page, """()=>{const box=s=>{const el=document.querySelector(s),r=el.getBoundingClientRect();return {w:r.width,h:r.height,t:r.top,b:r.bottom}};return {page:document.documentElement.scrollHeight,width:document.documentElement.scrollWidth,market:box('[data-td6b-market]'),todo:box('[data-td6c-todo]'),board:box('[data-td6b-cards]'),bar:box('[data-mp-week] .bar'),cards:[...document.querySelectorAll('[data-td6b-card]')].map(e=>e.dataset.td6bCard)}}""")
            check(f"[{w} classic] all three cards, Market, To do and Momentum meter visible in correct order", layout["cards"]==["comp","mom","sat"] and layout["bar"]["w"]>0 and layout["bar"]["h"]>0 and layout["market"]["h"]>0 and layout["todo"]["h"]>0 and layout["board"]["b"]<=layout["market"]["t"] and layout["market"]["b"]<=layout["todo"]["t"],layout)
            check(f"[{w} classic] no horizontal overflow; desktop fits all content", layout["width"]<=w and (w!=1440 or layout["page"]<=h and layout["todo"]["b"]<=h),layout)
            if w == 320:
                widths = js(page, """()=>Array.from(document.querySelectorAll('[data-td6b-di] .grow'),e=>e.offsetWidth)""")
                check("Do now text keeps usable width when icons disappear", bool(widths) and min(widths)>=120, widths)
            js(page,"()=>td3SetMode('w')")
            wk=js(page,"""()=>({keys:[...document.querySelectorAll('.v491-week-list [data-td3-wk]')].map(e=>e.dataset.td3Wk),width:document.documentElement.scrollWidth,week:document.querySelector('.v491-week-actions select').value,current:tdMonday(thaiToday()),count:document.querySelector('[data-td3-wkcnt]').innerText,n:td3WeekModel({today:thaiToday()}).n})""")
            check(f"[{w} classic] Weekend eight task mappings, current week and real progress", wk["keys"]==["wk_impact","wk_ports","wk_news","wk_cands","wk_ideas","wk_stops","wk_chg","wk_exec"] and wk["week"]==wk["current"] and f'{wk["n"]} จาก 8' in wk["count"] and wk["width"]<=w,wk)
            check(f"[{w} classic] no page errors",not pe,pe[:3])
        finally:
            b.close()


def main():
    with sync_playwright() as pw:
        classic_parity(pw)
        structure(pw)
        todo_line(pw)
        rows(pw)
        focus(pw)
        for w in (1440, 1280, 390, 375):
            narrow(pw, w)
        if SHOT: phone_fixture(pw)
    bad = [r for r in results if not r[1]]
    print(f"SUMMARY td6c: {len(results)} checks, {len(bad)} failing")
    for r in bad: print("FAIL", r[0])
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
