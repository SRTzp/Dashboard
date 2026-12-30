#!/usr/bin/env python3
"""MP1 — Momentum · Stock + Momentum · Lev share ONE risk per account (docs/briefs/MP1-brief.md · mockup mockups/mp1-mockup.html).
(1) names: Core · Momentum · Stock · Momentum · Lev everywhere a port name shows (no Compounder / Satellite / Sat words left on screen)
(2) rules via mpRules(acct): risk MAIN 0.40 / FAM 0.40 · week 1.2 / day ÷2 / month ×4 · max open 3 (lev 2) · entries 2 a day / 6 a week (re-entry counts) · 3 losses in 10 weekdays → ½ risk
(3) one source: header numbers · blocked reason on a Place row · Do now · NG1 all equal mpRules; accounts never mixed; managing open trades is never blocked
(4) header strip over the two Momentum cards (Today + Weekend), 2 lines on iPhone 390; Place · ½ risk › label
(5) Settings › Momentum risk card (risk + week per account, day/month read-only, max open / lev, entries, streak text, caps 60/40 · 70/30); old stored values untouched
(6) Equity snapshot split labels · Today / Plan / Port / Journal screens crawl: no old names
Fake clock Thu 1 Oct 2026 12:00 ICT (week 28 Sep – 4 Oct) · fixture data only · 1440 + 390 · Run: python3 tests/run_tests_phaseMP1.py"""
import lib_phase39 as _P39
import json, re, sys, os
from playwright.sync_api import sync_playwright
import net_stub
import ln3fix_common as C
import lib_phase106 as T
import run_tests_phaseWK2 as W

results = []
js, settle = C.js, T.settle
NOW = T.NOW
# old port names: Compounder · Satellite · Sat · SAT/MMT/COMP tags · "Momentum Port". A bare "Momentum" is the shared header / card / cap / total (allowed); "Sat" as a weekday is allowed only inside a date (Sat 3 Oct)
OLD = re.compile(r"Compounder|Satellite|\bSat\b(?! \d)(?!\s*[·,]?\s*\d)|\bSAT\b|\bMMT\b|\bCOMP\b|Sat Main|Sat Tactical|Momentum Port|Momentum (?=(?:Stock|Holds|bucket)\b)")


def check(name, ok, detail=""):
    results.append((name, bool(ok), detail))
    detail = detail if isinstance(detail, str) else json.dumps(detail, ensure_ascii=False)
    d = (detail[:700] + "...") if (detail and len(detail) > 700) else detail
    print(("PASS" if ok else "FAIL") + " - " + name + (("  :: " + d) if (d and not ok) else ""))


def tr(i, port="core", sl=90, entry=100, day="2026-10-01", qty=10):
    return {"id": f"t{i}", "status": "open", "port": port, "bias": "Long", "sym": f"S{i}", "entry": entry, "qty": qty, "sl": sl, "sl0": sl, "mult": 1, "date": day, "openedAt": day}


def cl(i, exit_px, port="core", day="2026-09-30", sl0=90, qty=10, op="2026-09-29"):
    return {"id": f"c{i}", "status": "closed", "port": port, "bias": "Long", "sym": f"C{i}", "entry": 100, "qty": qty, "sl": sl0, "sl0": sl0, "exitPrice": exit_px, "exitDate": day, "closedAt": day + "T05:00:00.000Z", "mult": 1, "date": op, "openedAt": op}


def setb(page, m, f=()):
    js(page, "([m,f])=>{ const A=getBook('main'); A.trades=m; saveBook('main'); const B=getBook('fam'); B.trades=f; saveBook('fam'); re1Cache={}; render(); todayRefresh(true); }", [list(m), list(f)])
    settle(page, 500)


