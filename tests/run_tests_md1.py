#!/usr/bin/env python3
"""MD1 — Today header: Mood card tidy (4 short rows) · goal in the title line · card close to the title · wider right column · Thai Manage money in ฿ (the ฿ rows are also in run_tests_mt1.py).
Run: python3 tests/run_tests_md1.py   (MD1_SHOTS=1 writes docs/screenshots/md1-today-1440.png + md1-today-390.png · brief docs/briefs/MD1-brief.md)"""
import lib_phase39 as _P39
if __name__ == "__main__": _P39.TD6B_LEGACY = True   # TD6b: this suite checks the pre-TD6 Daily layout (dev hook dash.td6bLegacy) — see tests/TD6_retired.md
import sys, os
from playwright.sync_api import sync_playwright
import hf5_common as H
import cp1_common as C
from re1d_common import js, check, results

SH = bool(os.environ.get("MD1_SHOTS"))
ROWS = "()=>[...document.querySelectorAll('[data-nt1b-status] [data-nt1b-row]')].map(r=>r.dataset.nt1bRow)"
TXT = "(s)=>{ const e=document.querySelector(s); return e ? e.innerText.replace(/\\s+/g,' ').trim() : null; }"
HOT = "()=>{ lr2Hot = ()=>({has:true, nLead:6, lead:[{sym:'XLP', nm:'Staples'}, {sym:'XLRE', nm:'Real Estate'}, {sym:'XLU', nm:'Utilities'}], imp:{sym:'IGV', nm:'Software'}, lag:[{sym:'SMH', nm:'Semis'}, {sym:'XLK', nm:'Tech'}]}); }"
GOAL = "(p)=>{ td3GoalRaw = ()=>({cur:'THB', start:1000000, target:10000000, startDate:'2026-01-01', deadline:''}); glGoalOf = ()=>null; glLog = ()=>[{d:'2026-01-02', v:1000000 + 9000000 * p / 100}]; }"


def state(page, spy=-0.07, st=-0.11, eq="red", cr="red"):
    C.market(page, spy, st); C.regime(page, eq, cr); C.today(page)


