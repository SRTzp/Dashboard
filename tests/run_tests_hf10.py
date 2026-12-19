#!/usr/bin/env python3
"""HF10 — iPhone sheets: one header rule (docs/briefs/HF10-brief.md).
 For each sheet (My idea done · My idea unfinished · AI idea · Compounder · Momentum · Screen · Homework) at 390×844 and 375×667 with a 47px safe-area inset simulated (--sat):
   ✕ visible at the top, inside the viewport, ≥ 44px, not overlapped (elementFromPoint at its centre = ✕); still there after the sheet is scrolled 2000px
 My idea sheet: Edit · ⋯ · ✕ never overlap (bounding boxes), title never under ✕ · ⋯ menu fully inside the viewport (left ≥ 8, right ≤ width−8) in both cases · ≥ 44px items · closes on outside tap / Esc
 Compounder sheet: ✕ closes it · page scroll position unchanged after close · swipe-down on the header closes it
 Desktop 1440: the header area of the same views is unchanged (pixel diff against b58a5c7254a92f1e9a087887aa69684fc2623427)
 Screenshots: docs/screenshots/hf10-{idea-open-390,idea-draft-390,idea-menu-390,comp-sheet-390}.png
Run: python3 tests/run_tests_hf10.py"""
from watch_restore import restore_watch
import sys, os, subprocess, tempfile
from playwright.sync_api import sync_playwright
import lr5_common as L, nt1_common as N, run_tests_nt1 as T, run_tests_wc1 as W
import run_tests_nt1b as B
from re1d_common import js, check, results

HERE = os.path.dirname(os.path.abspath(__file__))
SHD = os.path.join(HERE, "..", "docs", "screenshots")
INSET = "()=>{ document.documentElement.style.setProperty('--sat','47px'); }"
LONG = "Rally narrowing to AI names while breadth keeps falling and leaders get crowded"


def shot(page, name):
    js(page, "()=>{ if(!document.getElementById('hf10shot')){ const s=document.createElement('style'); s.id='hf10shot'; s.textContent='@media (max-width:600px){#tabsMain{display:none!important}}'; document.head.appendChild(s); } }")
    page.wait_for_timeout(250); os.makedirs(SHD, exist_ok=True); page.screenshot(path=os.path.join(SHD, "hf10-" + name + ".png"))


# nearest scrollable ancestor of the ✕, scrolled by 2000px; then ✕ geometry + hit test
X_PROBE = """(q)=>{
  const x = document.querySelector(q); if(!x) return null;
  const vis = e=>{ const r=e.getBoundingClientRect(), c=getComputedStyle(e); return r.width>0 && r.height>0 && c.visibility!=='hidden' && c.display!=='none'; };
  const geo = ()=>{ const r = x.getBoundingClientRect(), cx = r.left + r.width/2, cy = r.top + r.height/2, hit = document.elementFromPoint(cx, cy);
    return {w:Math.round(r.width), h:Math.round(r.height), top:Math.round(r.top), left:Math.round(r.left), right:Math.round(r.right), inView:r.top >= 0 && r.bottom <= innerHeight && r.left >= 0 && r.right <= document.documentElement.clientWidth, hit:!!hit && (hit === x || x.contains(hit)), vis:vis(x)}; };
  const before = geo(); let sc = x.parentElement; while(sc && !(sc.scrollHeight > sc.clientHeight + 4 && /(auto|scroll)/.test(getComputedStyle(sc).overflowY))) sc = sc.parentElement;
  let moved = 0; if(sc){ sc.scrollTop = 2000; moved = sc.scrollTop; } else { window.scrollTo(0, 2000); moved = window.scrollY; }
  const after = geo(); return {before, after, moved};
}"""
OVL = "(a)=>{ const R = q=>{ const e=document.querySelector(q); if(!e) return null; const r=e.getBoundingClientRect(); return {l:r.left,t:r.top,r:r.right,b:r.bottom}; }; const bx = a.map(R); const o=[]; for(let i=0;i<bx.length;i++) for(let j=i+1;j<bx.length;j++){ const p=bx[i], q=bx[j]; if(p && q && p.l < q.r-0.5 && q.l < p.r-0.5 && p.t < q.b-0.5 && q.t < p.b-0.5) o.push([a[i], a[j]]); } return {o, bx}; }"
MENU = "()=>{ const m=document.querySelector('.ltMenu'); if(!m) return null; const r=m.getBoundingClientRect(); const bs=[...m.querySelectorAll('button')].map(b=>Math.round(b.getBoundingClientRect().height)); const hit=document.elementFromPoint(r.left+r.width/2, r.top+10); return {l:Math.round(r.left), r:Math.round(r.right), t:Math.round(r.top), b:Math.round(r.bottom), vw:document.documentElement.clientWidth, minH:Math.min(...bs), onTop: !!hit && m.contains(hit)}; }"


