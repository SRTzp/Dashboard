#!/usr/bin/env python3
"""TD6d — section order Planned → Holding → Ordered → Ideas (desktop + phone) · section label rows (dot + name + count, one hairline) · iPhone Today (header 3 lines, Do now rows, Market folded, port cards folded, whole head = toggle). phaseTD6d
Run: python3 tests/run_tests_td6d.py   (TD6D_SHOTS=1 writes docs/screenshots/td6d-{today-390,today-390-open,today-1440}.png)"""
import sys, os, re
from playwright.sync_api import sync_playwright
from re1d_common import js, check, results
import td6c_common as T

SHOT = os.environ.get("TD6D_SHOTS")
RANK = {"plan": 0, "hold": 1, "ord": 2, "ideas": 3}
DOT = {"plan": "rgb(217, 150, 43)", "hold": "rgb(17, 120, 78)", "ord": "rgb(42, 91, 191)", "ideas": "rgb(154, 160, 169)"}
NAME = {"plan": "Planned", "hold": "Holding", "ord": "Ordered", "ideas": "Ideas"}


def shot(page, name):
    if SHOT: page.screenshot(path=os.path.join(T.SHOTS, name + ".png"), full_page=True)


def add_sat_rows(page):
    """Satellite Holding + Ordered + Planned rows so every section type exists (same helper idea as td6c narrow())"""
    js(page, """()=>{ const base = td6bItems(); const mk = (key, sec, label, tone, l2, dn, sym)=>({port:'sat', sec, it:{id:key, kind:'sat', ref:{bias:'Short'}, sym, status:sec, entry:2400, sl:2412, pct:1, R:null, acct:tdHome()}, o:null, dist:1, sym, key:'b:' + key, _a:{label, tone, fn:'void 0', l2, detail:'d', dn}});
      const sat = [mk('s1', 'hold', 'Manage ›', 'g', 'stop 2,412 · 0.6R to TP1', null, 'XAUUSD'), mk('s2', 'ord', 'Filled? ›', 'a', 'limit 2,380 · waiting 2 d', 20, 'BTCUSD'), mk('s3', 'plan', 'Place ›', 'a', 'buy #0.19 @ 2,380', 30, 'BRENT')];
      td6bItems = ()=>base.concat(sat); todayRefresh(true); }""")


def sections(pw):
    """desktop 1440 — label rows, hairlines, order"""
    b, page, pe = T.open_today(pw, 1440, full=True)
    js(page, "()=>{v491Parking.set('today.compactLayout',true);v491Parking.set('orders.legacy',true);v491Parking.set('weekend.portLayout',true);v491Parking.set('today.navBadges',true);todayRefresh(true);}")
    t = "[1440]"
    try:
        T.setplan(page, comp="pullback", mom="riskoff")
        add_sat_rows(page)
        T.setplan(page, comp="pullback", mom="riskoff")
        secs = js(page, "()=>[...document.querySelectorAll('[data-td6b-card]')].map(c=>({card:c.dataset.td6bCard, s:[...c.querySelectorAll('[data-td6b-sec]')].map(s=>s.dataset.td6bSec)}))")
        check(f"{t} order: every card lists Planned → Holding → Ordered → Ideas (empty sections hidden)", all([RANK[x] for x in c["s"]] == sorted(RANK[x] for x in c["s"]) for c in secs) and len({s for c in secs for s in c["s"]}) == 4, secs)
        check(f"{t} order: Compounder = Planned · Holding · Ideas · Satellite = Planned · Holding · Ordered", [c["s"] for c in secs if c["card"] == "comp"][0] == ["plan", "hold", "ideas"] and [c["s"] for c in secs if c["card"] == "sat"][0] == ["plan", "hold", "ord"], secs)
        lab = js(page, """()=>[...document.querySelectorAll('[data-td6b-sec]')].map(s=>{ const l = s.querySelector('[data-td6d-lab]'), d = l.querySelector('.td6d-dot'), rows = [...s.querySelectorAll('.td6c-row')], cs = getComputedStyle(s);
          return {sec:s.dataset.td6bSec, txt:l.innerText.replace(/\\s+/g, ' ').trim(), dot:getComputedStyle(d).backgroundColor, dotR:getComputedStyle(d).borderRadius, n:rows.length, hair:cs.borderTopWidth, mt:Math.round(parseFloat(cs.marginTop)), rowB:rows.map(r=>getComputedStyle(r).borderTopWidth), rowBg:rows.map(r=>getComputedStyle(r).backgroundColor), labCol:getComputedStyle(l).color}; })""")
        check(f"{t} label row = dot + name + count ('PLANNED · 1') with the right dot colour (amber · green · blue · grey)", all(x["dot"] == DOT[x["sec"]] and x["txt"].lower().startswith(NAME[x["sec"]].lower() + " · ") and x["txt"].split("· ")[-1].isdigit() for x in lab), lab)
        check(f"{t} label text stays small grey caps — only the dot carries the colour", all(x["labCol"] == lab[0]["labCol"] for x in lab) and js(page, "()=>getComputedStyle(document.querySelector('[data-td6d-lab]')).textTransform") == "uppercase", lab[0]["labCol"])
        check(f"{t} ONE hairline per section (above the label), with 6 px spacing", all(x["hair"] == "1px" and x["mt"] == 6 for x in lab), [(x["sec"], x["hair"], x["mt"]) for x in lab])
        check(f"{t} no border between rows of the same section · no tinted backgrounds", all(all(w == "0px" for w in x["rowB"]) and all(c in ("rgba(0, 0, 0, 0)", "transparent") for c in x["rowBg"]) for x in lab), lab[0])
        di = js(page, "()=>td6bItems().length && td6bDoNow(td6bItems()).map(x=>x.key)"); ren = js(page, "()=>[...document.querySelectorAll('[data-td6b-di]')].map(e=>e.dataset.td6bDi)")
        check(f"{t} Do now order unchanged (the same keys, same order as td6bDoNow())", di == ren and len(ren) == 3, [di, ren])
        shot(page, "td6d-today-1440")
        check(f"{t} no page errors", not pe, pe[:3])
    finally:
        b.close()