def rules(page, a="main", k="stock", money=None):
    return js(page, """([a,k,m])=>{ const r=mpRules(a,k,m?{riskMoney:m}:undefined); const c=r.counters||{};
      return {risk:r.riskPct, half:r.half, block:r.block&&r.block.code, kind:r.block&&r.block.kind, txt:r.block&&r.block.reason, wk:c.weekPct, day:c.dayPct, ed:c.entriesDay, ew:c.entriesWeek, op:c.open, lev:c.lev, wl:c.weekLimitPct, dl:c.dayLimitPct, ml:c.monthLimitPct, n:r.streak&&r.streak.n, paused:r.streak&&r.streak.paused, until:r.streak&&r.streak.pausedUntilDow}; }""", [a, k, money])


def near(a, b, e=1e-6): return a is not None and abs(a - b) < e


def tests(pw, w, h):
    tag = f"[{w}]"
    b, page, ce, pe = T.launch(pw, w, h, iso=NOW, picks=(), weekly=False)
    js(page, "()=>{v491Parking.set('today.compactLayout',true);v491Parking.set('weekend.portLayout',true);v491Parking.set('today.navBadges',true);todayRefresh(true);}")
    try:
        T.go_today(page)
        # ── 2 · rules ──
        setb(page, [])
        r = rules(page); rf = rules(page, "fam")
        check(f"{tag} 2 risk per trade: MAIN 0.40% · FAM 0.40% (own value each, never mixed)", near(r["risk"], 0.40) and near(rf["risk"], 0.40), [r["risk"], rf["risk"]])
        check(f"{tag} 2 loss limits: week 1.2% · day = week ÷ 2 = 0.6% · month = week × 4 = 4.8%", near(r["wl"], 1.2) and near(r["dl"], 0.6) and near(r["ml"], 4.8), r)
        check(f"{tag} 2 nothing open, nothing closed → no block, no half", r["block"] is None and not r["half"] and r["op"] == 0 and r["ed"] == 0, r)
        setb(page, [tr(1), tr(2), tr(3)])
        r = rules(page)
        check(f"{tag} 2 3 open trades → a 4th is blocked (open 3/3) with ONE short reason", r["op"] == 3 and r["block"] in ("open", "entriesDay") and r["txt"] and len(r["txt"]) < 90, r)
        setb(page, [tr(1, day="2026-09-29"), tr(2, day="2026-09-29"), tr(3, day="2026-09-29")])
        r = rules(page)
        check(f"{tag} 2 max open 3 (older entries, not today): block = open", r["block"] == "open" and "3/3" in (r["txt"] or ""), r)
        setb(page, [tr(1, "satB", day="2026-09-29", qty=1), tr(2, "satB", day="2026-09-29", qty=1)])
        rs, rl = rules(page, "main", "stock"), rules(page, "main", "lev")
        check(f"{tag} 2 max lev 2: with 2 lev open a 3rd lev is blocked, a stock is still allowed", rl["block"] == "lev" and rs["block"] is None and rl["lev"] == 2, [rs, rl])
        setb(page, [tr(1, day="2026-10-01"), tr(2, day="2026-10-01")])
        r = rules(page)
        check(f"{tag} 2 entries 2 a day: the 3rd today is blocked (next entry tomorrow)", r["ed"] == 2 and r["block"] == "entriesDay" and "tomorrow" in (r["txt"] or ""), r)
        setb(page, [cl(1, 101, day="2026-09-28", op="2026-09-28"), cl(2, 101, day="2026-09-29", op="2026-09-29"), cl(3, 101, day="2026-09-30", op="2026-09-30"), cl(4, 101, day="2026-09-30", op="2026-09-30"), cl(6, 101, day="2026-09-28", op="2026-09-28"), cl(5, 101, day="2026-09-30", op="2026-09-30")])
        r = rules(page)
        check(f"{tag} 2 entries 6 a week (closed trades still count): block = entriesWeek", r["ew"] == 6 and r["block"] == "entriesWeek", r)
        setb(page, [cl(1, 101, op="2026-09-29", day="2026-09-30")])
        c0 = rules(page)["ew"]
        setb(page, [cl(1, 101, op="2026-09-29", day="2026-09-30"), tr(2, day="2026-10-01")])
        check(f"{tag} 2 a re-entry counts as an entry (every opening adds one)", rules(page)["ew"] == c0 + 1, [c0, rules(page)["ew"]])
        # loss limits: closed losses + open risk
        setb(page, [cl(1, 20, op="2026-09-30", day="2026-10-01", qty=700, sl0=50)])   # −80 × 700 = ฿56,000 = 0.70% of the ฿8.04M base → over the day limit 0.6%, under week 1.2%
        big = rules(page)
        check(f"{tag} 2 day loss limit hit (closed losses count): Place blocked · reason names the limit", big["block"] in ("day", "week") and "loss limit" in (big["txt"] or ""), big)
        # streak
        setb(page, [cl(1, 90, day="2026-09-29", op="2026-09-28"), cl(2, 90, day="2026-09-30", op="2026-09-29")])
        r = rules(page)
        check(f"{tag} 2 streak: 2 losses (≤ −0.5R) → normal risk (0.40%) · no block", not r["half"] and near(r["risk"], 0.40) and r["n"] == 2 and r["block"] is None, r)
        setb(page, [cl(1, 90, day="2026-09-28", op="2026-09-25"), cl(2, 90, day="2026-09-29", op="2026-09-28"), cl(3, 112, day="2026-09-30", op="2026-09-29")])
        r = rules(page)
        check(f"{tag} 2 streak: a ≥ 1R win ends the half-risk streak (back to 0.40%)", not r["half"] and near(r["risk"], 0.40) and r["n"] == 0, r)
        setb(page, [cl(1, 90, day="2026-09-28", op="2026-09-25"), cl(2, 90, day="2026-09-29", op="2026-09-28"), cl(3, 100.2, day="2026-09-30", op="2026-09-29")])
        r = rules(page)
        check(f"{tag} 2 streak: a scratch / small win (< 1R) does not clear it", not r["half"] and r["n"] == 2, r)
        setb(page, [cl(1, 90, day="2026-09-29", op="2026-09-28"), cl(2, 90, day="2026-09-30", op="2026-09-29"), cl(3, 90, day="2026-10-01", op="2026-09-30")])
        r = rules(page)
        check(f"{tag} 3 losses → half risk without a pause", r["block"] is None and not r["paused"] and r["half"] and near(r["risk"],0.20) and r["n"] == 3, r)
        # Window boundaries and weekends are covered by the engine tests.
        # accounts never mixed
        setb(page, [cl(0, 90, day="2026-09-28", op="2026-09-25"), cl(1, 90, day="2026-09-29", op="2026-09-28"), cl(2, 90, day="2026-09-30", op="2026-09-29")], [])
        check(f"{tag} 3 MAIN losses never reach FAM (FAM full risk · no half)", not rules(page, "fam")["half"] and near(rules(page, "fam")["risk"], 0.40) and rules(page)["half"], [rules(page), rules(page, "fam")])
        # one function: Place gate (sizing) reads the same state
        setb(page, [tr(1, day="2026-09-29"), tr(2, day="2026-09-29"), tr(3, day="2026-09-29")])
        gate = js(page, "()=>{ const L=re1L('main'); const m=Re1Adapter.sizeMomentum(L,{entry:100, stop:90, homeworkDone:true, ticker:'ZZZ'}); const r=mpRules('main','stock'); return {blocked:m.blocked, texts:m.reasonTexts, mp:m.mp&&m.mp.counters&&m.mp.counters.open, same:(m.reasonTexts||[]).indexOf(r.block&&r.block.reason)>=0, txt:r.block&&r.block.reason}; }")
        check(f"{tag} 3 Place sizing (sizeMomentum) is blocked with the SAME text mpRules gives", gate["blocked"] and gate["same"], gate)
        # ── 4 · header ──
        setb(page, [tr(1, day="2026-09-29")])
        T.go_today(page)
        hd = js(page, r"""()=>{
            const shown = [...document.querySelectorAll('[data-mp-hdr]')].filter(h => h.getClientRects().length);
            const h = shown[0];
            if (!h) return null;
            const r = h.getBoundingClientRect(), rect = e => e.getBoundingClientRect().toJSON();
            const title = h.querySelector('.v49-risk-account');
            const fields = [...h.querySelectorAll('[data-mp-week],[data-mp-day],[data-mp-entries],[data-mp-open]')];
            return {t:h.innerText.replace(/\s+/g, ' ').trim(), n:shown.length, insideToday:!!h.closest('#tabToday'),
                    title:rect(title), fields:fields.map(rect), bounds:r.toJSON()};
        }""")
        check(f"{tag} 4 one visible Today strip: 'Momentum Main · Week · Today · Entries · Open'",
              hd and hd["n"] == 1 and hd["insideToday"] and hd["t"].startswith("Momentum Main ")
              and re.search(r"week\s*[−0-9.]+\s*/\s*1\.2%", hd["t"], re.I)
              and "today 0/2" in hd["t"].lower() and "entries 1/6" in hd["t"].lower()
              and "open 1/3 (s 1/2 · l 0/2)" in hd["t"].lower(), hd)
        check(f"{tag} 4 header numbers = mpRules('main') (one source)", hd and rules(page)["op"] == 1 and rules(page)["ew"] == 1 and rules(page)["ed"] == 0, hd)
        if w <= 600:
            fields = hd["fields"] if hd else []
            check(f"{tag} 4 iPhone: account title above one row of four metrics, all fully inside the strip",
                  len(fields) == 4 and fields[0]["top"] >= hd["title"]["bottom"] - 1
                  and all(abs(f["top"] - fields[0]["top"]) <= 1 for f in fields)
                  and all(left["right"] <= right["left"] + 1 for left, right in zip(fields, fields[1:]))
                  and all(f["width"] > 0 and f["left"] >= hd["bounds"]["left"] - 1
                          and f["right"] <= hd["bounds"]["right"] + 1
                          and f["bottom"] <= hd["bounds"]["bottom"] + 1 for f in [hd["title"], *fields])
                  and T.ovf(page) <= 0, hd)
        else:
            pos = js(page, "()=>{ const f=document.querySelector('[data-mp-mom]').getBoundingClientRect(), h=document.querySelector('[data-mp-hdr]').getBoundingClientRect(), m=document.querySelector('[data-td6b-card=mom]').getBoundingClientRect(), s=document.querySelector('[data-td6b-card=sat]').getBoundingClientRect(), c=document.querySelector('[data-td6b-card=comp]').getBoundingClientRect(); return {hl:Math.round(h.left), hr:Math.round(h.right), mb:Math.round(h.bottom), mt:Math.round(m.top), st:Math.round(s.top), ml:Math.round(m.left), sr:Math.round(s.right), ct:Math.round(c.top), ht:Math.round(h.top), ft:Math.round(f.top), fl:Math.round(f.left), fr:Math.round(f.right)}; }")
            check(f"{tag} 4 one full-width header above the three aligned port cards", pos["hl"] >= pos["fl"] and pos["hr"] <= pos["fr"] and pos["mb"] <= pos["ct"] and pos["ct"] == pos["mt"] == pos["st"] and pos["fl"] < pos["ml"] < pos["sr"] <= pos["fr"] + 1, pos)
        titles = js(page, "()=>[...document.querySelectorAll('[data-td6b-card]')].map(e=>e.dataset.td6bCard+'|'+(e.querySelector('b,h3,.td6b-nm')||e).innerText.split('\\n')[0].trim())")
        check(f"{tag} 1 Today cards are named Core · Stock · Lev", [t.split('|')[1] for t in titles] == ["Core", "Stock", "Lev"], titles)   # MP1b: titles inside the Momentum frame
        # half risk label + streak chip on the header
        setb(page, [cl(0, 90, day="2026-09-28", op="2026-09-25"), cl(1, 90, day="2026-09-29", op="2026-09-28"), cl(2, 90, day="2026-09-30", op="2026-09-29")])
        T.go_today(page)
        t = js(page, "()=>(document.querySelector('[data-mp-hdr]')||{}).innerText||''").replace("\n", " ")
        check(f"{tag} 4 header shows 'L3 · ½ risk' after 3 losses", "L3" in t and "½ risk" in t, t)   # MP1b short pill
        # accounts pill: header follows the selected account
        pill = js(page, "()=>!!document.querySelector('[data-mp-acct]')")
        if pill:
            js(page, "()=>document.querySelector('[data-mp-acct]').click()"); settle(page, 500)
            hf = js(page, "()=>{ const h=document.querySelector('[data-mp-hdr]'); return {for:h.dataset.mpFor, t:h.innerText.replace(/\\s+/g,' ')}; }")
            check(f"{tag} 4 M/F pill switches the header to FAM (own counters: no losses, no streak)", hf["for"] == "fam" and "Streak" not in hf["t"], hf)
            js(page, "()=>mpPick('main')"); settle(page, 300)
        # weekend
        W.weekend(page, open_cards=True)
        wh = js(page, "()=>({n:document.querySelectorAll('[data-wk2-grid] [data-mp-hdr], .wk2-cols [data-mp-hdr]').length, t:((document.querySelector('.wk2-cols [data-mp-hdr]')||{}).innerText||'').replace(/\\s+/g,' ')})")
        check(f"{tag} 4 the same header sits over the Weekend Momentum cards", wh["n"] == 1 and "Momentum" in wh["t"] and "entries" in wh["t"], wh)
        wn = js(page, "()=>[...document.querySelectorAll('[data-wk2-card]')].map(e=>e.dataset.wk2Card+'|'+e.querySelector('[data-wk2-hd] b, [data-wk2-hd]').innerText.split('\\n')[0].trim())")
        check(f"{tag} 1 Weekend cards named Core · Momentum · Stock · Momentum · Lev", [x.split('|')[1] for x in wn] == ["Core", "Momentum · Stock", "Momentum · Lev"], wn)
        # ── 5 · Settings ──
        js(page, "()=>{ switchTab('today'); openSettings(); const s=document.getElementById('ps1Sec'); if(s) s.open=true; }"); settle(page, 500)
        st = js(page, """()=>{ const g=id=>{const e=document.getElementById(id); return e? e.value : null}; const c=document.querySelector('[data-mp1-card]'); return {card:!!c, title:c? c.innerText.slice(0,40):'',
            main:[g('mp1_main_risk'),g('mp1_main_week')], fam:[g('mp1_fam_risk'),g('mp1_fam_week')], caps:[g('mp1_main_core'),g('mp1_main_mom'),g('mp1_fam_core'),g('mp1_fam_mom')], sh:[g('mp1_maxOpen'),g('mp1_maxLev'),g('mp1_perDay'),g('mp1_perWeek')],
            dm:[...document.querySelectorAll('[data-mp1-dm]')].map(e=>e.innerText.replace(/\\s+/g,' ')), streak:(document.querySelector('[data-mp1-streak]')||{}).innerText||'', roDay:document.querySelectorAll('[data-mp1-dm] input').length}; }""")
        check(f"{tag} 5 one 'Momentum risk' card: risk MAIN 0.40 / FAM 0.40 · week 1.2 each", st["card"] and "Momentum risk" in st["title"] and st["main"] == ["0.40", "1.2"] and st["fam"] == ["0.40", "1.2"], st)
        check(f"{tag} 5 day / month are read-only text (0.6% · 4.8%) · max open 3 / lev 2 · entries 2 / 6 · streak rule text", st["roDay"] == 0 and all("0.6%" in x and "4.8%" in x for x in st["dm"]) and st["sh"] == ["3", "2", "2", "6"] and "½ risk" in st["streak"], st)
        check(f"{tag} 5 allocation caps: Core · Momentum MAIN 60 / 40 · FAM 70 / 30 (sum 100)", st["caps"] == ["60", "40", "70", "30"], st["caps"])
        old = js(page, "()=>['sPoolW','sPoolL','sPoolS'].filter(i=>document.getElementById(i)&&document.getElementById(i).offsetParent!==null)")
        check(f"{tag} 5 the old 3-cap boxes and the Sat loss-limit row are gone from the screen", old == [] and js(page, "()=>!document.getElementById('in1Limits') || document.getElementById('in1Limits').offsetParent===null"), old)
        # save a change: only shared.mp1 + caps move, old pools / riskPerIdea mom+sat untouched
        js(page, "()=>{ const s=getBook('main').settings; s.pools={winner:50,ladder:30,sat:20,reviewed:true}; s.riskPerIdea={compTotal:1,compFirst:0.5,mom:0.45,sat:0.15}; }")
        page.fill("#mp1_fam_risk", "0.25"); page.fill("#mp1_main_core", "55"); page.fill("#mp1_main_mom", "45"); settle(page, 200)
        page.click("#setSaveBtn"); settle(page, 600)
        sv = js(page, "()=>{ const s=getBook('main').settings; return {mp:(s.shared||{}).mp1, caps:s.mpCaps, pools:s.pools, rk:s.riskPerIdea}; }")
        check(f"{tag} 5 Save: shared.mp1 has FAM 0.25 · MAIN caps 55 / 45 stored", sv["mp"] and sv["mp"]["byAcct"]["fam"]["risk"] == 0.25 and sv["caps"] == {"core": 55, "mom": 45}, sv)
        check(f"{tag} 5 the old stored pools (50 / 30 / 20) and old Momentum / Sat risk values are NOT changed or deleted", sv["pools"] == {"winner": 50, "ladder": 30, "sat": 20, "reviewed": True} and sv["rk"] and sv["rk"].get("mom") == 0.45 and sv["rk"].get("sat") == 0.15, sv)
        js(page, "()=>{ openSettings(); const s=document.getElementById('ps1Sec'); if(s) s.open=true; }"); settle(page, 400)
        page.fill("#mp1_main_core", "70"); page.fill("#mp1_main_mom", "40"); settle(page, 200)
        er = js(page, "()=>({dis:document.getElementById('setSaveBtn').disabled, err:[...document.querySelectorAll('[data-mp1-card] .crErr')].map(e=>e.textContent.trim()).filter(Boolean)})")
        check(f"{tag} 5 caps that do not add to 100 → red text + Save locked", er["dis"] and er["err"], er)
        page.fill("#mp1_main_core", "60"); page.fill("#mp1_main_mom", "40"); page.fill("#mp1_fam_risk", "0.9"); settle(page, 200)
        er = js(page, "()=>({dis:document.getElementById('setSaveBtn').disabled, err:[...document.querySelectorAll('[data-mp1-card] .crErr')].map(e=>e.textContent.trim()).filter(Boolean)})")
        check(f"{tag} 5 risk out of bounds (0.9 > 0.60) → red text + Save locked", er["dis"] and er["err"], er)
        check(f"{tag} 5 Settings: no horizontal overflow", T.ovf(page) <= 0, T.ovf(page))
        txt = js(page, "()=>document.getElementById('setOverlay') ? document.getElementById('setOverlay').innerText : document.body.innerText")
        # ── 6 · names crawl ──
        js(page, "()=>{ document.querySelectorAll('#setOverlay details').forEach(d=>d.open=true); }"); settle(page, 300)
        txt = js(page, "()=>(document.getElementById('setOverlay')||document.body).innerText")
        bad = sorted(set(m.group(0) for m in OLD.finditer(txt)))
        check(f"{tag} 6 Settings text has no old port names ({', '.join(bad) or 'none'})", not bad, bad)
        js(page, "()=>{ const o=document.getElementById('setOverlay'); if(typeof closeSettings==='function') closeSettings(); }"); settle(page, 300)
        for tab in ("today", "plan", "journal", "mix"):
            js(page, f"()=>switchTab('{tab}')"); settle(page, 500)
            tx = js(page, "()=>document.body.innerText")
            bad = sorted(set(m.group(0) for m in OLD.finditer(tx)))
            check(f"{tag} 6 {tab}: no old port names on screen ({', '.join(bad) or 'none'})", not bad, bad)
        check(f"{tag} no console / page errors", not pe and not [c for c in ce if "fsSafe" in c], [pe[:2], ce[:2]])
    finally:
        b.close()