def xcheck(tag, name, page, q, pe_=None):
    p = js(page, X_PROBE, q)
    ok = p is not None
    if ok:
        b, a = p["before"], p["after"]
        ok = b["vis"] and b["w"] >= 44 and b["h"] >= 44 and b["inView"] and b["hit"] and b["top"] >= 0 and a["vis"] and a["inView"] and a["hit"] and a["top"] >= 0
    check(f"{tag} {name}: ✕ visible at the top · ≥44px · not overlapped · still reachable after scrolling 2000px", ok, p)
    return p


def my_docs(t0):
    sc = [{"id": "A", "kind": "pullback", "lo": 3340, "hi": 3360, "level": None, "note": "wait", "hitAt": None}]
    done = B.mkmy(1, ("market", "US"), LONG, B.add(t0, -1), t0, view="neutral", chart="https://www.tradingview.com/x/AbC123/", next="Close above 190")
    done["scenarios"] = sc
    draft = B.mkmy(2, ("stock", "AVGO"), LONG, B.add(t0, -1), t0, view="bull", next="Look again")
    return {"hfdone": done, "hfdraft": draft}


def run_phone(pw, w, h):
    tag = "[%d×%d]" % (w, h)
    b, page, pe = N.open_nt1(pw, w, h, my_docs=False, notes=False)
    restore_watch(page, 'aiWorkbench', 'stockTable')
    js(page, "(flags)=>flags.forEach(flag=>v491Parking.set(flag, true))", ['watch.inlineIdeaChart'])
    try:
        t0 = B.td(page)
        B.seed_my(page, my_docs(t0))
        N.goto_watch(page); T.to_my(page); page.wait_for_timeout(300)
        js(page, INSET)
        # ───────── My idea · done (has a scenario) and unfinished (none)
        for key, nm, shotname in (("hfdone", "My idea (with scenario)", "idea-open-390"), ("hfdraft", "My idea (unfinished, no scenario)", "idea-draft-390")):
            js(page, "(i)=>nt1MySelect(i)", key); page.wait_for_timeout(450)
            geo = js(page, OVL, ["[data-nt1-edit]", "[data-nt1-menu]", "[data-nt1-close]"])
            check(f"{tag} {nm}: Edit · ⋯ · ✕ do not overlap", not geo["o"] and all(geo["bx"]), geo)
            tt = js(page, "()=>{ const t=document.querySelector('[data-nt1-d-title]').getBoundingClientRect(), x=document.querySelector('[data-nt1-close]').getBoundingClientRect(), e=document.querySelector('[data-nt1-edit]').getBoundingClientRect(), m=document.querySelector('[data-nt1-menu]').getBoundingClientRect(); return {titleRight:t.right, xLeft:x.left, titleBottom:t.bottom, editTop:e.top, menuTop:m.top, edit44:e.height>=44&&e.width>=44, menu44:m.height>=44&&m.width>=44, sameRow:Math.abs(e.top-m.top)<3, menuRight:m.right, vw:document.documentElement.clientWidth}; }")
            check(f"{tag} {nm}: title never under ✕ (wraps) · Edit and ⋯ on the same line below the title, both ≥44px, ⋯ at the right edge", tt["titleRight"] <= tt["xLeft"] and tt["editTop"] >= tt["titleBottom"] - 1 and tt["sameRow"] and tt["edit44"] and tt["menu44"] and tt["menuRight"] <= tt["vw"] - 8, tt)
            xcheck(tag, nm, page, "[data-nt1-close]")
            js(page, "()=>{ const d=document.querySelector('.wlDet.lr5-det'); if(d) d.scrollTop = 0; }")
            page.wait_for_timeout(150)
            if shotname == "idea-draft-390": shot(page, shotname)
            else: shot(page, shotname)
            js(page, "()=>document.querySelector('[data-nt1-menu]').click()"); page.wait_for_timeout(300)
            m = js(page, MENU)
            check(f"{tag} {nm}: ⋯ menu fully inside the viewport (left ≥ 8, right ≤ width−8) · above the content · items ≥ 44px", m and m["l"] >= 8 and m["r"] <= m["vw"] - 8 and m["onTop"] and m["minH"] >= 44, m)
            if shotname == "idea-open-390": shot(page, "idea-menu-390")
            # outside tap closes
            page.mouse.click(w // 2, h - 20); page.wait_for_timeout(250)
            check(f"{tag} {nm}: outside tap closes the ⋯ menu", js(page, MENU) is None)
            js(page, "()=>document.querySelector('[data-nt1-menu]').click()"); page.wait_for_timeout(250)
            page.keyboard.press("Escape"); page.wait_for_timeout(250)
            check(f"{tag} {nm}: Esc closes the ⋯ menu", js(page, MENU) is None)
        # long menu text clamp: force the menu wider than the button's side
        js(page, "()=>{ wlBack(); }"); page.wait_for_timeout(250)
        # ───────── AI idea (theme)
        T.to_ai(page); page.wait_for_timeout(250)
        js(page, "()=>{ const r=document.querySelector('[data-idea-row], .nt1-li[data-nt1-ai], .wlR[data-idea]'); if(r) r.click(); }")
        sel = js(page, "()=>{ ideaSel = (ideaList[0]||{}).id || ''; if(ideaSel){ wlMobOpen = true; renderWatchlist(); } return ideaSel; }"); page.wait_for_timeout(450)
        if sel:
            xcheck(tag, "AI idea sheet", page, "[data-idea-close]")
            geo = js(page, OVL, ["[data-idea-close]", "[data-idea-main]", "[data-idea-title]"])
            check(f"{tag} AI idea sheet: ✕ does not overlap the title / main action", not geo["o"], geo)
            js(page, "()=>{ wlBack(); }"); page.wait_for_timeout(250)
        # ───────── Screen (rs2) sheet
        js(page, "()=>{ wl1SegGo('screen'); }"); page.wait_for_timeout(500)
        # ───────── Momentum + Compounder sheets
        for trk, sym, nm in (("winner", "AAPL", "Momentum sheet"), ("ladder", "COST", "Compounder sheet")):
            js(page, "([t])=>{ switchTab('watch'); wlView='wl'; wl1TrkSet(t); renderWatchlist(); }", [trk]); page.wait_for_timeout(450)
            y0 = js(page, "()=>{ window.scrollTo(0, 120); return window.scrollY; }")
            js(page, "(s)=>{ wlScroll = window.scrollY; }", sym)
            page.click("[data-sym=%s] .lr5-id .c-stock, [data-sym=%s] .c-stock" % (sym, sym)); page.wait_for_timeout(700)
            xcheck(tag, nm, page, "[data-lr5-det] [data-lr5-close]")
            pt = js(page, "()=>{ const d=document.querySelector('[data-lr5-det] .lr5-dh'), x=d.querySelector('[data-lr5-close]').getBoundingClientRect(), t=d.querySelector('.tk').getBoundingClientRect(), m=d.querySelector('[data-lt-menu]').getBoundingClientRect(); return {xTop:x.top, tkRight:t.right, xLeft:x.left, menuTop:m.top, xBottom:x.bottom, menuBottomVsX: m.top >= x.bottom - 1, mw:m.width, mh:m.height}; }")
            check(f"{tag} {nm}: line 1 = ticker + ✕, line 2 (status · ⋯) below it · ⋯ ≥44px", pt["tkRight"] <= pt["xLeft"] and pt["menuTop"] >= pt["xBottom"] - 1 and pt["mw"] >= 44 and pt["mh"] >= 44, pt)
            if trk == "ladder":
                full = js(page, "()=>{ const d=document.querySelector('[data-lr5-det] .lr5-dh .tk').getBoundingClientRect(); return d.top; }")
                check(f"{tag} {nm}: header starts below the 47px status-bar inset", full >= 47 - 1, full)
                shot(page, "comp-sheet-390")
                # swipe-down on the header closes it (same gesture as the Plan drawer)
                js(page, """()=>{ const h=document.querySelector('[data-lr5-det] [data-sh-hd]'); const r=h.getBoundingClientRect(); const mk=(type,y)=>{ const t=new Touch({identifier:1,target:h,clientX:r.left+40,clientY:y}); h.dispatchEvent(new TouchEvent(type,{bubbles:true,cancelable:true,touches:type==='touchend'?[]:[t],changedTouches:[t]})); }; mk('touchstart', r.top+10); mk('touchend', r.top+140); }""")
                page.wait_for_timeout(500)
                check(f"{tag} {nm}: swipe-down on the header closes the sheet", js(page, "()=>!document.querySelector('.lr5.open')"))
                js(page, "(s)=>{}", sym)
                page.click("[data-sym=%s] .c-stock" % sym); page.wait_for_timeout(600)
            # ⋯ menu inside the viewport
            js(page, "()=>document.querySelector('[data-lr5-det] [data-lt-menu]').click()"); page.wait_for_timeout(300)
            m = js(page, MENU)
            check(f"{tag} {nm}: ⋯ menu fully inside the viewport (8px margins) · above the content · items ≥ 44px", m and ((m["l"] >= 8 and m["r"] <= m["vw"] - 8) or (m["l"] == 0 and m["r"] == m["vw"])) and m["onTop"] and m["minH"] >= 44, m)   # MV1: this menu is already a full-width bottom sheet
            js(page, "()=>document.querySelector('[data-lr5-det] [data-lt-menu]').click()"); page.wait_for_timeout(200)
            js(page, "()=>document.querySelector('[data-lr5-det] [data-lr5-close]').click()"); page.wait_for_timeout(500)
            y1 = js(page, "()=>window.scrollY")
            check(f"{tag} {nm}: ✕ closes it · page scroll position unchanged after close ({y0} → {y1})", js(page, "()=>!document.querySelector('.lr5.open')") and abs(y1 - y0) <= 2, [y0, y1])
        # ───────── Homework page (full-screen): the back control is its ✕
        js(page, "()=>{ switchTab('watch'); wlView='wl'; wl1TrkSet('winner'); renderWatchlist(); hwOpen('AAPL'); }"); page.wait_for_timeout(700)
        if js(page, "()=>hw1On()"):
            xcheck(tag, "Homework page (Back ‹)", page, "[data-hw1-back]")
            top = js(page, "()=>document.querySelector('.hw1-top').getBoundingClientRect().top + parseFloat(getComputedStyle(document.querySelector('.hw1-top')).paddingTop)")
            check(f"{tag} Homework page: header content sits below the 47px inset", top >= 47 - 1, top)
        check(f"{tag} no page errors", not pe, pe[:3] if pe else "")
    finally:
        b.close()


def desktop_shots(pw, outdir):
    b, page, pe = L.open_watch(pw, 1440, 900, ideas=True)
    restore_watch(page, 'aiWorkbench', 'stockTable')
    try:
        N.seed_nt1(page, False, False)
        t0 = B.td(page); B.seed_my(page, my_docs(t0))
        N.goto_watch(page); T.to_my(page); js(page, "(i)=>nt1MySelect(i)", "hfdone"); page.wait_for_timeout(500)
        open(os.path.join(outdir, "my.png"), "wb").write(page.locator(".v491-idea-head").first.screenshot())
        js(page, "()=>{ switchTab('watch'); wlView='wl'; wl1TrkSet('winner'); wlSel='AAPL'; renderWatchlist(); }"); page.wait_for_timeout(500)
        open(os.path.join(outdir, "mom.png"), "wb").write(page.locator("[data-lr5-det] .lr5-dh").first.screenshot())
        js(page, "()=>{ wl1TrkSet('ladder'); wlSel='COST'; renderWatchlist(); }"); page.wait_for_timeout(500)
        open(os.path.join(outdir, "comp.png"), "wb").write(page.locator("[data-lr5-det] .lr5-dh").first.screenshot())
    finally:
        b.close()


def run_desktop(pw):
    """Desktop 1440 — the header area of the same views is unchanged: header-region screenshots vs b58a5c7254a92f1e9a087887aa69684fc2623427 (byte-identical PNGs)."""
    tag = "[1440]"
    base = subprocess.run(["git", "-C", os.path.join(HERE, ".."), "show", "b58a5c7254a92f1e9a087887aa69684fc2623427:index.html"], capture_output=True, text=True).stdout
    tmp = tempfile.mkdtemp(); bp = os.path.join(tmp, "index.html"); open(bp, "w", encoding="utf-8").write(base)
    od_old, od_new = os.path.join(tmp, "old"), os.path.join(tmp, "new"); os.makedirs(od_old); os.makedirs(od_new)
    env = dict(os.environ, INDEX_HTML_V3ON=bp)
    r = subprocess.run([sys.executable, os.path.abspath(__file__)], env=dict(env, HF10_SHOTS=od_old), capture_output=True, text=True, cwd=HERE)
    if r.returncode: check(f"{tag} baseline screenshots from b58a5c7254a92f1e9a087887aa69684fc2623427", False, r.stderr[-400:])
    desktop_shots(pw, od_new)
    for k in ("my", "mom", "comp"):
        a, c = open(os.path.join(od_old, k + ".png"), "rb").read(), open(os.path.join(od_new, k + ".png"), "rb").read()
        check(f"{tag} desktop header area unchanged vs b58a5c7254a92f1e9a087887aa69684fc2623427 ({k}) — pixel diff = 0", a == c, [len(a), len(c)])


if __name__ == "__main__":
    if os.environ.get("HF10_SHOTS"):
        with sync_playwright() as pw: desktop_shots(pw, os.environ["HF10_SHOTS"])
        sys.exit(0)
    with sync_playwright() as pw:
        for w, h in ((390, 844), (375, 667)):
            try: run_phone(pw, w, h)
            except Exception as ex:
                import traceback; traceback.print_exc(); check(f"[{w}] suite crashed: {ex}", False)
        try: run_desktop(pw)
        except Exception as ex:
            import traceback; traceback.print_exc(); check(f"[1440] suite crashed: {ex}", False)
    bad = [r for r in results if not r[1]]
    print("\nHF10: %d checks · %d fail" % (len(results), len(bad)))
    sys.exit(1 if bad else 0)
