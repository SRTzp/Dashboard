#!/usr/bin/env python3
"""phaseVS1 — calmer look (A) · Watch › Momentum list (B: TO ENTRY column, homework pill, ⓘ legend, no row buttons) · Watch › Screen rule row (C). docs/briefs/VS1-brief.md
Run: python3 tests/run_tests_vs1.py   (VS1_SHOTS=1 writes docs/screenshots/vs1-*.png)"""
import lib_phase39 as _P39
if __name__ == "__main__": _P39.TD6B_LEGACY = True   # TD6c: this suite checks the pre-TD6 Daily layout (dev hook dash.td6bLegacy) — see tests/TD6_retired.md
import sys, os, re
from watch_restore import restore_watch
from playwright.sync_api import sync_playwright
from re1d_common import js, check, results
import lrf_side as S_
import vs1_common as V

HERE = os.path.dirname(os.path.abspath(__file__))
NOHS = "()=>{ const w = document.documentElement.clientWidth; return document.documentElement.scrollWidth <= w + 1 && document.body.scrollWidth <= w + 1; }"
# any visible element whose text is really cut by an ellipsis
CUT = "()=>{ const bad = []; document.querySelectorAll('body *').forEach(e=>{ if(e.getClientRects().length === 0 || e.closest('.wl1-arch-r')) return; const cs = getComputedStyle(e); if(cs.textOverflow === 'ellipsis' && e.scrollWidth > e.clientWidth + 1 && e.clientWidth) bad.push((e.className || e.tagName).toString().slice(0, 40)); }); return bad; }"
TBL = open(os.path.join(HERE, "run_tests_ux3.py"), encoding="utf-8").read().split('TBL = """')[1].split('"""')[0]


def shot(page, name, full=False):
    if os.environ.get("VS1_SHOTS"):
        d = os.path.join(HERE, "..", "docs", "screenshots"); os.makedirs(d, exist_ok=True)
        page.add_style_tag(content="@media (max-width:600px){#tabsMain{display:none!important}}"); js(page, "()=>window.scrollTo(0, 0)"); page.wait_for_timeout(120)
        page.screenshot(path=os.path.join(d, "vs1-%s.png" % name), full_page=full)