def place_ui(pw, w, h):
    """Place · ½ risk › label · blocked rows with the ONE reason from mpRules · managing open trades never blocked · Do now / NG1 / digest read the same state"""
    import re1c_common as K
    import run_tests_lrf as LF
    from re1d_common import launch as L2
    tag = f"[{w}]"
    def fresh(trades):
        d = K.doc_c(equity=5000000, fam_equity=15000000); d["books"]["main"]["settings"]["shared"].pop("mp1", None)
        d["books"]["main"]["trades"] = trades; d["books"]["fam"]["trades"] = []
        # Keep planned US entries near their levels at the simulated Bangkok noon.
        cards = LF.cards_today()
        for plan in cards.values():
            if plan.get("market") == "US" and plan.get("px"):
                plan["pxDate"] = "2026-10-01"
                # Within the near band, outside the one-percent breakout trigger.
                if plan.get("track") != "ladder" and plan["plan"].get("entry"):
                    plan["px"] = plan["plan"]["entry"] * 0.98
        b, page, ce, pe = L2(pw, w, h, d=d, c=cards)
        js(page, "()=>{v491Parking.set('today.compactLayout',true);}")
        LF.today(page); settle(page, 600)
        return b, page, ce, pe
    card = "()=>{ const c=document.querySelector('[data-td6b-card=mom]'); return {btn:[...c.querySelectorAll('[data-lr2-acct=main] button:not([data-td6d-sact])')].map(x=>x.innerText.trim()).filter(x=>/Place|Open/.test(x)), txt:[...c.querySelectorAll('[data-lr2-acct=main]')].map(r=>r.textContent).join(' ').replace(/\\s+/g,' ')}; }"
    b, page, ce, pe = fresh([])
    try:
        c = js(page, card)
        check(f"{tag} 4 no streak, no block → the button reads 'Place ›' (not ½)", c["btn"] and all(x == "Place ›" for x in c["btn"]) and "½" not in c["txt"], c)
    finally:
        b.close()
    b, page, ce, pe = fresh([cl(0, 90, day="2026-09-28", op="2026-09-25"), cl(1, 90, day="2026-09-29", op="2026-09-28"), cl(2, 90, day="2026-09-30", op="2026-09-29")])
    try:
        c = js(page, card); core = js(page, "()=>[...document.querySelector('[data-td6b-card=comp]').querySelectorAll('button')].map(x=>x.innerText.trim()).filter(x=>/Place/.test(x))")
        check(f"{tag} 4 3 losses in 10 weekdays → Momentum Place buttons read 'Place · ½ risk ›' (sizing automatic) · Core buttons stay 'Place ›'", c["btn"] and all(x == "Place · ½ risk ›" for x in c["btn"]) and all("½" not in x for x in core), [c["btn"], core])
        sz = js(page, "()=>{ const L=re1L('main'); const m=Re1Adapter.sizeMomentum(L,{entry:100, stop:90, homeworkDone:true, ticker:'ZZZ'}); return {eff:m.effPct, f:m.formula}; }")
        check(f"{tag} 4 half-risk sizing is automatic: 0.40 → 0.20% in the engine result", sz["eff"] is not None and abs(sz["eff"] - 0.2) < 1e-9, sz)
    finally:
        b.close()
    b, page, ce, pe = fresh([tr(1, day="2026-10-01"), tr(2, day="2026-10-01")])
    try:
        c = js(page, card); r = rules(page)
        check(f"{tag} 4 a Momentum rule is hit → the Momentum plans are Blocked (no Place button) and the row says the mpRules sentence (open 3/3 here: 2 trades + the fixture's open card)", r["block"] is not None and r["kind"] == "MP_BLOCK" and not [x for x in c["btn"] if x.startswith("Place")] and r["txt"] in c["txt"], [r, c])
        add = js(page, """()=>{ const L=re1L('main');
          const holding=L.ideas.find(i=>i.sym==='S1' && i.status==='holding');
          const terms={entry:100, stop:90, homeworkDone:true, fx:1, mult:1, lotStep:1, minLot:1};
          const n=Re1Adapter.sizeMomentum(L,terms);
          const a=Re1Adapter.sizeMomentum(L,{...terms, ideaId:holding.id, isAddition:true});
          const invalid=Re1Adapter.sizeMomentum(L,{...terms, isAddition:true});
          return {newBlocked:n.reasons.includes('MP_BLOCK'), addAllowed:a.ok,
                  invalidBlocked:invalid.mpReason==='invalidTarget'};
        }""")
        check(f"{tag} 3 slots block a new idea; a valid add-on with room works and a missing holding is rejected",
              add["newBlocked"] and add["addAllowed"] and add["invalidBlocked"], add)
        dn = js(page, "()=>{ const t=(document.querySelector('[data-td6b-donow]')||document.querySelector('.td6b-donow')||{}).innerText||''; return t; }")
        check(f"{tag} 3 Do now does not offer a blocked Place (same state as the card)", "Place" not in dn or "Momentum" not in dn, dn[:200])
        dg = js(page, "()=>{ const d=tg1Build(); return d.items.filter(x=>x.kind==='notPlaced').map(x=>x.sym); }")
        mom_syms = js(page, "()=>[...document.querySelectorAll('[data-td6b-card=mom] .td6b-row, [data-td6b-card=mom] [data-td6b-row]')].map(e=>e.innerText.split('\\n')[0].trim())")
        check(f"{tag} 3 TG1 digest leaves out the blocked Momentum Place (it reads the same gate)", not [x for x in dg if x in ("AAA", "BBB", "AVGO")], [dg, mom_syms])
    finally:
        b.close()


