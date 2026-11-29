#!/usr/bin/env python3
"""FS3 — Fact Sheet reads like the 6-section Thai thesis prompt · My thesis uses it · AI thesis tab.
Business (fs) · Results (price · tiles · catalysts · tracking · next) · AI thesis (ai) · import validation · My thesis chips + 'Where I disagree' · layout.
Run: python3 tests/run_tests_fs3.py   (FS3_SHOTS=1 → docs/screenshots/fs3-*.png)"""
import sys, os, re, json, copy
from playwright.sync_api import sync_playwright
import fs2_common as F
import cp1_common as C
from re1d_common import js, check, results

HERE = os.path.dirname(os.path.abspath(__file__))
SH = bool(os.environ.get("FS3_SHOTS"))
SHD = os.path.join(HERE, "..", "docs", "screenshots")
G = json.load(open(os.path.join(HERE, "fixtures", "fs3", "googl.json")))
TX = "(q)=>{ const e=document.querySelector(q); return e ? e.innerText.replace(/\\s+/g,' ').trim() : null; }"
DOC = "()=>{ const d=document.scrollingElement; return [d.scrollHeight, innerHeight]; }"


def shot(page, name):
    if not SH: return
    os.makedirs(SHD, exist_ok=True)
    js(page, "()=>{ if(!document.getElementById('fsshot')){ const s=document.createElement('style'); s.id='fsshot'; s.textContent='@media (max-width:600px){#tabsMain{display:none!important}}'; document.head.appendChild(s); } }")
    page.wait_for_timeout(250); page.screenshot(path=os.path.join(SHD, "fs3-" + name + ".png"))


def put(page, sym, fs=None, ai=None, clear=False):
    js(page, "([s,fs,ai,c])=>{ const it=wlItemOf(s); if(c){ delete it.thesis.fs; delete it.thesis.ai; } if(fs) it.thesis.fs=fs; if(ai) it.thesis.ai=ai; }", [sym, fs, ai, clear])


def px(page, rs, fs=None, ai=None):
    """write the COST price doc, then re-apply the in-memory Fact Sheets (a snapshot re-delivers the stored items)"""
    js(page, "(rs)=>db.collection('users').doc(uid).collection('prices').doc('COST').set({sym:'COST', ySym:'COST', rs})", rs); page.wait_for_timeout(600)
    F.setf(page, "COST", F.COMP); F.setf(page, "AAPL", F.MOM)
    put(page, "COST", fs, ai)


def go(page, sym, tab):
    F.go(page, sym, "ladder" if sym == "COST" else "winner", tab); page.wait_for_timeout(300)


def txt(page, q): return js(page, TX, q)