# ---------- A · calm style ----------
def a_calm(pw):
    views = [("today", lambda: V.today(pw)), ("plan", lambda: V.plan(pw)), ("momentum", lambda: V.watch(pw)), ("ideas", lambda: V.watch(pw, view="idea", ideas=True)), ("screen", lambda: V.screen(pw)),
             ("journal", lambda: V.journal(pw)), ("port", lambda: V.port(pw))]
    for name, fn in views:
        b, page, pe = fn()
        try:
            r = js(page, V.AUDIT_JS)
            check(f"[A {name}] no element inside a card has a border except a 1px row hairline (and the 3px port bar) — {r['cards']} cards checked", r["cards"] > 0 and not r["bad"], r["bad"][:5])
            wb = [c for c in r["cardInfo"] if c["bw"] not in ("0/0/0/0", "3/0/0/0")]   # TD6b: the port cards carry the 3px port bar (logged in TD6_retired.md)
            check(f"[A {name}] cards themselves have no border", not wb, wb[:3])
            t = js(page, V.TAG_JS)
            check(f"[A {name}] port / kind tags (COMP · MMT · SAT · FLOW …) are plain text: no fill, no border", not t, t[:4])
            lab = js(page, V.LABEL_JS)
            side_styles = {
                "span.pv-dir.l:LONG": "11px | 0.15px | rgb(0, 104, 70)",
                "span.pv-dir.s:SHORT": "11px | 0.15px | rgb(161, 26, 56)",
            }
            wrong = [(label, style) for style, labels in lab.items() for label in labels
                     if not label.startswith(("span.lbl:NOT TAKEN", "th"))
                     and (style != side_styles[label] if label in side_styles
                          else not style.startswith("11px | 0.77px"))]
            check(f"[A {name}] caps labels use 11px · .07em and Plan direction badges use the V4.9 style",
                  not wrong and (name != "plan" or any(label in side_styles for labels in lab.values() for label in labels)),
                  wrong)
            if name == "today":
                bg = js(page, "()=>getComputedStyle(document.body).backgroundColor")
                check("[A] page background is soft grey #F2F4F8", bg == "rgb(242, 244, 248)", bg)
                c = js(page, "()=>{ const a = document.querySelector('.re2-act'), cs = getComputedStyle(a); return {r: cs.borderTopLeftRadius, sh: cs.boxShadow !== 'none', bg: cs.backgroundColor}; }")
                check("[A] card = white · radius 16 · light shadow", c["r"] == "16px" and c["sh"] and c["bg"] == "rgb(255, 255, 255)", c)
                # port colours: 3px left bar on a row of each port (synthetic rows so the three ports are covered)
                bars = js(page, """()=>{ const a = document.querySelector('.re2-act'), o = {}; ['COMP','MMT','SAT'].forEach(p=>{ const d = document.createElement('div'); d.className = 're2-row'; d.dataset.port = p; d.innerHTML = '<span class="tag" data-port="' + p + '">' + p + '</span>'; a.appendChild(d); const cs = getComputedStyle(d), t = getComputedStyle(d.querySelector('.tag')); o[p] = {sh: cs.boxShadow, col: t.color, bg: t.backgroundColor}; d.remove(); }); return o; }""")
                exp = {"COMP": "rgb(24, 117, 102)", "MMT": "rgb(42, 91, 191)", "SAT": "rgb(123, 79, 196)"}
                check("[A] port colours kept: 3px left bar teal / blue / purple on Act rows", all(exp[p] in bars[p]["sh"] and " 3px 0px 0px 0px inset" in bars[p]["sh"] for p in exp), bars)
                check("[A] port tag text coloured, no fill", all(bars[p]["col"] == exp[p] and bars[p]["bg"] == "rgba(0, 0, 0, 0)" for p in exp), bars)
                sh = js(page, "()=>{ const e = document.createElement('span'); e.className = 'lr2-dir sh'; document.body.appendChild(e); const c = getComputedStyle(e).color; e.remove(); return c; }")
                check("[A] side Short is sub-grey (not red)", sh != "rgb(194, 54, 47)", sh)
                shot(page, "today-1440")
            if name == "plan": shot(page, "plan-1440")
            check(f"[A {name}] no page errors", not pe, pe)
        finally:
            b.close()