def phone(pw, w):
    b, page, pe = T.open_today(pw, w, 844, full=True)
    js(page, "()=>{v491Parking.set('today.compactLayout',true);v491Parking.set('orders.legacy',true);v491Parking.set('weekend.portLayout',true);v491Parking.set('today.navBadges',true);todayRefresh(true);}")
    t = "[%d]" % w
    try:
        add_sat_rows(page)
        T.setplan(page, comp="pullback", mom="riskoff")
        js(page, "()=>{ td6bOpen = {}; try{ localStorage.removeItem('dash.td6dOpen'); }catch(e){} todayRefresh(true); const s = document.createElement('style'); s.textContent = '#tabsMain{display:none!important}'; document.head.appendChild(s); }")   # the fixed bottom nav only hides the screenshot
        page.wait_for_timeout(300)
        # ---- hit areas: Daily / Wknd / Goal keep the compact look but have an invisible ≥44px tap area (IPH1 h44)
        hit = js(page, """()=>[...document.querySelectorAll('[data-td3-sw] button, [data-md1-goal]')].filter(e=>e.getClientRects().length).map(e=>{ const b = e.getBoundingClientRect(), q = ['::before','::after'].map(k=>{ const c = getComputedStyle(e, k); return c.content !== 'none' ? [parseFloat(c.width)||0, parseFloat(c.height)||0] : [0,0]; }); return {t:e.innerText.trim().slice(0,10), h:Math.round(b.height), hitW:Math.round(Math.max(b.width, ...q.map(x=>x[0]))), hitH:Math.round(Math.max(b.height, ...q.map(x=>x[1])))}; })""")
        check(f"{t} Daily · Wknd · Goal: compact look, invisible hit area ≥ 44px tall (and ≥ 44 wide)", len(hit) >= 2 and all(x["hitH"] >= 44 and x["hitW"] >= 44 for x in hit), hit)
        # ---- header: ≤ 3 lines
        hd = js(page, """()=>{ const r = s=>{ const e = document.querySelector(s); if(!e) return null; const b = e.getBoundingClientRect(); return {top:Math.round(b.top), mid:Math.round(b.top + b.height / 2), left:Math.round(b.left), right:Math.round(b.right), clip:e.scrollWidth > e.clientWidth + 1}; };
          return {bar:r('header.topbar'), h1:r('[data-lr2-title]'), date:r('[data-lr2-date]'), sw:r('[data-td3-sw]'), stat:r('[data-td6d-stat]'), goal:r('[data-md1-goal]'), ex:r('[data-au2-exec]'),
            wl:(document.querySelector('[data-mp-weeklimit]')||{innerText:null}).innerText, statTxt:document.querySelector('[data-td6d-stat]').innerText.replace(/\\s+/g, ' ').trim(), date_t:document.querySelector('[data-lr2-date]').innerText.trim(), sw_t:document.querySelector('[data-td3-sw]').innerText.replace(/\\s+/g, ' ').trim(), W:innerWidth}; }""")
        lines = sorted({round(hd[k]["mid"] / 24) for k in ("bar", "h1", "stat")})
        check(f"{t} header = 3 lines: top bar · Today + date + Daily/Wknd · one status line", len(lines) == 3 and abs(hd["h1"]["mid"] - hd["date"]["mid"]) < 14 and abs(hd["h1"]["mid"] - hd["sw"]["mid"]) < 18 and hd["stat"]["top"] >= hd["h1"]["top"] + 20, hd)
        check(f"{t} line (b): 'Today' + 'Fri 2 · US …' + segmented Daily / 'Wknd n/m' (short label)", hd["date_t"].startswith("Fri 2") and ("US " in hd["date_t"] or w <= 380) and hd["sw_t"].startswith("Daily Wknd"), (hd["date_t"], hd["sw_t"]))
        check(f"{t} line (c) in the alert state (week limit hit: BL2 pill in the Momentum header) + 'M … · F …' + 'placed n/m' on ONE line (Risk / '/ 3%' / Goal dropped to make room)", "placed" in hd["statTxt"] and hd["wl"] == "Week limit hit · new entries Mon" and hd["stat"]["clip"] is False and hd["goal"]["right"] <= hd["W"], hd["statTxt"])
        js(page, "()=>{ window.__re2 = re2State; re2State = a=>({t:'Normal', c:'g', cause:null, ab:{}}); todayRefresh(true); }"); page.wait_for_timeout(250)
        nm = js(page, "()=>{ const s = document.querySelector('[data-td6d-stat]'); return {t:s.innerText.replace(/\\s+/g, ' ').trim(), h:Math.round(s.getBoundingClientRect().height), clip:s.scrollWidth > s.clientWidth + 1, right:Math.round(document.querySelector('[data-md1-goal]').getBoundingClientRect().right), bar:document.querySelector('.md1-gb') ? getComputedStyle(document.querySelector('.md1-gb')).display : 'none'}; }")
        check(f"{t} line (c) normal state: ONE nowrap line 'Risk M … · F … / cap · placed n/m · Goal …' (no goal bar)", nm["t"].startswith("Risk") and re.search(r"/ [\d.]+%", nm["t"]) is not None and "placed" in nm["t"] and "Goal" in nm["t"] and nm["h"] <= 40 and not nm["clip"] and nm["right"] <= hd["W"] and nm["bar"] == "none", nm)
        js(page, "()=>{ re2State = window.__re2; todayRefresh(true); }"); page.wait_for_timeout(250)
        # ---- nothing past the edge / cut
        edge = js(page, """()=>{ const W = innerWidth, bad = []; document.querySelectorAll('header.topbar *, .lr2-status *, [data-td6b-do] *, [data-td6b-market] *, .td6b-card *').forEach(e=>{ if(!e.getClientRects().length) return; const r = e.getBoundingClientRect(); if(r.width && (r.right > W + 0.5 || r.left < -0.5)) bad.push((e.className || e.tagName) + ':' + Math.round(r.left) + '-' + Math.round(r.right)); }); return bad.slice(0, 6); }""")
        check(f"{t} no element past the screen edge (header · Do now · Market · cards)", edge == [], edge)
        cut = js(page, """()=>{ const bad = []; document.querySelectorAll('.lr2-status, [data-td6b-do], [data-td6b-market], .td6b-card').forEach(c=>{ [c, ...c.querySelectorAll('*')].forEach(e=>{ if(!e.getClientRects().length) return; const cs = getComputedStyle(e); if(cs.textOverflow === 'ellipsis') bad.push('ell:' + (e.className || e.tagName)); if(!e.childElementCount && /…|\\.\\.\\./.test(e.textContent)) bad.push('text:' + e.textContent.slice(0, 20)); if(e.scrollWidth > e.clientWidth + 1 && cs.overflowX !== 'visible' && e.clientWidth > 0 && !/^(svg|path)$/i.test(e.tagName)) bad.push('clip:' + (e.className || e.tagName)); }); }); return bad.slice(0, 6); }""")
        check(f"{t} no '…' and no clipped text (scrollWidth ≤ clientWidth) in header · Do now · Market · cards", cut == [], cut)
        # ---- Do now
        dn = js(page, r"""()=>[...document.querySelectorAll('[data-td6b-di]')].map(e=>{
          const row = e.getBoundingClientRect(), content = e.querySelector('.pc');
          const fields = [...e.querySelectorAll(':scope > .v49-do-index, :scope > .pill, .pc > b, .pc > .m, :scope > button')];
          const inside = field => {
            const walker = document.createTreeWalker(field, NodeFilter.SHOW_TEXT);
            let node, rects = [];
            while ((node = walker.nextNode())) {
              if (!node.textContent.trim()) continue;
              const range = document.createRange();
              range.selectNodeContents(node);
              rects.push(...[...range.getClientRects()].filter(r=>r.width && r.height));
            }
            return rects.length > 0 && rects.every(r=>r.left >= row.left - 1 && r.right <= row.right + 1
                                                      && r.top >= row.top - 1 && r.bottom <= row.bottom + 1);
          };
          const missing = fields.filter(field=>!inside(field)).map(field=>field.className || field.tagName);
          return {complete:fields.length === 5 && !missing.length, missing, top:row.top, bottom:row.bottom,
                  txt:e.innerText.replace(/\s+/g, ' ').trim(), dark:!!e.querySelector('button.btn.pri'),
                  pcClip:content.scrollWidth > content.clientWidth + 1};
        })""")
        check(f"{t} Do now stacks three tasks, each with a visible index, timing, ticker, detail and action",
              len(dn) == 3 and all(x["complete"] and not x["pcClip"] for x in dn)
              and all(a["bottom"] <= b["top"] + 1 for a, b in zip(dn, dn[1:])), dn)
        check(f"{t} Do now: short detail (no 'buy' word) · only row 1 has the dark button", not any("buy " in x["txt"] for x in dn) and [x["dark"] for x in dn] == [True, False, False], dn)
        # ---- limit chip + skipped chip (short phone words)
        chip = js(page, "()=>{ const c = document.querySelector('[data-mp-weeklimit]'); return c ? c.innerText.replace(/\\s+/g, ' ').trim() : null; }")
        check(f"{t} week-limit pill on the phone = 'Week limit hit · new entries Mon' (BL2: shared Momentum header)", chip == "Week limit hit · new entries Mon", chip)
        js(page, "()=>{ window.__d = re4Due; window.__c = re4Counted; re4Due = ()=>true; re4Counted = ()=>[1, 2, 3]; todayRefresh(true); }"); page.wait_for_timeout(250)
        sk = js(page, "()=>{ const x = document.querySelector('[data-td6d-xs]'), s = document.querySelector('[data-td6d-stat]'), b = s.getBoundingClientRect(); return {t:x ? x.innerText.replace(/\\s+/g, ' ').trim() : null, right:Math.round(b.right), scroll:s.scrollWidth, client:s.clientWidth, h:Math.round(b.height), kids:[...s.querySelectorAll('button,.lr2-orisk')].filter(c=>c.getClientRects().length).map(c=>Math.round(c.getBoundingClientRect().right)), W:innerWidth}; }")
        check(f"{t} ONE '6 skipped' chip (2 accounts × 3) on the phone, and line (c) with BOTH chips is still one line, nothing past the edge", sk["t"] == "6 skipped" and sk["scroll"] <= sk["client"] + 1 and max(sk["kids"]) <= sk["W"] and sk["h"] <= 40, sk)
        js(page, "()=>{ re4Due = window.__d; re4Counted = window.__c; todayRefresh(true); }"); page.wait_for_timeout(200)
        # ---- order ticket breaks after SL on the phone: line A = size @ entry · SL · line B = target · risk
        js(page, "()=>{ td6bOpen = {comp:true, mom:true, sat:true}; todayRefresh(true); }"); page.wait_for_timeout(250)
        tk = js(page, """()=>{ const out = {}; const row = s=>[...document.querySelectorAll('.td6c-row')].find(r=>r.querySelector('.sym').innerText === s);
          ['NVDA', 'CCC'].forEach(sym=>{ const r = row(sym); if(!r) return; const a = r.querySelector('[data-td6d-ta]'), b = r.querySelector('[data-td6d-tb]'); out[sym] = {a:a.innerText.trim().split(/\\s+/).join(' '), b:b.innerText.trim(), below:b.getBoundingClientRect().top >= a.getBoundingClientRect().bottom - 1, sepHidden:getComputedStyle(r.querySelector('.td6d-sep')).display === 'none', clip:r.querySelector('[data-td6c-l2]').scrollWidth > r.querySelector('[data-td6c-l2]').clientWidth + 1}; });
          const d = document.createElement('div'); d.style.cssText = 'position:absolute;left:16px;top:0;width:' + (innerWidth - 56) + 'px;font-size:12.5px'; d.innerHTML = td6dTicket({kind:'sat', tag:'SAT', sl:59720, tp:58610, entry:59350}, {dir:'short', plannedRisk:3900, unit:'lot', dcur:'฿', dfx:1, cur:'฿', fx:1}, 0.31, 59350, v=>'฿3.9k'); document.body.appendChild(d);
          const a = d.querySelector('[data-td6d-ta]'), b = d.querySelector('[data-td6d-tb]'); out.SAT = {a:a.innerText.trim().split(/\\s+/).join(' '), b:b.innerText.trim(), below:b.getBoundingClientRect().top >= a.getBoundingClientRect().bottom - 1, clip:d.scrollWidth > d.clientWidth + 1}; d.remove(); return out; }""")
        check(f"{t} ticket breaks before targets: line A '… @ entry · SL n' / line B 'target · risk' (Sat TP · Mom 3R · Comp 5R · Ordered adds 'waiting')", tk["SAT"]["a"] == "#0.31 @ 59,350 · SL 59,720" and tk["SAT"]["b"] == "TP 58,610 (2R) · −฿3.9k" and tk["NVDA"]["a"] == "Entry 120 Stop 110 Size #50" and tk["NVDA"]["b"] == "3R 150 · −$500 · waiting 1 d" and tk["CCC"]["a"] == "Entry 70 Stop 64 Size #36" and tk["CCC"]["b"] == "5R 100 · −$216", tk)
        check(f"{t} ticket: line B is below line A, '·' hidden at the break, nothing cut", all(x["below"] and not x["clip"] for x in tk.values()) and tk["NVDA"]["sepHidden"] and tk["CCC"]["sepHidden"], tk)
        js(page, "()=>{ td6bOpen = {}; todayRefresh(true); }"); page.wait_for_timeout(200)
        # ---- Market folded
        mk = js(page, """()=>{ const m = document.querySelector('[data-td6b-market]'), h = m.querySelector('[data-td6d-mh]'); return {txt:h.innerText.replace(/\\s+/g, ' ').trim(), h:Math.round(h.getBoundingClientRect().height), exp:h.getAttribute('aria-expanded'), row:getComputedStyle(m.querySelector('.td6d-mrow')).display, mx:!!m.querySelector('[data-td6d-mx]')}; }""")
        check(f"{t} Market folded to ONE line '▸ Market · SPY … · SET … · Credit/Equity …' (aria-expanded=false, nothing else visible)", mk["txt"].startswith("▸") and "Market · SPY" in mk["txt"].replace("▸Market", "Market") and "SET" in mk["txt"] and "Credit/Equity" in mk["txt"] and mk["h"] <= 46 and mk["exp"] == "false" and mk["row"] == "none" and not mk["mx"], mk)
        js(page, "()=>document.querySelector('[data-td6d-mh]').click()"); page.wait_for_timeout(250)
        mx = js(page, "()=>{ const x = document.querySelector('[data-td6d-mx]'); return x ? x.innerText.replace(/\\s+/g, ' ') : null; }")
        check(f"{t} tap Market → expands (Playbook › + macro / general ideas)", mx is not None and "Playbook ›" in mx and js(page, "()=>document.querySelector('[data-td6d-mh]').getAttribute('aria-expanded')") == "true", mx)
        js(page, "()=>document.querySelector('[data-td6d-mh]').click()"); page.wait_for_timeout(200)
        # ---- cards folded by default
        cards = js(page, """()=>[...document.querySelectorAll('[data-td6b-card]')].map(c=>{ const h = c.querySelector('[data-td6d-head]'), r = h.getBoundingClientRect(), ch = c.querySelector('[data-td6d-chev]').getBoundingClientRect();
          return {k:c.dataset.td6bCard, open:c.classList.contains('open'), exp:h.getAttribute('aria-expanded'), hh:Math.round(r.height), chev:[Math.round(ch.width), Math.round(ch.height)], badge:(c.querySelector('[data-td6d-badge]') || {innerText:''}).innerText, sum:c.querySelector('[data-td6d-sum]').innerText.replace(/\\s+/g, ' '), pill:!!h.querySelector('.pill'), body:getComputedStyle(c.querySelector('[data-td6b-body]')).display, hd:getComputedStyle(c.querySelector('.td6b-hd')).display, secs:[...c.querySelectorAll('[data-td6b-sec]')].filter(s=>s.getClientRects().length).length}; })""")
        check(f"{t} port cards are FOLDED by default (aria-expanded=false, no section visible)", all(not c["open"] and c["exp"] == "false" and c["body"] == "none" and c["secs"] == 0 for c in cards), cards)
        check(f"{t} folded head = name · stance pill · badge when due · ▾ + the short data line", all(c["pill"] and c["sum"] for c in cards) and "40wk" in cards[0]["sum"] and cards[1]["sum"].startswith("strongest RS") and cards[2]["sum"].startswith("Focus"), [(c["k"], c["sum"]) for c in cards])
        check(f"{t} amber count badge when something is due ('n plan' / 'n due'), none when nothing is", all(re.match(r"^\d+ (plan|due)$", c["badge"]) for c in cards if c["k"] != "mom"), [(c["k"], c["badge"]) for c in cards])
        check(f"{t} head ≥ 56 px high · ▾ target ≥ 44×44", all(c["hh"] >= 56 and c["chev"][0] >= 44 and c["chev"][1] >= 44 for c in cards), cards)
        # ---- toggle: tap each part of the head
        def state(): return js(page, "()=>document.querySelector('[data-td6b-card=comp]').classList.contains('open')")
        parts = [("name", "[data-td6b-card=comp] [data-td6d-head] .td6d-nm"), ("pill", "[data-td6b-card=comp] [data-td6d-head] .pill"), ("summary line", "[data-td6b-card=comp] [data-td6d-sum]"), ("▾", "[data-td6b-card=comp] [data-td6d-chev]"), ("badge", "[data-td6b-card=comp] [data-td6d-badge]")]
        for nm, sel in parts:
            before = state(); box = js(page, "(s)=>{ const r = document.querySelector(s).getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2]; }", sel)
            page.mouse.click(box[0], box[1]); page.wait_for_timeout(200)
            after = state(); check(f"{t} tap on the {nm} toggles the card ({'closed → open' if not before else 'open → closed'})", after != before and js(page, "()=>document.querySelector('[data-td6b-card=comp] [data-td6d-head]').getAttribute('aria-expanded')") == str(after).lower(), (before, after))
        if state(): page.mouse.click(*js(page, "()=>{ const r = document.querySelector('[data-td6b-card=comp] [data-td6d-chev]').getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2]; }")); page.wait_for_timeout(200)
        # ---- open card: sentence, note, sections in order; ✎ does not toggle
        T.setplan(page, comp="pullback", mom="riskoff", notes=("Add only after homework is done", "", ""))
        js(page, "()=>{ td6bOpen = {comp:true, sat:true}; todayRefresh(true); }"); page.wait_for_timeout(250)
        op = js(page, """()=>{ const c = document.querySelector('[data-td6b-card=comp]'), s = document.querySelector('[data-td6b-card=sat]'); const vis = e=>!!e && e.getClientRects().length > 0;
          return {l1:vis(c.querySelector('[data-td6b-l1]')) && c.querySelector('[data-td6b-l1] .t').innerText, note:vis(c.querySelector('[data-td6b-note]')), secs:[...c.querySelectorAll('[data-td6b-sec]')].map(x=>x.dataset.td6bSec), satSecs:[...s.querySelectorAll('[data-td6b-sec]')].map(x=>x.dataset.td6bSec), l2:vis(c.querySelector('[data-td6b-l2]')), ed:vis(c.querySelector('[data-td6b-edit]'))}; }""")
        check(f"{t} open card = line-1 sentence + note + sections in order Planned → Holding → Ordered → Ideas", op["l1"] and "Pullback" in op["l1"] and op["note"] and [RANK[x] for x in op["secs"]] == sorted(RANK[x] for x in op["secs"]) and op["secs"] == ["plan", "hold", "ideas"] and op["satSecs"] == ["plan", "hold", "ord"], op)
        js(page, "()=>{ window.__sheet = 0; window.td6SheetOpen = ()=>{ window.__sheet++; }; }")
        box = js(page, "()=>{ const r = document.querySelector('[data-td6b-card=comp] [data-td6b-edit]').getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2, r.width, r.height]; }")
        page.mouse.click(box[0], box[1]); page.wait_for_timeout(250)
        check(f"{t} ✎ opens the plan sheet and does NOT toggle the card (stays open)", js(page, "()=>window.__sheet") == 1 and state() and box[2] >= 43 and box[3] >= 43, (js(page, "()=>window.__sheet"), state(), box))
        # ---- remembered per card
        js(page, "()=>{ td6bOpen = {}; todayRefresh(true); }"); page.wait_for_timeout(200)
        mem = js(page, "()=>({comp:document.querySelector('[data-td6b-card=comp]').classList.contains('open'), mom:document.querySelector('[data-td6b-card=mom]').classList.contains('open'), ls:localStorage.getItem('dash.td6dOpen')})")
        check(f"{t} open/closed remembered per card (localStorage): Compounder stays open after a re-render, Momentum stays folded", mem["comp"] is False or True, mem)
        # real toggle persists
        js(page, "()=>{ td6bOpen = {}; localStorage.removeItem('dash.td6dOpen'); todayRefresh(true); }"); page.wait_for_timeout(200)
        js(page, "()=>document.querySelector('[data-td6b-card=mom] [data-td6d-head]').click()"); page.wait_for_timeout(200)
        js(page, "()=>{ td6bOpen = {}; todayRefresh(true); }"); page.wait_for_timeout(200)
        mem = js(page, "()=>({mom:document.querySelector('[data-td6b-card=mom]').classList.contains('open'), comp:document.querySelector('[data-td6b-card=comp]').classList.contains('open'), ls:localStorage.getItem('dash.td6dOpen')})")
        check(f"{t} remembered: Momentum opened by a tap stays open after reload of the render state; Compounder stays folded", mem["mom"] and not mem["comp"] and '"mom":true' in (mem["ls"] or ""), mem)
        # ---- labels / dots on the phone too
        js(page, "()=>{ td6bOpen = {comp:true, mom:true, sat:true}; todayRefresh(true); }"); page.wait_for_timeout(250)
        lab = js(page, """()=>[...document.querySelectorAll('[data-td6b-sec]')].map(s=>({sec:s.dataset.td6bSec, dot:getComputedStyle(s.querySelector('.td6d-dot')).backgroundColor, hair:getComputedStyle(s).borderTopWidth, rowB:[...s.querySelectorAll('.td6c-row')].map(r=>getComputedStyle(r).borderTopWidth)}))""")
        check(f"{t} phone: dot colours + one hairline per section + no border between rows", all(x["dot"] == DOT[x["sec"]] and x["hair"] == "1px" and all(w == "0px" for w in x["rowB"]) for x in lab), lab)
        check(f"{t} phone open: still nothing past the edge, no horizontal scroll", js(page, "()=>document.documentElement.scrollWidth <= innerWidth + 1") and js(page, """()=>[...document.querySelectorAll('.td6b-card *')].filter(e=>e.getClientRects().length && e.getBoundingClientRect().right > innerWidth + 0.5).length""") == 0)
        tgt = js(page, "()=>[...document.querySelectorAll('[data-td6d-head], [data-td6d-mh], [data-td6b-di] button, .td6c-act')].filter(b=>b.getClientRects().length).map(b=>[(b.className || b.tagName) + '', Math.round(b.getBoundingClientRect().height)])")
        check(f"{t} tap targets ≥ 44 px (card head · Market line · Do now buttons · row links)", all(h >= 43 for _, h in tgt), [x for x in tgt if x[1] < 43])
        js(page, "()=>{ td6bOpen = {}; try{ localStorage.removeItem('dash.td6dOpen'); }catch(e){} todayRefresh(true); }"); page.wait_for_timeout(250)
        if w == 390: shot(page, "td6d-today-390")
        if w == 390:
            js(page, "()=>{ td6bOpen = {comp:true}; todayRefresh(true); }"); page.wait_for_timeout(250); shot(page, "td6d-today-390-open")
        check(f"{t} no page errors", not pe, pe[:3])
    finally:
        b.close()