def run(pw, w, h):
    tag = "[%d]" % w
    ph = w < 600
    b, page, pe = F.open_fs2(pw, w, h)
    try:
        # prices (hi52 / offHi) for COST
        px(page, {"last": 274.96, "ma200": 290, "vsMa": -0.05, "hi52": 402.12, "offHi": -0.3162, "rating": 70})
        # ───────── without fs / ai: unchanged FS2
        put(page, "COST", clear=True)
        go(page, "COST", "business")
        d0 = js(page, "()=>({boxes:document.querySelectorAll('[data-hw2-box]').length, fs3:!!document.querySelector('[data-fs3-on]'), sym:hwSym})")
        check(f"{tag} no fs: Business tab = FS2 boxes (6 boxes, no FS3 block)", d0["boxes"] >= 6 and not d0["fs3"], d0)
        js(page, "()=>hw1SegSet(hwSym,'ai')"); page.wait_for_timeout(150)
        check(f"{tag} no ai: AI thesis tab as today (no FS3 AI block)", js(page, "()=>!document.querySelector('[data-fs3-ai-h]')"))
        # ───────── Business with fs (Compounder)
        put(page, "COST", G["fs"], G["ai"]); go(page, "COST", "business")
        heads = js(page, "()=>[...document.querySelectorAll('[data-hw2-pane=business] .fs3-k')].map(e=>e.innerText.trim())")
        check(f"{tag} Business (Compounder): 5 parts in order", heads == ["ใครจ่ายเงิน · ธุรกรรมจริง", "รายได้ Q3 2026 · แยกตาม segment", "Unit economics & margin engine", "ความได้เปรียบ · พิสูจน์ได้แค่ไหน", "Quick checks"], heads)
        check(f"{tag} Business: the FS2 boxes are no longer drawn when fs exists", js(page, "()=>!document.querySelector('[data-hw2-grid]')"))
        bar = js(page, "()=>[...document.querySelectorAll('[data-fs3-bar] i')].map(i=>Math.round(parseFloat(i.style.width)))")
        check(f"{tag} Business: stacked bar from streams[].pct (64 · 24 · 11 + 1 remainder)", bar[:3] == [64, 24, 11], bar)
        rows = js(page, "()=>document.querySelectorAll('[data-fs3-streams] [data-fs3-row=stream]').length")
        hdr = js(page, "()=>[...document.querySelectorAll('[data-fs3-streams] .fs3-th span')].map(e=>e.innerText.trim())")
        check(f"{tag} Business: revenue table columns exact + 3 rows", rows == 3 and (ph or hdr == ["ส่วนธุรกิจ", "สัดส่วน", "ได้เงินจาก", "สำคัญกับ thesis เพราะ"]), [rows, hdr])
        check(f"{tag} Business: engine — ตัวสร้างกำไร + ตัวหักล้าง (offset amber)", "ตัวสร้างกำไร" in (txt(page, "[data-fs3-engine]") or "") and js(page, "()=>getComputedStyle(document.querySelector('[data-fs3-offset]')).color") == "rgb(154, 91, 0)")
        mo = js(page, "()=>({n:document.querySelectorAll('[data-fs3-moat] [data-fs3-row=moat]').length, early:document.querySelectorAll('[data-fs3-early]').length, t:(document.querySelector('[data-fs3-early]')||{}).innerText})")
        check(f"{tag} Business: moat table (2 rows) + amber pill 'หลักฐานระยะแรก' only on the early one", mo["n"] == 2 and mo["early"] == 1 and mo["t"] == "หลักฐานระยะแรก", mo)
        qc = js(page, "()=>[...document.querySelectorAll('[data-fs3-quick] .fs3-pill')].map(p=>[p.innerText.trim(), p.dataset.fs3Qc])")
        check(f"{tag} Business: Quick checks = pills from facts.business[] (green / amber / grey by flag)", len(qc) >= 4 and {x[1] for x in qc} <= {"ok", "watch", "info"}, qc)
        src = js(page, "()=>({link:document.querySelectorAll('a[data-fs3-src]').length, plain:document.querySelectorAll('span[data-fs3-src]').length, arrows:[...document.querySelectorAll('[data-hw2-pane=business] a[data-fs3-src]')].every(a=>/↗/.test(a.innerText)), plainArrow:[...document.querySelectorAll('[data-hw2-pane=business] span[data-fs3-src]')].some(a=>/↗/.test(a.innerText))})")
        check(f"{tag} sources: ↗ link only when `u` is given, plain text otherwise", src["link"] >= 4 and src["plain"] >= 2 and src["arrows"] and not src["plainArrow"], src)
        check(f"{tag} no '…' in the Fact Sheet text", not re.search(r"…|\.\.\.", js(page, "()=>document.querySelector('.hw1-facts').innerText") or ""))
        if w == 1440: shot(page, "business-1440")
        if ph: shot(page, "business-390")
        # Momentum: no moat table
        go(page, "AAPL", "business"); put(page, "AAPL", G["fs"], G["ai"]); go(page, "AAPL", "business")
        mm = js(page, "()=>({moat:!!document.querySelector('[data-fs3-moat]'), streams:!!document.querySelector('[data-fs3-streams]'), engine:!!document.querySelector('[data-fs3-engine]')})")
        check(f"{tag} Business (Momentum): revenue table + engine, NO moat table", mm["streams"] and mm["engine"] and not mm["moat"], mm)
        # ───────── Results
        go(page, "COST", "results")
        pl = txt(page, "[data-fs3-price]") or ""
        check(f"{tag} Results: price line '$274.96 · 28 Nov · −32% จาก high 402.12' + Valuation", "$274.96 · 28 Nov · −32% จาก high 402.12" in pl and "Valuation P/E ~21×" in pl, pl)
        px(page, {"last": 274.96, "hi52": None, "offHi": None}, G["fs"], G["ai"]); go(page, "COST", "results")
        pl2 = txt(page, "[data-fs3-price]") or ""
        check(f"{tag} Results: without hi52 the '−32% จาก high' part is omitted", "$274.96 · 28 Nov" in pl2 and "จาก high" not in pl2, pl2)
        check(f"{tag} Results: FS2 tiles unchanged (2×2 from facts.q)", js(page, "()=>document.querySelectorAll('[data-hw2-pane=results] [data-hw2-tiles] > *').length") >= 2)
        cats = js(page, "()=>[...document.querySelectorAll('[data-fs3-cat]')].map(c=>({w:c.dataset.fs3Cat, t:c.innerText.replace(/\\s+/g,' ').trim(), st:(c.querySelector('[data-fs3-status]')||{}).dataset?.fs3Status, bg:c.querySelector('[data-fs3-status]') ? getComputedStyle(c.querySelector('[data-fs3-status]')).backgroundColor : ''}))")
        check(f"{tag} Results: catalysts short + long cards with 'title — step · when'", len(cats) == 2 and "งบ Q4 2026 — guidance capex 2027 · 3 Feb" in cats[0]["t"] and "ระยะสั้น · 1–6 เดือน" in cats[0]["t"] and "ระยะยาว · เกิน 6 เดือน – 2 ปี" in cats[1]["t"] and "อะไรจะเกิดขึ้น" in cats[0]["t"] and "อะไรอาจขยับราคา" in cats[0]["t"], cats)
        check(f"{tag} Results: status pills confirmed (green) · management-targeted (blue)", cats[0]["st"] == "confirmed" and cats[0]["bg"] == "rgb(230, 245, 236)" and cats[1]["st"] == "mgmt" and "management-targeted" in cats[1]["t"] and cats[1]["bg"] == "rgb(232, 238, 253)", [c["bg"] for c in cats])
        fs2 = copy.deepcopy(G["fs"]); fs2["cats"]["long"] = [{"title": "x", "status": "est"}]; fs2["cats"]["short"] = []
        put(page, "COST", fs2); go(page, "COST", "results")
        cc = js(page, "()=>({empty:(document.querySelector('[data-fs3-cat=short] [data-fs3-nocat]')||{}).innerText, est:(document.querySelector('[data-fs3-status=est]')||{}).innerText, bg:getComputedStyle(document.querySelector('[data-fs3-status=est]')).backgroundColor})")
        check(f"{tag} Results: empty window → muted 'ยังไม่พบ Catalyst เฉพาะที่มีหลักฐานรองรับกรอบเวลานี้' · est = grey 'externally estimated'", cc["empty"] == "ยังไม่พบ Catalyst เฉพาะที่มีหลักฐานรองรับกรอบเวลานี้" and cc["est"] == "externally estimated" and cc["bg"] == "rgb(239, 240, 243)", cc)
        put(page, "COST", G["fs"]); go(page, "COST", "results")
        tk = js(page, "()=>({hdr:[...document.querySelectorAll('[data-fs3-track] .fs3-th span')].map(e=>e.innerText.trim()), n:document.querySelectorAll('[data-fs3-track] [data-fs3-row=track]').length})")
        check(f"{tag} Results: tracking table headers exact · 3 rows", tk["n"] == 3 and (ph or tk["hdr"] == ["ตัวที่ต้องตาม", "ล่าสุด / งวด", "รอบหน้าเทียบกับ", "ผลแบบไหนเปลี่ยนมุมมอง"]), tk)
        nx = txt(page, "[data-fs3-next]") or ""
        check(f"{tag} Results: blue next-check box 'จุดตรวจถัดไปคือ งบ Q4 ในช่วง 3 Feb เพราะจะช่วยตอบว่า …'", nx.startswith("จุดตรวจถัดไปคือ งบ Q4 ในช่วง 3 Feb เพราะจะช่วยตอบว่า capex") and js(page, "()=>getComputedStyle(document.querySelector('[data-fs3-next]')).backgroundColor") == "rgb(244, 246, 254)", nx)
        order = js(page, "()=>{ const p=document.querySelector('[data-hw2-pane=results]'); const k=['[data-fs3-price]','[data-hw2-tiles]','[data-fs3-cat]','[data-fs3-track]','[data-fs3-next]','[data-hw2-rows]'].map(q=>{ const e=p.querySelector(q); return e ? e.getBoundingClientRect().top + p.scrollTop : -1; }); return k; }")
        check(f"{tag} Results: order price → tiles → catalysts → tracking → next → FS2 rows below", order == sorted(order) and min(order) >= 0, order)
        if w == 1440: shot(page, "results-1440")
        # ───────── AI thesis
        go(page, "COST", "ai")
        ai = txt(page, "[data-hw2-pane=ai]") or ""
        check(f"{tag} AI thesis: muted line + สรุป Thesis + ตัวขับเคลื่อนหลัก (4 rows) + ภาพเดิม → มุมมองใหม่ + Key risks numbered + Steelman bear + ถือว่า Thesis ผิดเมื่อ…", all(x in ai for x in ["AI view · ", "ใช้เทียบกับ thesis ของคุณทางขวา — AI ไม่กรอกช่องของคุณ", "สรุป Thesis", "ตัวขับเคลื่อนหลัก · Cloud กลายเป็นธุรกิจกำไร", "ลูกค้าได้อะไร", "ผลต่อกำไร", "ใหญ่พอไหม", "หลักฐานวันนี้", "ภาพเดิมของตลาด → มุมมองใหม่", "Key risks", "Steelman bear:", "ถือว่า Thesis ผิดเมื่อ…"]), ai[:300])
        check(f"{tag} AI thesis: risks are a numbered list (2 items)", js(page, "()=>document.querySelectorAll('[data-fs3-risks] li').length") == 2 and js(page, "()=>document.querySelector('[data-fs3-risks]').tagName") == "OL")
        check(f"{tag} AI thesis: bear = beige box · wrong = amber box", js(page, "()=>[getComputedStyle(document.querySelector('[data-fs3-bear]')).backgroundColor, getComputedStyle(document.querySelector('[data-fs3-wrong]')).backgroundColor]") == ["rgb(251, 247, 238)", "rgb(255, 243, 220)"])
        if w == 1440: shot(page, "ai-1440")
        # ───────── My thesis chips (Compounder)
        js(page, "()=>hw1SegSet(hwSym,'mine')"); page.wait_for_timeout(200)
        why = js(page, "()=>[...document.querySelectorAll('[data-hw2-grp=why] .hw2-chip')].map(c=>[c.dataset.txt, c.classList.contains('fact')])")
        check(f"{tag} My thesis · 1 I believe: the AI driver chip comes first (dashed)", why and why[0] == ["Cloud becomes a profit engine", True], why[:3])
        ev = js(page, "()=>[...document.querySelectorAll('[data-hw2-grp=evidence] .hw2-chip')].map(c=>c.dataset.txt)")
        check(f"{tag} My thesis · 2 evidence: chips from streams (chip / 'name pct%') + moat chip + tiles", "Ads 64% of revenue" in ev and "Cloud 24% of revenue" in ev and "Subs · platforms · devices 11%" in ev and "Cloud margin 23.7% → 36.2%" in ev, ev)
        check(f"{tag} My thesis · 2 evidence: hint 'FROM FACT SHEET · tap any row on the left …'", "FROM FACT SHEET · tap any row on the left (revenue, margin engine, advantages, tiles) to add it" in (js(page, "()=>[...document.querySelectorAll('[data-fs3-hint]')].map(e=>e.innerText).join('|')") or ""))
        exs = js(page, "()=>[...document.querySelectorAll('[data-hw2-grp=exit] .hw2-chip')].map(c=>[c.dataset.txt, c.classList.contains('fact')])")
        check(f"{tag} My thesis · 3 change: track[].chip then ai.wrong.chip (de-duplicated), then the generic chips", exs[0] == ["Backlog falls 2 qtrs while capex rises", True] and exs[1] == ["FCF negative a 3rd qtr", True] and any(not x[1] for x in exs[2:]), exs[:4])
        js(page, "()=>{ const c=document.querySelector('[data-hw2-grp=evidence] .hw2-chip[data-txt=\"Cloud 24% of revenue\"]'); c.click(); }"); page.wait_for_timeout(200)
        val = js(page, "()=>document.querySelector('[data-hw1-ta=evidence]').value")
        check(f"{tag} tap a chip → added to the field (still typeable)", "Cloud 24% of revenue" in val, val)
        # tap a row on the left
        js(page, "()=>hw1SegSet(hwSym,'business')"); page.wait_for_timeout(150)
        if ph: js(page, "()=>hw1SegSet(hwSym,'business')")
        js(page, "()=>document.querySelector('[data-fs3-row=moat][data-txt]').click()"); page.wait_for_timeout(200)
        val = js(page, "()=>document.querySelector('[data-hw1-ta=evidence]').value")
        check(f"{tag} tap a row on the left (advantage) → its chip is added to 'My evidence is…'", "Cloud margin 23.7% → 36.2%" in val, val)
        check(f"{tag} a row without a chip (engine) is not tappable", js(page, "()=>!document.querySelector('[data-fs3-engine][data-fs3-chip]') && !document.querySelector('[data-fs3-engine] [data-fs3-chip]')"))
        # disagree
        js(page, "()=>hw1SegSet(hwSym,'mine')"); page.wait_for_timeout(150)
        dis = js(page, "()=>{ const f=document.querySelector('[data-hw1-f=disagree]'); return f ? {pill:f.querySelector('.hw1-c').innerText, border:getComputedStyle(f).borderTopStyle, last:(f.previousElementSibling||{dataset:{}}).dataset.hw1F === 'exit'} : null; }")
        check(f"{tag} 'Where I disagree with the AI': dashed border + 'optional' pill, right after field 3", dis and dis["pill"] == "optional" and dis["border"] == "dashed" and dis["last"], dis)
        page.fill("[data-hw1-ta=disagree]", "AI says antitrust; I think AI search eating Search is bigger"); page.wait_for_timeout(150)
        js(page, "()=>hw1Save('COST', false)"); page.wait_for_timeout(500)
        saved = js(page, "()=>wlItemOf('COST').my_thesis.disagree")
        check(f"{tag} disagree saves on my_thesis.disagree", saved == "AI says antitrust; I think AI search eating Search is bigger", saved)
        js(page, "()=>{ renderWatchlist(); }"); page.wait_for_timeout(300)
        check(f"{tag} disagree reloads into the box", js(page, "()=>(document.querySelector('[data-hw1-ta=disagree]')||{}).value") == "AI says antitrust; I think AI search eating Search is bigger")
        cp = js(page, "()=>hw1CopyText(wlItemOf('COST'))")
        check(f"{tag} Copy for AI challenge includes 'Where I disagree with the AI: …'", "Where I disagree with the AI: AI says antitrust" in cp, cp[-300:])
        done = js(page, "()=>({done:hw2Done(wlItemOf('COST')), p:hw1Prog(wlItemOf('COST'), hw1Vals(wlItemOf('COST')))})")
        check(f"{tag} the optional field is not counted: n of 3 stays out of 3 (mark done still needs the 3 required)", done["p"]["tot"] == 3 and done["p"]["n"] <= 3 and (done["p"]["n"] < 3) == bool(done["p"]["miss"]), done)
        js(page, "()=>hw1SegSet(hwSym,'business')"); page.wait_for_timeout(100)
        F.setf(page, "COST", F.COMP); F.setf(page, "AAPL", F.MOM); put(page, "COST", G["fs"], G["ai"]); put(page, "AAPL", G["fs"], G["ai"])   # the save re-delivered the stored items
        # ───────── layout
        if not ph:
            for sym in ("COST", "AAPL"):
                for tab in ("business", "results", "ai"):
                    go(page, sym, tab); d = js(page, DOC)
                    check(f"{tag} {sym}/{tab}: the page does not scroll at {w}×{h}", d[0] <= d[1] + 1, d)
            go(page, "COST", "business")
            c = js(page, "()=>{ const c=document.querySelector('.hw1-facts'), m=document.querySelector('.hw1-mscroll'); return {facts:[c.scrollHeight, c.clientHeight], mine:[m.scrollHeight, m.clientHeight]}; }")
            check(f"{tag} left card scrolls inside itself (long Fact Sheet) · right card stays fixed", c["facts"][0] > c["facts"][1] and js(page, "()=>getComputedStyle(document.querySelector('.hw1-facts')).overflowY") in ("auto", "scroll"), c)
        else:
            go(page, "COST", "business")
            lbl = js(page, "()=>[...document.querySelectorAll('[data-hw1-seg]')].map(b=>[b.innerText.trim(), Math.round(b.getBoundingClientRect().height)])")
            check(f"{tag} phone: tabs ≥ 44px", lbl and all(x[1] >= 44 for x in lbl), lbl)
            for tab in ("business", "results", "ai"):
                js(page, "(t)=>hw1SegSet(hwSym,t)", tab); page.wait_for_timeout(200)
                check(f"{tag} phone {tab}: no horizontal overflow", js(page, "()=>document.documentElement.scrollWidth<=innerWidth+1"))
            js(page, "()=>hw1SegSet(hwSym,'business')"); page.wait_for_timeout(200)
            hh = js(page, "()=>[...document.querySelectorAll('[data-fs3-row].fs3-tap')].map(r=>Math.round(r.getBoundingClientRect().height))")
            check(f"{tag} phone: every tappable table row is a card ≥ 44px", hh and min(hh) >= 44, hh)
            shot(page, "mine-390") if False else None
        check(f"{tag} no console errors", not pe, pe[:3] if pe else "")
    finally:
        b.close()


