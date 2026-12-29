#!/usr/bin/env python3
"""PH1 — iPhone pass (390): Watch swipe rules · Plan card header (⋯ only) + 'AT BROKER · NONE' · Flow catalyst 2 lines + week picker aligned to the date · Journal Details wraps · Today Act header has no stray '· —'. Desktop unchanged.
Run: python3 tests/run_tests_ph1.py   (PH1_SHOTS=1 writes docs/screenshots/ph1-{plan,flow,journal,today-act}.png)"""
import lib_phase39 as _P39
if __name__ == "__main__": _P39.TD6B_LEGACY = True   # TD6c: this suite checks the pre-TD6 Daily layout (dev hook dash.td6bLegacy) — see tests/TD6_retired.md
import os, sys
from playwright.sync_api import sync_playwright
import net_stub
from re1d_common import js, launch, check, results
import lrf_side as S
import run_tests_lrf2 as L2
import lr4_common as F4
import lr5b_common as JC
import rs2a_common as RC

HERE = os.path.dirname(os.path.abspath(__file__))
HIDE_NAV = "@media (max-width:600px){#tabsMain{display:none!important}}"
SHOTS = os.path.join(HERE, "..", "docs", "screenshots")


def shot(page, name, sel=None, full=True):
    if not os.environ.get("PH1_SHOTS"): return
    os.makedirs(SHOTS, exist_ok=True); p = os.path.join(SHOTS, "ph1-%s.png" % name)
    if sel: page.query_selector(sel).screenshot(path=p)
    else: page.screenshot(path=p, full_page=full)


SW = """([x,y,dx,dy,ms,sel])=>new Promise(res=>{
  const area = sel && document.querySelector(sel);
  if(sel && !area) return res(null);
  if(area){ const r = area.getBoundingClientRect(); x = r.left + r.width/2; y = r.top + r.height/2; }
  const tgt = document.elementFromPoint(x,y);
  if(!tgt || (area && !area.contains(tgt))) return res(null);
  const mk = (px,py)=>new Touch({identifier:1, target:tgt, clientX:px, clientY:py});
  const fire = (type, px, py)=>tgt.dispatchEvent(new TouchEvent(type, {bubbles:true, cancelable:true, touches:type==='touchend'?[]:[mk(px,py)], changedTouches:[mk(px,py)]}));
  fire('touchstart', x, y); fire('touchmove', x+dx/2, y+dy/2);
  setTimeout(()=>{ fire('touchend', x+dx, y+dy); res('ok'); }, ms);
})"""


def swipe(page, dx, dy=0, x=195, y=300, sel=None, ms=120):
    r = page.evaluate(SW, [x, y, dx, dy, ms, sel]); page.wait_for_timeout(450); return r


def watch(pw):
    tag = "[watch swipe 390]"
    b, page, pe, ce = RC.open_screen(pw, 390, 844)
    try:
        seg = lambda: js(page, "()=>wl1SegNow()")
        check(f"{tag} the swipe area keeps vertical scroll only (touch-action pan-y)", "pan-y" in js(page, "()=>getComputedStyle(document.getElementById('tabWatch')).touchAction"), js(page, "()=>getComputedStyle(document.getElementById('tabWatch')).touchAction"))
        # a real sideways-scrolling chip row in the swipe area
        js(page, """()=>{ const r = document.createElement('div'); r.id = 'ph1chips'; r.style.cssText = 'overflow-x:auto;white-space:nowrap;width:100%;height:44px;position:relative';
          r.innerHTML = '<span style="display:inline-block;width:1200px;height:40px">chips chips chips</span>'; const t = document.getElementById('tabWatch'); t.insertBefore(r, t.firstChild); window.scrollTo(0, 0); }""")
        page.wait_for_timeout(200)
        check(f"{tag} fixture row really scrolls sideways", js(page, "()=>{ const r = document.getElementById('ph1chips'); return r.scrollWidth > r.clientWidth + 1 }"))
        s0 = seg()
        chips = "#ph1chips"
        right = swipe(page, 120, 5, sel=chips)
        after_right = seg()
        left = swipe(page, -120, 5, sel=chips)
        check(f"{tag} swipe that starts on the chip row → no segment change",
              right == left == "ok" and after_right == seg() == s0, [s0, after_right, seg()])
        js(page, "()=>document.getElementById('ph1chips').remove()"); page.wait_for_timeout(150)
        page.locator("#tabWatch .screenModeToggle[aria-expanded=false]").click(timeout=4000)
        # Screen's stock rows are buttons. Start in the visible, non-interactive list header.
        list_header = "#tabWatch .screenrow.smallcap > span:first-child"  # Ticker remains a label
        on_sort = swipe(page, 120, 5, sel="#tabWatch .screenrow.smallcap [data-rs2-th=rs]")
        check(f"{tag} swipe on sortable header stays on Screen", on_sort == "ok" and seg() == s0)
        diagonal = swipe(page, 120, 120, sel=list_header)
        check(f"{tag} diagonal (|dx| = |dy|) → none", diagonal == "ok" and seg() == s0, [s0, seg()])
        slow = swipe(page, 35, 5, sel=list_header, ms=700)
        check(f"{tag} slow drag below 40 px → none", slow == "ok" and seg() == s0, [s0, seg()])
        short = swipe(page, 24, 0, sel=list_header)
        check(f"{tag} under 26 px → none", short == "ok" and seg() == s0, [s0, seg()])
        valid = swipe(page, 120, 50, sel=list_header)
        s1 = seg()
        check(f"{tag} |dx| = 2.4 × |dy| and ≥ 60px within 600ms on the list → previous segment",
              valid == "ok" and s0 == "screen" and s1 == "ladder", [valid, s0, s1])
        check(f"{tag} no page errors", not pe, pe[:2])
    finally:
        b.close()