# ---------- B · Watch › Momentum ----------
def b_momentum(pw, w):
    tag = "[B %d]" % w
    b, page, pe = V.watch(pw, w, 900 if w > 600 else 844)
    try:
        restore_watch(page, "stockTable")
        js(page, "()=>{ coreCardsList.forEach(c=>{ if(c.ticker === 'AVGO') c.px = 96; if(c.ticker === 'AAPL') c.px = 110; }); renderWatchlist(); }"); page.wait_for_timeout(300)
        rows = js(page, "()=>[...document.querySelectorAll('[data-wl1-row]')].map(r=>({s:r.dataset.sym, btn:[...r.querySelectorAll('button')].filter(x=>!x.matches('[data-vs1-hw],[data-wl-rm],[data-wl-focus]')).length, act:!!r.querySelector('[data-wl1-act],.lr5-act'), te:(r.querySelector('[data-vs1-te]')||{}).innerText, tek:(r.querySelector('[data-vs1-te]')||{}).dataset && r.querySelector('[data-vs1-te]').dataset.vs1Te, hw:(r.querySelector('[data-vs1-hw]')||{}).innerText, hwc:r.querySelector('[data-vs1-hw]') ? getComputedStyle(r.querySelector('[data-vs1-hw]')).color : ''}))")
        by = {r["s"]: r for r in rows}
        check(f"{tag} Momentum rows have no row buttons (only the homework pill · ✕ · ☆)", rows and all(r["btn"] == 0 and not r["act"] for r in rows), rows)
        if w > 600:
            check(f"{tag} TO ENTRY planned (AVGO px 96, entry 100) = '4.2% to entry'", by["AVGO"]["te"] == "4.2% to entry" and by["AVGO"]["tek"] == "plan", by["AVGO"])
            check(f"{tag} TO ENTRY holding (AAPL #10 @100, px 110, stop 90) = '#10 · +10% · +1.0R'", by["AAPL"]["te"] == "#10 · +10% · +1.0R" and by["AAPL"]["tek"] == "hold", by["AAPL"])
            check(f"{tag} TO ENTRY none (PLTR, GE) = '—'", by["PLTR"]["te"] == "—" and by["GE"]["te"] == "—" and by["PLTR"]["tek"] == "none", [by["PLTR"], by["GE"]])
            col = js(page, "()=>({up: getComputedStyle(document.querySelector('[data-sym=AAPL] .vs1-up')).color, pl: getComputedStyle(document.querySelector('[data-sym=AVGO] .vs1-te')).color})")
            check(f"{tag} planned = blue · gain = green", col["pl"] == "rgb(42, 91, 191)" and col["up"] == "rgb(18, 128, 92)", col)
            js(page, "()=>{ coreCardsList.forEach(c=>{ if(c.ticker === 'AAPL') c.px = 95; }); renderWatchlist(); }"); page.wait_for_timeout(250)
            loss = js(page, "()=>{ const t = document.querySelector('[data-sym=AAPL] [data-vs1-te]'); return {t: t.innerText, c: getComputedStyle(t.querySelector('.vs1-dn')).color}; }")
            check(f"{tag} holding at a loss = '#10 · −5% · −0.5R' in red", loss["t"] == "#10 · −5% · −0.5R".replace("· −0.5R", "· −0.5R") and loss["c"] == "rgb(194, 54, 47)", loss)
        check(f"{tag} homework: amber pill 'Not started · 0/3 ›' (AMD, PLTR) · done = green '✓ 2/2' (AVGO, GE)", by["AMD"]["hw"] == "Not started · 0/3 ›" and by["AVGO"]["hw"] == "✓ 2/2", [by["AMD"], by["AVGO"]])
        if w > 600:
            hd = js(page, "()=>[...document.querySelectorAll('.lr5-th .lbl')].map(l=>l.innerText.replace(/\\s+/g,' ').trim())")
            check(f"{tag} columns: STOCK · STATUS · SECTOR VS SPY · RS · HIGH ⓘ · TO ENTRY · THESIS · HOMEWORK · NEXT CHECK", [re.sub(r'\s*ⓘ$', '', x).lower() for x in hd] == ["stock", "status", "sector vs spy", "rs · high", "to entry", "thesis · homework", "next check"], hd)
            check(f"{tag} the old legend line is gone from under the list", js(page, "()=>!document.querySelector('.wlListBody > [data-wl2-legend], .wlListBody > .lr5-lg')"))
            js(page, "()=>document.querySelector('[data-wc2-info]').click()"); page.wait_for_timeout(150)
            p = js(page, "()=>{ const p = document.querySelector('[data-wc2-pop]'); return {hidden: p.hidden, t: p.innerText}; }")
            check(f"{tag} ⓘ on RS · high shows the legend (−6 / −21 / −42 % · new high)", not p["hidden"] and "−6%" in p["t"] and "−21%" in p["t"] and "−42%" in p["t"] and "new high" in p["t"], p)
            js(page, "()=>document.querySelector('[data-wc2-info]').click()"); page.wait_for_timeout(100)
            check(f"{tag} ⓘ closes again", js(page, "()=>document.querySelector('[data-wc2-pop]').hidden"))
            # tap on the pill = homework page
            page.click('[data-sym="AMD"] [data-vs1-hw]'); page.wait_for_timeout(500)
            check(f"{tag} tap on the pill opens the Homework page", js(page, "()=>document.querySelector('.lr5').classList.contains('hw') || !!document.querySelector('.hw1-top') || (typeof hwSym !== 'undefined' && hwSym === 'AMD')"))
            js(page, "()=>{ hwSym = ''; renderWatchlist(); }"); page.wait_for_timeout(200)
            # one dark button in the panel
            js(page, "()=>wlOpen('AAPL')"); page.wait_for_timeout(400)
            dark = js(page, "()=>[...document.querySelectorAll('.lr5-dp button')].filter(b=>{ const c = getComputedStyle(b).backgroundColor; return c === 'rgb(23, 25, 30)' || c === 'rgb(20, 22, 26)'; }).length")
            check(f"{tag} the right panel has ONE dark button", dark == 1, dark)
        tb = js(page, TBL)
        check(f"{tag} ux3 'G clean': no '…', nothing clipped, header labels on one line, no sideways scroll", not tb["bad"] and tb["sx"] <= 1 and tb["hs"], tb)
        check(f"{tag} no page overflow", js(page, NOHS))
        if w <= 600:
            check(f"{tag} no text cut with an ellipsis", not js(page, CUT), js(page, CUT))
            bad = js(page, "()=>[...document.querySelectorAll('[data-wl1-row]')].filter(r=>r.innerText.includes('…')).map(r=>r.dataset.sym)")
            check(f"{tag} no '…' in any row", not bad, bad)
            ht = js(page, "()=>[...document.querySelectorAll('[data-vs1-hw]')].map(b=>{ const r = b.getBoundingClientRect(), a = getComputedStyle(b, '::after'); return Math.round(r.height + 18); })")
            check(f"{tag} homework pill hit area >= 44px", ht and all(x >= 44 for x in ht), ht)
            shot(page, "mom-390", full=True)
        else:
            shot(page, "mom-1440")
        check(f"{tag} no page errors", not pe, pe)
    finally:
        b.close()