def run_import(pw):
    tag = "[imp]"
    b, page, pe = F.open_fs2(pw, 1440, 900)
    try:
        base = {"schema": "living-thesis@1", "sym": "COST", "mode": "facts", "facts": F.COMP, "summary": {"biz": F.COMP["biz"]}}
        def parse(o): return js(page, "(t)=>{ const r=ltParse(t,'COST'); return r.err ? {err:r.err} : {fs:r.th.fs||null, ai:r.th.ai||null, warn:r.warn||'', view:r.th.view||null, keys:Object.keys(r.th)}; }", json.dumps(o))
        r = parse(dict(base, **G))
        check(f"{tag} valid file: fs + ai imported, no warning", r.get("fs") and r.get("ai") and not r["warn"], r)
        o = copy.deepcopy(G); o["fs"]["streams"][0]["why"] = "x" * 200; o["ai"]["bear"] = "y" * 300
        r = parse(dict(base, **o))
        st = r["fs"]["streams"][0] if r.get("fs") else {}
        check(f"{tag} over-length field dropped (only that field) + amber note; the rest imports", "why" not in st and st.get("name") and "bear" not in (r.get("ai") or {}) and r["ai"].get("thesis") and re.match(r"^Fact Sheet: 2 fields skipped · fs\.streams\[0\]\.why is longer than 140", r["warn"]), r)
        o = copy.deepcopy(G); o["fs"]["cats"]["short"][0]["status"] = "maybe"; o["fs"]["streams"][1]["pct"] = "24"
        r = parse(dict(base, **o))
        check(f"{tag} wrong type / enum → dropped with note (bad stream dropped, bad status field dropped)", len(r["fs"]["streams"]) == 2 and "status" not in r["fs"]["cats"]["short"][0] and "2 fields skipped" in r["warn"], r)
        r = parse(dict(base, view={"x": 1}, **G))
        check(f"{tag} a `view` block from an older skill is ignored", not r.get("view") and "view" not in r["keys"], r)
        r = parse(base)
        check(f"{tag} file without fs / ai is unchanged (no fs / ai keys, no warning)", r.get("fs") is None and r.get("ai") is None and not r["warn"], r)
        # save through the import sheet → stored on the thesis
        js(page, "(t)=>{ ltImportOpen('COST'); document.getElementById('ltJson').value=t; ltImpCheck(); }", json.dumps(dict(base, **G))); page.wait_for_timeout(300)
        check(f"{tag} preview lists the Fact Sheet sections", "Fact Sheet sections" in (js(page, TX, "[data-lt-prev]") or ""), js(page, TX, "[data-lt-prev]"))
        js(page, "()=>ltImpSave()"); page.wait_for_timeout(500)
        st = js(page, "()=>({fs:!!(wlItemOf('COST').thesis||{}).fs, ai:!!(wlItemOf('COST').thesis||{}).ai, sum:!!(wlItemOf('COST').thesis||{}).summary})")
        check(f"{tag} saved: fs + ai on the stock's thesis, facts kept", st["fs"] and st["ai"] and st["sum"], st)
        check(f"{tag} no console errors", not pe, pe[:3] if pe else "")
    finally:
        b.close()


if __name__ == "__main__":
    with sync_playwright() as pw:
        try: run_import(pw)
        except Exception as ex:
            import traceback; traceback.print_exc(); check(f"[imp] suite crashed: {ex}", False)
        for w, h in ([tuple(int(v) for v in a.split('x')) for a in os.environ['FS3_SIZES'].split(',')] if os.environ.get('FS3_SIZES') else [(1440, 900), (1280, 800), (390, 844), (360, 800)]):
            try: run(pw, w, h)
            except Exception as ex:
                import traceback; traceback.print_exc(); check(f"[{w}] suite crashed: {ex}", False)
    bad = [r for r in results if not r[1]]
    print("\nFS3: %d checks · %d fail" % (len(results), len(bad)))
    sys.exit(1 if bad else 0)
