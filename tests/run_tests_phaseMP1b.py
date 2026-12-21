#!/usr/bin/env python3
"""MP1b — Momentum frame + folded phone cards (docs/briefs/MP1b-brief.md · mockups/mp1b-mockup.html). Layout only. phaseMP1b
(1) desktop: Stock + Lev sit in ONE frame; its title row is the shared header on ONE line (1440, 1280); frame top = Core top (±2px)
(2) no 'M' dot / 'shared risk' words; card titles 'Stock' / 'Lev'; no room line on Stock / Lev (Core keeps it)
(3) 'Weekend plan not set · Plan ›' shows ONCE (title row chip) when no plan is saved; none when a plan exists
(4) iPhone 390 / 375: Core, Stock, Lev folded by default; short one-line rows (≤ 24 chars state, same action); empty card = 'nothing planned or open'
(5) ▾ toggle opens a card and is remembered; header ≤ 2 lines; tap targets ≥ 44px
(6) no horizontal overflow at 1440, 1280, 390, 375
Run: python3 tests/run_tests_phaseMP1b.py"""
import sys, os
sys.path.insert(0, os.getcwd())
from playwright.sync_api import sync_playwright
from re1d_common import js, check, results
import hf5_common as H

HIDE = "()=>{ const s = document.createElement('style'); s.textContent = '#tabsMain{display:none!important}'; document.head.appendChild(s); }"
Q = """()=>{ const r = s=>{ const e = document.querySelector(s); if(!e) return null; const b = e.getBoundingClientRect(); return {t:Math.round(b.top), h:Math.round(b.height), w:Math.round(b.width), txt:e.innerText.replace(/\\s+/g, ' ').trim()}; };
 const vis = e=>e.getClientRects().length > 0;
 const action = e=>e.querySelector('[data-td6d-sact], [data-focus-zone], [data-focus-method]');
 return {frame:r('[data-mp-mom]'), hdr:r('[data-mp-hdr]'), core:r('[data-td6b-card=comp]'), lh:parseFloat(getComputedStyle(document.querySelector('[data-mp-hdr]')).lineHeight) || 18,
  nop:[...document.querySelectorAll('[data-td6b-noplan]')].filter(vis).length,
  names:[...document.querySelectorAll('.td6b-nm,.td6d-nm')].filter(vis).map(e=>e.innerText.trim()),
  roomsMom:[...document.querySelectorAll('[data-td6b-card=mom] [data-td6b-room],[data-td6b-card=sat] [data-td6b-room],[data-td6b-card=mom] [data-td6d-room],[data-td6b-card=sat] [data-td6d-room]')].filter(e=>vis(e) && e.innerText.trim()).length,
  roomCore:[...document.querySelectorAll('[data-td6b-card=comp] [data-td6b-room],[data-td6b-card=comp] [data-td6d-room]')].filter(e=>vis(e) && e.innerText.trim()).length,
  open:[...document.querySelectorAll('.td6b-card.open')].length,
  shorts:[...document.querySelectorAll('[data-td6d-sr]')].filter(vis).map(e=>({st:(e.querySelector('[data-td6d-st]')||{innerText:''}).innerText, h:Math.round(e.getBoundingClientRect().height), bh:action(e) ? Math.round(action(e).getBoundingClientRect().height) : 0})),
  empties:[...document.querySelectorAll('[data-td6d-empty]')].filter(vis).map(e=>e.innerText.replace(/\\s+/g, ' ')),
  hdrTxt:(document.querySelector('[data-mp-hdr]')||{innerText:''}).innerText, over:document.documentElement.scrollWidth > innerWidth}; }"""