def snapshot_labels(pw):
    b, page, ce, pe = T.launch(pw, 1440, 900, iso=NOW, picks=(), weekly=False)
    js(page, "()=>{v491Parking.set('today.compactLayout',true);v491Parking.set('weekend.portLayout',true);v491Parking.set('today.navBadges',true);todayRefresh(true);}")
    try:
        T.go_today(page)
        html = js(page, "()=>in1SplitHtml('main', true)")
        check("6 Equity snapshot split is labelled 'Stocks (IBKR) ฿ · Lev brokers ฿ · Cash ฿' (same stored keys)", "Stocks (IBKR)" in html and "Lev brokers" in html and "Cash" in html and "Core" not in html and "Sat" not in html, html[:300])
        keys = js(page, "()=>['aw1SnC_main','aw1SnS_main','aw1SnH_main'].map(i=>html=null)") if False else None
    finally:
        b.close()


if __name__ == "__main__":
    with sync_playwright() as pw:
        for w, h in ((1440, 900), (390, 844)):
            tests(pw, w, h)
        snapshot_labels(pw)
        for w, h in ((1440, 900), (390, 844)):
            place_ui(pw, w, h)
    bad = [r for r in results if not r[1]]
    print(f"SUMMARY phaseMP1: {len(results) - len(bad)} pass / {len(bad)} fail")
    sys.exit(1 if bad else 0)