def plan(pw):
    tag = "[plan 390]"
    d, cs = S.fixture()
    b, page, ce, pe = launch(pw, 390, 844, d=d, c=cs)
    try:
        S.go(page, "plan"); page.add_style_tag(content=HIDE_NAV)
        menus = page.locator('.pc2-card[data-bd-status=plan]:visible .pv-r1 [data-pc2-menu]')
        check(f"{tag} default Plan keeps the legacy menu parked", menus.count() >= 3 and not menus.first.is_visible())
        js(page, "()=>v491Parking.set('plan.cardContext')")
        h = js(page, """()=>[...document.querySelectorAll('.pc2-card[data-bd-status=plan]')].filter(c=>c.getClientRects().length).map(c=>{ const r = c.querySelector('.pv-r1'); const vis = [...r.children].filter(e=>e.getClientRects().length && e.getBoundingClientRect().width > 0);
          return {id:c.dataset.bdCard, cx:vis.some(e=>e.matches('[data-re4-card]')), dash:vis.some(e=>e.matches('[data-bd-pct=na]')), menu:vis.some(e=>e.querySelector('[data-pc2-menu]'))}; })""")
        check(f"{tag} plan card header: ⋯ present, no ✕, no stray —", len(h) >= 3 and all(x["menu"] and not x["cx"] and not x["dash"] for x in h), h)
        menus.first.click()
        m = js(page, "()=>[...document.querySelectorAll('[data-pc2-menupop] button')].filter(b=>b.getClientRects().length).map(b=>b.innerText.trim())")
        check(f"{tag} ⋯ menu: Edit plan + Cancel plan (the ✕ action, same label as its title)", m == ["Edit plan", "Cancel plan"], m)
        page.get_by_role("menuitem", name="Cancel plan", exact=True).click()
        check(f"{tag} Cancel plan opens the same cancel-with-reason sheet as ✕ did",
              page.locator('[data-core-sheet=cxplan] #cxReason').is_visible())
        page.locator('[data-re4-keep]').click()
        js(page, "()=>{ pc2MenuId = null; bdSeg = 'ord'; bdSetSeg && 0; bdRender(); }")
        js(page, "()=>{ for(const c of document.querySelectorAll('.pc2-card[data-bd-status=ord]')) c.remove(); }"); page.wait_for_timeout(200)
        js(page, "()=>{ const col = document.querySelector('[data-bd-col=ord]'); const n = col.querySelector('[data-bd-n]'); }")
        shot(page, "plan")
        check(f"{tag} no page errors", not pe, pe[:2])
    finally:
        b.close()
    # empty orders
    b, page, ce, pe = launch(pw, 390, 844, d=d, c={})
    try:
        S.go(page, "plan"); page.add_style_tag(content=HIDE_NAV)
        js(page, "()=>{ bdSeg = 'ord'; bdRender(); }"); page.wait_for_timeout(300)
        empty_orders(page, tag)
    finally:
        b.close()
    b, page, ce, pe = launch(pw, 1440, 900, d=d, c={})
    try:
        S.go(page, "plan")
        js(page, """()=>{
          const items = bdItems;
          bdItems = () => items().filter(it => it.status !== 'plan' && it.status !== 'ord');
          bdRender();
        }""")
        empty_orders(page, "[plan 1440]", desktop=True)
    finally:
        b.close()