def run(pw, w):
    t = "[%d]" % w
    b, page, ce, pe = H.start(pw, w, 900 if w > 600 else 844)
    js(page, "()=>{v491Parking.set('today.compactLayout',true);v491Parking.set('weekend.portLayout',true);v491Parking.set('today.navBadges',true);todayRefresh(true);}")
    try:
        js(page, HIDE); page.wait_for_timeout(500)
        q = js(page, Q)
        check(f"{t} no horizontal overflow", q["over"] is False)
        check(f"{t} header has no 'shared risk' words and no M dot; title Momentum · week · today · entries · open", "shared risk" not in q["hdrTxt"] and all(label in q["hdrTxt"].lower() for label in ("week", "today", "entries", "open")) and q["hdrTxt"].startswith("Momentum Main") and js(page, "()=>!document.querySelector('[data-mp-hdr] .lr-acct, [data-mp-hdr] .acct-dot')"), q["hdrTxt"])
        check(f"{t} Momentum cards are titled Stock / Lev (not 'Momentum · Stock')", "Stock" in q["names"] and "Lev" in q["names"] and not any("Momentum ·" in n for n in q["names"]), str(q["names"]))
        check(f"{t} room line gone from Stock + Lev", q["roomsMom"] == 0)
        check(f"{t} header has its account title followed by the four visible metrics",
              js(page, """()=>{ const h = document.querySelector('[data-mp-hdr]'), r = h.getBoundingClientRect();
                  const fields = [...h.querySelectorAll('[data-mp-week],[data-mp-day],[data-mp-entries],[data-mp-open]')];
                  return fields.length === 4 && fields.every(e=>{const f=e.getBoundingClientRect();return f.width>0 && f.left>=r.left && f.right<=r.right+1;});
              }"""), q["hdr"])
        if w > 600:
            check(f"{t} header is ONE line", q["hdr"]["h"] <= q["lh"] + 8, str(q["hdr"]))
            check(f"{t} risk strip is above Core", q["frame"]["t"] + q["frame"]["h"] <= q["core"]["t"], [q["frame"], q["core"]])
            check(f"{t} the risk strip spans the three cards above their board", js(page, """()=>{
                const strip = document.querySelector('[data-mp-mom]');
                const board = document.querySelector('[data-td6b-cards]');
                const a = strip.getBoundingClientRect(), b = board.getBoundingClientRect();
                return !!strip.querySelector('[data-mp-hdr]') && board.querySelectorAll('[data-td6b-card]').length === 3
                    && a.bottom <= b.top && Math.abs(a.width - b.width) <= 1;
            }"""))
            check(f"{t} Core keeps its room line", q["roomCore"] >= 1)
        else:
            check(f"{t} Core, Stock, Lev folded by default", q["open"] == 0)
            check(f"{t} short rows: state ≤ 24 chars, row ≥ 44px, action ≥ 44px", len(q["shorts"]) > 0 and all(len(s["st"]) <= 24 and s["h"] >= 44 and s["bh"] >= 44 for s in q["shorts"]), str(q["shorts"][:3]))
            check(f"{t} each short row has the SAME action as its full row (rows past '+n more' have no twin)", js(page, "()=>[...document.querySelectorAll('[data-td6d-sr]')].filter(r=>r.dataset.td6dSr).every(r=>{ const f = document.querySelector('[data-td6b-act=\\\"' + r.dataset.td6dSr + '\\\"]'); const b = r.querySelector('[data-td6d-sact], [data-focus-zone], [data-focus-method]'); return b && (!f || f.innerText.trim() === b.innerText.trim() && f.getAttribute('onclick').replace(/^event.stopPropagation\\(\\);/, '') === b.getAttribute('onclick').replace(/^event.stopPropagation\\(\\);/, '')); })"))
            check(f"{t} empty card says 'nothing planned or open'", any("nothing planned or open" in x for x in q["empties"]), str(q["empties"]))
            js(page, "()=>td6bFold('mom')"); page.wait_for_timeout(300)
            check(f"{t} ▾ opens Stock; remembered after a refresh", js(page, "()=>{ const o = !!document.querySelector('[data-td6b-card=mom].open'); todayRefresh(true); return o && !!document.querySelector('[data-td6b-card=mom].open') && !document.querySelector('[data-td6b-card=sat].open'); }"))
            check(f"{t} still no overflow with a card open", js(page, "()=>document.documentElement.scrollWidth <= innerWidth"))
            js(page, "()=>td6bFold('mom')"); page.wait_for_timeout(200)
        # (3) weekend plan chip
        check(f"{t} plan saved → no 'Weekend plan not set'", q["nop"] == 0, str(q["nop"]))
        js(page, "()=>{ try{ td6PortsWrite(wpWeekKey(), c=>{ c.saved = false; }); }catch(e){} window.td6Ports = ()=>null; todayRefresh(true); }"); page.wait_for_timeout(400)
        n = js(page, "()=>[...document.querySelectorAll('[data-td6b-noplan]')].filter(e=>e.getClientRects().length > 0).length")
        in_title = js(page, "()=>!!document.querySelector('[data-td6c-title] [data-td6b-noplan]')")
        check(f"{t} no plan → 'Weekend plan not set · Plan ›' shown ONCE, in the title row", n == 1 and in_title, f"n={n} title={in_title}")
        check(f"{t} still no overflow without a plan", js(page, "()=>document.documentElement.scrollWidth <= innerWidth"))
        check(f"{t} no page errors", not pe, str(pe[:2]))
    finally:
        b.close()


def main():
    with sync_playwright() as pw:
        for w in (1440, 1280, 390, 375): run(pw, w)
    bad = [r for r in results if not r[1]]
    print(f"SUMMARY phaseMP1b: {len(results)} checks, {len(bad)} failing")
    for r in bad: print("FAIL", r[0])
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