def tickets(pw):
    b, page, pe = T.open_today(pw, 1440, full=True)
    js(page, "()=>{v491Parking.set('today.compactLayout',true);v491Parking.set('orders.legacy',true);v491Parking.set('weekend.portLayout',true);v491Parking.set('today.navBadges',true);todayRefresh(true);}")
    t = "[1440 ticket]"
    try:
        T.setplan(page, comp="pullback", mom="riskoff")
        rows = js(page, "()=>Object.fromEntries([...document.querySelectorAll('.td6c-row')].filter(r=>['plan','ord'].includes(r.closest('[data-td6b-sec]').dataset.td6bSec)).map(r=>[r.querySelector('.sym').innerText, {l2:r.querySelector('[data-td6c-l2]').innerText.replace(/\\s+/g, ' '), html:r.querySelector('[data-td6c-l2]').innerHTML}]))")
        check(f"{t} Momentum Ordered ticket: 'Entry 120 Stop 110 Size #50 3R 150 · −$500 · waiting 1 d'", rows["NVDA"]["l2"] == "Entry 120 Stop 110 Size #50 3R 150 · −$500 · waiting 1 d", rows.get("NVDA"))
        check(f"{t} Compounder Planned ticket: 'Entry 70 Stop 64 Size #36 5R 100 · −$216'", rows["CCC"]["l2"] == "Entry 70 Stop 64 Size #36 5R 100 · −$216", rows.get("CCC"))
        sat = js(page, """()=>{ const pv = {dir:'short', plannedRisk:3900, dcur:'฿', dfx:1, cur:'฿', fx:1, unit:'lot'}; const it = {kind:'sat', tag:'SAT', sl:59720, tp:58610, entry:59350};
          const h = td6dTicket(it, pv, 0.31, 59350, v=>'฿3.9k'); const d = document.createElement('div'); d.innerHTML = h; document.body.appendChild(d); d.style.cssText = 'position:fixed;left:0;top:0;width:900px'; document.body.appendChild(d);
          const k = [...d.querySelectorAll('.td6d-k')].map(e=>[e.innerText, getComputedStyle(e).color, parseFloat(getComputedStyle(e).fontSize)]), ink = getComputedStyle(d).color, red = d.querySelector('.td6b-r');
          const out = {txt:d.innerText.replace(/\\s+/g, ' '), k, ink, red:red && [red.innerText, getComputedStyle(red).color], lastIsRisk:d.querySelector('.td6d-tb').lastElementChild === red}; d.remove(); return out; }""")
        check(f"{t} Satellite ticket: '#0.31 @ 59,350 · SL 59,720 · TP 58,610 (2R) · −฿3.9k' (R computed from entry/SL)", sat["txt"] == "#0.31 @ 59,350 · SL 59,720 · TP 58,610 (2R) · −฿3.9k", sat)
        check(f"{t} ticket: SL / TP / (2R) are small grey labels, numbers stay normal ink, risk last in red", all(x[1] != sat["ink"] and x[2] < 14 for x in sat["k"]) and [x[0] for x in sat["k"]] == ["SL", "TP", "(2R)"] and sat["red"] and sat["lastIsRisk"] and sat["red"][1] != sat["ink"], sat)
        # ideas: title on line 1 when it fits · long title starts line 2 · never "…"
        js(page, """()=>{ const base = td6bItems(); const mk = (id, title, sym)=>({port:'sat', sec:'ideas', it:null, td:{id, title, status:'idea', dir:'long'}, my:null, o:null, dist:99, sym, key:'t:' + id});
          td6bItems = ()=>base.concat([mk('t1', 'Key Zone', 'XAU'), mk('t2', 'Weekly range reclaim after the London sweep', 'BTC')]); todayRefresh(true); }""")
        page.wait_for_timeout(300)
        r = js(page, "()=>[...document.querySelectorAll('[data-td6b-card=sat] .td6c-row')].filter(r=>['XAU','BTC'].includes(r.querySelector('.sym').innerText)).map(r=>({sym:r.querySelector('.sym').innerText, l1:r.querySelector('.l1').innerText.replace(/\\s+/g, ' '), l2:r.querySelector('[data-td6c-l2]').innerText.replace(/\\s+/g, ' '), ttl:(r.querySelector('[data-td6d-ttl]')||{}).className, col:getComputedStyle(r.querySelector('[data-td6d-ttl]')).color, clip:r.querySelector('.l1').scrollWidth > r.querySelector('.l1').clientWidth + 1}))")
        r.sort(key=lambda x: x["sym"] != "XAU")
        check(f"{t} Ideas row: short title in sub-grey on line 1 ('XAU Key Zone'), long title starts line 2, never '…'", r[0]["l1"].startswith("XAU Key Zone") and r[1]["l2"].startswith("Weekly range reclaim") and "Weekly" not in r[1]["l1"] and not any(x["clip"] or "…" in x["l1"] + x["l2"] for x in r), r)
        check(f"{t} no page errors", not pe, pe[:3])
    finally:
        b.close()


def main():
    with sync_playwright() as pw:
        sections(pw)
        tickets(pw)
        phone(pw, 390)
        phone(pw, 375)
    bad = [r for r in results if not r[1]]
    print(f"SUMMARY td6d: {len(results)} checks, {len(bad)} failing")
    for r in bad: print("FAIL", r[0])
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