def empty_orders(page, tag, desktop=False):
    e = js(page, """desktop=>{
      const root = document.querySelector(desktop ? '.v49-orders' : '[data-bd-col=ord]');
      const notes = [...root.querySelectorAll('.bd-none')].filter(n=>n.getClientRects().length);
      const note = notes[0], range = document.createRange();
      if(note) range.selectNodeContents(note);
      const count = desktop ? root.querySelector(':scope > .bd-ch .bd-n')
          : document.querySelector('[data-bd-segbtn=ord][aria-selected=true] b');
      return {text:note?.innerText.trim(), count:count?.innerText,
              notes:notes.length, lines:range.getClientRects().length,
              fits:!!note && note.scrollWidth <= note.clientWidth + 1,
              cards:root.querySelectorAll('[data-bd-card]').length};
    }""", desktop)
    expected = "ไม่มีรายการ" if desktop else "Nothing waiting at the broker."
    check(f"{tag} {('Orders' if desktop else 'Ordered')} shows zero and a single visible empty-state line",
          e == {"text": expected, "count": "0", "notes": 1, "lines": 1, "fits": True, "cards": 0}, e)


def flow(pw):
    tag = "[flow 390]"
    b, page, pe = F4.open_flow(pw, 390, 844)
    try:
        page.add_style_tag(content=HIDE_NAV)
        check(f"{tag} default Flow keeps catalyst tiles and inline tools parked",
              not page.locator('[data-lr4-tile]').first.is_visible() and not page.locator('#lr4Det > summary').is_visible())
        js(page, "()=>{ v491Parking.set('flow.assetTiles'); v491Parking.set('flow.inlineTools'); bdFlowTopRender(); }")
        r = js(page, """()=>[...document.querySelectorAll('[data-lr4-tile] .r2')].map(e=>{ const cs = getComputedStyle(e), lh = parseFloat(cs.lineHeight) || 16; return {t:e.innerText, ws:cs.whiteSpace, to:cs.textOverflow, lines:Math.round(e.scrollHeight / lh), clipped:e.scrollHeight > e.clientHeight + 1}; })""")
        check(f"{tag} catalyst text wraps (normal white-space, no ellipsis), ≤ 2 lines, nothing cut", r and all(x["ws"] == "normal" and x["to"] != "ellipsis" and x["lines"] <= 2 and not x["clipped"] for x in r) and any(x["lines"] == 2 for x in r), r)
        js(page, "()=>document.querySelector('[data-lr4-tile]').click()"); page.wait_for_timeout(250)
        check(f"{tag} tapping the card opens the full text panel", js(page, "()=>!!document.querySelector('[data-lr4-tile].open') && !!document.querySelector('.pv-flowpanel, [data-pv-flow], [data-bd-mc-panel]') || document.querySelector('[data-lr4-tile]').getAttribute('aria-expanded') === 'true'"))
        js(page, "()=>document.querySelector('[data-lr4-tile]').click()"); page.wait_for_timeout(200)
        week = page.get_by_role("combobox", name="Week", exact=True)
        g = week.evaluate("""s=>{
          const label = s.parentElement.querySelector('.lr4-wkg');
          label.scrollIntoView({block:'nearest'});
          const r = s.getBoundingClientRect(), t = label.getBoundingClientRect();
          const hit = (x,y) => document.elementFromPoint(x,y) === s;
          return { gap:Math.abs(r.left-t.left), width:Math.abs(r.width-t.width),
                   text:label.innerText, option:s.selectedOptions[0].text,
                   full:label.scrollWidth <= label.clientWidth+1,
                   hit:hit(t.left+1, r.top+r.height/2) && hit(t.right-1, r.top+r.height/2) };
        }""")
        check(f"{tag} the week picker spans the full visible date label",
              g["gap"] <= 4 and g["width"] <= 2 and g["full"] and g["hit"]
              and g["text"] == g["option"] + " · เหตุการณ์สัปดาห์นี้", g)
        week.select_option("-1")
        check(f"{tag} the week picker changes the selected date window",
              js(page, "()=>bdMacroWk") == -1
              and page.locator('.lr4-wkg').inner_text() != g["text"])
        week.select_option("0")
        d = js(page, """()=>{ const s = document.querySelector('#lr4Det > summary small'); if(!s) return null; const cs = getComputedStyle(s); return {ws:cs.whiteSpace, to:cs.textOverflow, full:s.scrollWidth <= s.clientWidth + 1, sw:document.documentElement.scrollWidth - innerWidth}; }""")
        check(f"{tag} Flow Details summary line wraps (no ellipsis, fully visible)", d and d["ws"] == "normal" and d["to"] != "ellipsis" and d["full"] and d["sw"] <= 0, d)
        shot(page, "flow")
        check(f"{tag} no page errors", not pe, pe[:2])
    finally:
        b.close()
    b, page, pe = F4.open_flow(pw, 1440, 900)
    try:
        js(page, "()=>{ v491Parking.set('flow.assetTiles'); v491Parking.set('flow.inlineTools'); bdFlowTopRender(); }")
        r = js(page, "()=>[...document.querySelectorAll('[data-lr4-tile] .r2')].every(e=>getComputedStyle(e).whiteSpace === 'nowrap' && getComputedStyle(e).textOverflow === 'ellipsis')")
        check("[flow 1440] desktop unchanged: catalyst stays one line with ellipsis", r)
        r = js(page, "()=>getComputedStyle(document.querySelector('#lr4Det > summary small')).textOverflow")
        check("[flow 1440] desktop unchanged: Details summary keeps its ellipsis", r == "ellipsis", r)
    finally:
        b.close()