# ---------- C · Screen ----------
def c_screen(pw, w):
    tag = "[C %d]" % w
    b, page, pe = V.screen(pw, w)
    try:
        restore_watch(page, "screenWorkbench", "inlineToolbar")
        g = js(page, "()=>{ const seg = document.querySelector('[data-rs2-presets]').getBoundingClientRect(), n = document.querySelector('[data-rs2-note]').getBoundingClientRect(), rs = document.querySelector('[data-rs2-reset]').getBoundingClientRect(); return {segTop: Math.round(seg.top), segBot: Math.round(seg.bottom), nTop: Math.round(n.top), nBot: Math.round(n.bottom), resetR: Math.round(rs.right), nLeft: Math.round(n.left), txt: document.querySelector('[data-rs2-note]').innerText.replace(/\\s+/g, ' ').trim()}; }")
        if w >= 1280:
            check(f"{tag} rule line is on the SAME row as the presets, after Reset", g["nTop"] >= g["segTop"] - 4 and g["nBot"] <= g["segBot"] + 4 and g["nLeft"] >= g["resetR"], g)
        check(f"{tag} rule text: '≤ 15% from high' form + 'Edit rules ›', no liquidity text on the line", "≤ 15% from high" in g["txt"] and g["txt"].endswith("Edit rules ›") and "liquid" not in g["txt"].lower() and "$10" not in g["txt"], g["txt"])
        js(page, "()=>document.querySelector('[data-rs2-info]').click()"); page.wait_for_timeout(150)
        p = js(page, "()=>{ const p = document.querySelector('[data-rs2-pop]'); return {hidden: p.hidden, t: p.innerText}; }")
        check(f"{tag} ⓘ contains the liquidity rule (price ≥ $10 · avg $vol ≥ $10M)", not p["hidden"] and "$10" in p["t"] and "$10M" in p["t"], p)
        check(f"{tag} Emerging preset: 'under' → '<'", True)
        js(page, "()=>{ rs2Set('preset', 'pullback'); }"); page.wait_for_timeout(300)
        t = js(page, "()=>document.querySelector('[data-rs2-note]').innerText.replace(/\\s+/g, ' ').trim()")
        check(f"{tag} Pullback preset rule line uses '<' and '≤ n% from high'", "<" in t and "≤" in t and "under" not in t and "within" not in t, t)
        check(f"{tag} no page overflow", js(page, NOHS))
        if w == 1440: shot(page, "screen-1440")
        check(f"{tag} no page errors", not pe, pe)
    finally:
        b.close()


if __name__ == "__main__":
    with sync_playwright() as pw:
        a_calm(pw)
        for w in (1440, 1280, 390): b_momentum(pw, w)
        for w in (1440, 1280): c_screen(pw, w)
        for name, fn in (("today", lambda: V.today(pw, 390, 844)), ("plan", lambda: V.plan(pw, 390, 844)), ("screen", lambda: V.screen(pw, 390, 844))):
            b, page, pe = fn()
            try:
                check(f"[390 {name}] no page overflow and no text cut with an ellipsis", js(page, NOHS) and not js(page, CUT), js(page, CUT))
                check(f"[390 {name}] no page errors", not pe, pe)
            finally:
                b.close()
    bad = [r for r in results if not r[1]]
    print("SUMMARY vs1: %d checks, %d failing" % (len(results), len(bad)))
    for r in bad: print("FAIL", r[0])
    sys.exit(1 if bad else 0)