def run(pw, w):
    tag = "[%d]" % w
    ph = w < 600
    b, page, ce, pe = H.start(pw, w, 900 if w > 600 else 844)
    try:
        C.seed(page)
        js(page, HOT); js(page, GOAL, 20)
        if not ph:
            js(page, "()=>localStorage.removeItem('dash.td6bLegacy')")
            C.today(page)
            geometry = js(page, """()=>{
                const page = document.querySelector('#tabToday .v491-today.page');
                const rect = page.getBoundingClientRect(), css = getComputedStyle(page);
                return [rect.width, parseFloat(css.paddingLeft), parseFloat(css.paddingRight)];
            }""")
            width, left, right = geometry
            check(f"{tag} Today has up to 1320px of content and 24px desktop gutters",
                  abs(width - left - right - min(w - 48, 1320)) <= 1
                  and all(abs(gutter - 24) <= 0.1 for gutter in (left, right)), geometry)
            js(page, "()=>localStorage.setItem('dash.td6bLegacy','1')")
        js(page, "()=>v491Parking.set('today.compactLayout')")
        state(page)
        # ───── 1 · rows
        rows = js(page, ROWS)
        check(f"{tag} Mood card has exactly 4 rows: MOOD · MARKET · HOT · MACRO", rows == ["mood", "market", "hot", "macro"], rows)
        mood = js(page, TXT, "[data-nt1b-row=mood]")
        check(f"{tag} MOOD: [Pullback] Core 75% · good time to buy, then [Risk-off] Momentum 60%", mood == "MOOD Pullback Core 75% · good time to buy Risk-off Momentum 60%", mood)
        pills = js(page, "()=>[document.querySelector('.nt1b-mood .pill'), document.querySelector('[data-md1-mmtpill]')].map(e=>[e.innerText, getComputedStyle(e).color])")
        check(f"{tag} MOOD pills: Pullback BLUE · Momentum's own state (Risk-off) AMBER", pills[0] == ["Pullback", "rgb(59, 79, 196)"] and pills[1][0] == "Risk-off" and pills[1][1] in ("rgb(169, 110, 6)", "rgb(154, 91, 0)"), pills)
        grp = js(page, "()=>[...document.querySelectorAll('[data-md1-g]')].map(g=>g.innerText.toLowerCase().includes('risk-off'))")
        check(f"{tag} 'Risk-off' only in Momentum's group, never next to Compounder", grp == [False, True], grp)
        mk = js(page, TXT, "[data-nt1b-row=market]")
        check(f"{tag} MARKET: numbers only 'SPY −7% · SET −11%' (no HYG/ACWI words, no 'from high')", mk.startswith("MARKET SPY −7% · SET −11%") and "HYG" not in mk and "from high" not in mk, mk)
        amb = js(page, "()=>[...document.querySelectorAll('.cp1-mk .cp1-am')].map(e=>e.innerText)")
        check(f"{tag} MARKET: both numbers ≥ 7% are amber", amb == ["−7%", "−11%"], amb)
        dots = js(page, "()=>[...document.querySelectorAll('[data-wc1-pill]')].map(d=>[d.innerText.trim(), d.className])")
        check(f"{tag} two pills = the two regime signals (WC1): both red → amber · 'Credit red · 20d' / 'Equity red · 20d'", len(dots) == 2 and dots[0][0] == "Credit red · 20d" and dots[1][0] == "Equity red · 20d" and all("pa" in x[1].split() for x in dots), dots)
        hot = js(page, TXT, "[data-nt1b-row=hot]")
        if ph: check(f"{tag} HOT shows 2 chips + '+n' (iPhone)", hot.startswith("HOT ↗ Staples ↗ Real Estate +4") and "Utilities" not in hot, hot)
        else: check(f"{tag} HOT: 3 rising + '+n', falling ones on the same line", hot.startswith("HOT ↗ Staples ↗ Real Estate ↗ Utilities +3") and "↘ Semis" in hot, hot)
        mac = js(page, TXT, "[data-nt1b-row=macro]")
        check(f"{tag} MACRO row + 'Playbook ›' kept", mac is not None and mac.endswith("Playbook ›"), mac)
        # ───── 2 · other market states
        state(page, -0.01, -0.01, "green", "green")
        m2 = js(page, "()=>[document.querySelector('[data-nt1b-row=mood]').innerText.replace(/\\s+/g,' ').trim(), document.querySelector('.nt1b-mood .pill').innerText, getComputedStyle(document.querySelector('.nt1b-mood .pill')).color, getComputedStyle(document.querySelector('.cp1-mk')).color, document.querySelectorAll('.cp1-mk .cp1-am').length, [...document.querySelectorAll('[data-wc1-pill]')].map(d=>getComputedStyle(d).color)]")
        check(f"{tag} normal market: grey [Normal] Core 100% · Momentum 100% · SPY/SET grey · pills green", m2[0] == "MOOD Normal Core 100% · Momentum 100%" and m2[1] == "Normal" and m2[2] == "rgb(95, 102, 114)" and m2[4] == 0 and m2[5] == ["rgb(14, 107, 76)"] * 2 and m2[3] != "rgb(154, 91, 0)", m2)
        state(page, -0.09, -0.06, "green", "green")
        m3 = js(page, "()=>[document.querySelector('[data-nt1b-row=mood]').innerText.replace(/\\s+/g,' ').trim(), getComputedStyle(document.querySelector('[data-md1-mmtpill]')).color]")
        check(f"{tag} pullback from the indexes alone: Momentum pill follows its own state (Risk-on green)", "Pullback" in m3[0] and "Risk-on Momentum 100%" in m3[0] and m3[1] in ("rgb(14, 107, 76)", "rgb(18, 128, 92)"), m3)
        js(page, "()=>{ cp1Mk = null; re1Cache = {}; todayRefresh(true); }"); page.wait_for_timeout(300)
        state_txt = js(page, TXT, "[data-nt1b-row=market]")
        check(f"{tag} missing market data → 'SPY — (no data yet)', never '…'", "SPY — (no data yet)" in (js(page, TXT, "[data-nt1b-row=market]") or "") and "…" not in (js(page, TXT, "[data-nt1b-status]") or ""), state_txt)
        state(page)
        # ───── 3 · goal in the title line
        g = js(page, """()=>{ const v=document.querySelector('.lr2-viewrow'), g=document.querySelector('[data-md1-goal]'); if(!g) return null; const gr=g.getBoundingClientRect(), vr=v.getBoundingClientRect(), t=document.querySelector('[data-lr2-title]').getBoundingClientRect(), sw=document.querySelector('.lr2-viewrow .sw').getBoundingClientRect();
          const bar=g.querySelector('.md1-gb'), br=bar.getBoundingClientRect(), fill=bar.querySelector('i').getBoundingClientRect(), of=g.querySelector('.md1-of');
          return {inRow: g.closest('.lr2-viewrow') === v, inCard: !!document.querySelector('[data-nt1b-status] [data-md1-goal]'), txt: g.innerText.replace(/\\s+/g,' ').trim(), pct: g.querySelector('[data-ln4-goalpct]').innerText, barW: Math.round(br.width), fillPct: Math.round(fill.width / br.width * 100), ofShown: getComputedStyle(of).display !== 'none', right: gr.left > t.right && gr.right <= sw.left + 1 && gr.right <= vr.right + 1}; }""")
        check(f"{tag} goal sits in the title line (not in the Mood card): 'Goal ▬ 20%' + {'(no ‘of ฿10M’ on iPhone)' if ph else '‘of ฿10M’'}", g and g["inRow"] and not g["inCard"] and g["pct"] == "20%" and g["txt"].startswith("Goal") and g["ofShown"] == (not ph) and (ph or g["txt"].endswith("of ฿10M")) and (g["right"] or ph), g)   # TD6d: on the phone the goal is 'Goal 20%' on the one status line (still inside the view row), not beside the title
        check(f"{tag} goal bar: {'none on the phone (TD6d: "Goal 20%" text only)' if ph else 'thin green progress bar (~90px), fill = 20%'}", g and ((g["barW"] == 0) if ph else (abs(g["barW"] - 90) <= 4 and abs(g["fillPct"] - 20) <= 2)), g)
        mood_has_goal = "oal" in (js(page, TXT, "[data-nt1b-row=mood]") or "")
        check(f"{tag} the Mood card carries no goal any more", not mood_has_goal)
        page.click("[data-md1-goal]"); page.wait_for_timeout(300)
        check(f"{tag} tap on the goal → Accounts goal view opens", js(page, "()=>!!document.querySelector('[data-ln4-goaldet]')"))
        page.click("[data-md1-goal]"); page.wait_for_timeout(300)
        check(f"{tag} tap again closes it", js(page, "()=>!document.querySelector('[data-ln4-goaldet]')"))
        # ───── 4 · spacing
        sp = js(page, "()=>{ const v=document.querySelector('.lr2-viewrow').getBoundingClientRect(), c=document.querySelector('[data-nt1b-status]').getBoundingClientRect(); return [Math.round(c.top - v.bottom), Math.round(v.bottom), Math.round(c.top)]; }")
        check(f"{tag} Mood card top within 16px of the title line (gap {sp[0]}px)", 0 <= sp[0] <= 16, sp)
        # ───── 5 · widths (desktop) · no clipping
        if not ph:
            widths = "()=>{ const main = document.querySelector('.lr2-main'); return [main.querySelector('.lr2-side').getBoundingClientRect().width, main.querySelector('.lr2-actcol').getBoundingClientRect().width, localStorage.getItem('td.rightW'), main.clientWidth, parseFloat(getComputedStyle(main).columnGap)]; }"
            ws = js(page, widths)
            check(f"{tag} right column +20% over 440 (528 ±2%) · saved width untouched · left column still ≥ 640", abs(ws[0] - 528) <= 528 * 0.02 and ws[2] is None and ws[1] >= 640, ws)
            if w == 1440:
                # MD1 used the lean shell's 1280px cap. The shared mockup shell removed it.
                page.set_viewport_size({"width": 1280, "height": 900})
                narrow = js(page, widths)
                page.set_viewport_size({"width": w, "height": 900})
                check(f"{tag} left column fills the 1440px shell and stays ≈ 730–760 at the former 1280px cap",
                      ws[3] == w and abs(ws[0] + ws[1] + ws[4] - w) <= 1 and 720 <= narrow[1] <= 770, [ws, narrow])
            clip = js(page, """()=>{ const out=[]; document.querySelectorAll('.lr2-actcol *').forEach(e=>{ const c=getComputedStyle(e); if((c.textOverflow==='ellipsis' || c.overflow==='hidden') && e.scrollWidth > e.clientWidth + 1 && e.clientWidth > 0 && e.children.length === 0 && e.innerText.trim()) out.push(e.className + ' :: ' + e.innerText.slice(0, 40)); }); return out; }""")
            check(f"{tag} every left-column row fits on its line (no '…')", not clip, clip[:6])
        # ───── 6 · no "…" in the card / nothing sticks out
        el = js(page, """()=>{ const c=document.querySelector('[data-nt1b-status]'), cr=c.getBoundingClientRect(), bad=[]; c.querySelectorAll('*').forEach(e=>{ const s=getComputedStyle(e); if(s.textOverflow==='ellipsis' && e.scrollWidth > e.clientWidth + 1) bad.push('ellipsis ' + e.className); const r=e.getBoundingClientRect(); if(r.width > 0 && r.right > cr.right + 1) bad.push('out ' + e.className); }); return [bad, c.innerText.includes('…')]; }""")
        check(f"{tag} Mood card: no '…' and nothing past the card edge", not el[0] and not el[1], el)
        if ph: check(f"{tag} iPhone: no horizontal scroll", js(page, "()=>document.documentElement.scrollWidth <= document.documentElement.clientWidth + 1"))
        if SH: C.png(page, "md1-today-%d" % w)
        check(f"{tag} no console errors / page errors", not ce and not pe, (ce + pe)[:3])
    finally:
        b.close()


if __name__ == "__main__":
    with sync_playwright() as pw:
        for w in (1440, 390):
            try: run(pw, w)
            except Exception as e:
                check(f"[{w}] crashed: {str(e)[:200]}", False, str(e)[:600])
    bad = [r for r in results if not r[1]]
    print(f"SUMMARY md1: {len(results) - len(bad)}/{len(results)}")
    sys.exit(1 if bad else 0)