def journal(pw):
    tag = "[journal 390]"
    b, page, pe = JC.open_journal(pw, 390, 844)
    try:
        page.add_style_tag(content=HIDE_NAV)
        check(f"{tag} default Journal keeps legacy Details parked", not page.locator('#lr5Det').is_visible())
        js(page, "()=>{ v491Parking.set('journal.legacyDetails'); lrSwPick('journal','both'); }")
        page.wait_for_timeout(300)
        d = js(page, """()=>{ const s = document.querySelector('#lr5Det > summary small'); if(!s) return null; const cs = getComputedStyle(s), lh = parseFloat(cs.lineHeight) || 16; return {ws:cs.whiteSpace, to:cs.textOverflow, ov:cs.overflow, lines:Math.round(s.getBoundingClientRect().height / lh), full:s.scrollWidth <= s.clientWidth + 1, sw:document.documentElement.scrollWidth - innerWidth}; }""")
        check(f"{tag} Details summary line wraps (no ellipsis, fully visible, no sideways scroll)", d and d["ws"] == "normal" and d["to"] != "ellipsis" and d["full"] and d["sw"] <= 0, d)
        page.evaluate("()=>document.getElementById('lr5Det').scrollIntoView()"); page.wait_for_timeout(200)
        shot(page, "journal", full=False)
        check(f"{tag} no page errors", not pe, pe[:2])
    finally:
        b.close()


def today(pw):
    tag = "[today 390]"
    d, cs = S.fixture()
    b, page, ce, pe = launch(pw, 390, 844, d=d, c=cs)
    try:
        L2.go(page); page.add_style_tag(content=HIDE_NAV)
        js(page, "()=>{ todayRefresh(true); }"); page.wait_for_timeout(300)
        t = js(page, """()=>{ const h = document.querySelector('.lr2-act .lr2-head'); const o = h.querySelector('[data-lr2-orisk]'); const x = h.querySelector('[data-au2-exec]'); return {txt:o.innerText.replace(/\\s+/g,' ').trim(), au:x ? {vis:x.getClientRects().length > 0, y:x.dataset.au2Y, none:x.hasAttribute('data-au2-none')} : null}; }""")
        check(f"{tag} Act header: Open risk … with no stray '· —'", "—" not in t["txt"] and (t["au"] is None or t["au"]["y"] != "0" or not t["au"]["vis"]), t)
        shot(page, "today-act", sel=".lr2-act")
        check(f"{tag} no page errors", not pe, pe[:2])
    finally:
        b.close()
    b, page, ce, pe = launch(pw, 1440, 900, d=d, c=cs)
    try:
        L2.go(page)
        t = js(page, "()=>{ const x = document.querySelector('.lr2-act [data-au2-exec]'); return x ? [x.getClientRects().length > 0, x.innerText.replace(/\\s+/g,' ')] : null }")
        check("[today 1440] desktop unchanged: the Placed chip keeps its long text", t is None or (t[0] and "Placed" in t[1]), t)
    finally:
        b.close()


def main():
    with sync_playwright() as pw:
        watch(pw); plan(pw); flow(pw); journal(pw); today(pw)
    bad = [r for r in results if not r[1]]
    print("SUMMARY ph1: %d checks, %d failing" % (len(results), len(bad)))
    for r in bad: print("FAIL", r[0])
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
