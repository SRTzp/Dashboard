#!/usr/bin/env python3
"""IPH1 — iPhone audit (permanent tool).  Opens every tab / sub-tab / sheet / overlay the E2E1 crawl and the THAI journey know about, on the
fixtures + one long-text fixture, at 390x844 and 375x667 (top safe-area simulated at 47 px), and reports per view:
  1 text cut with "…" / text-overflow:ellipsis without a visible `more` · scrollWidth > clientWidth on a text element
  2 anything past the screen edge (horizontal page scroll · element right > viewport)
  3 overlap of interactive elements (boxes intersect · elementFromPoint at the centre is not the element)
  4 tap target < 44x44
  5 sheets: ✕ visible inside the viewport, below the safe area, also after scrolling the sheet
  6 more than one dark (primary) button in one card / sheet
  7 desktop label column on phone (label cell with empty space under it while the content is squeezed)
  8 a control alone on its own row only because it wrapped (filter chips not in one scroll row)
Run:   python3 tests/iph1_audit.py            → prints totals (+ findings with IPH1_VERBOSE=1)
       IPH1_BASELINE=1 python3 tests/iph1_audit.py   → also writes docs/reports/IPH1-audit-before.json  (the "before" counts)
       IPH1_WRITE=1 python3 tests/iph1_audit.py      → writes docs/reports/IPH1-audit.md (table, worst first, ≤ 80 lines, before → after)
Importable: audit(pw) → list of findings {view, w, check, sig, el, what}."""
import sys, os, json, re
from playwright.sync_api import sync_playwright
import e2e1_common as E
from e2e1_common import js
import run_tests_e2e1 as R

HERE = os.path.dirname(os.path.abspath(__file__))
REPORTS = os.path.join(HERE, "..", "docs", "reports")
SAFE_TOP = 47
VIEWPORTS = [(390, 844), (375, 667), (1280, 800), (1440, 900)]   # QF1 (QA1 row 12): + the two desktop sizes
DESKTOP_CHECKS = (1, 2, 3)   # desktop viewports (> 600 px) run only the checks that apply to a mouse layout: cut text, past the edge, overlap (no 44 px tap target / notch / phone-only checks)
CHECK_NAMES = {1: "text cut / clipped", 2: "past the screen edge", 3: "interactive overlap", 4: "tap target < 44", 5: "sheet ✕ / safe area", 6: "> 1 dark button", 7: "label column on phone", 8: "control alone on a wrapped row"}
MECHANICAL = (1, 2, 3, 4, 5)

LONG_TH = "บันทึกยาวมากสำหรับทดสอบการตัดข้อความบนหน้าจอโทรศัพท์ขนาดเล็ก " * 3
LONG_TICKER = "BRKB.LONGTICKER12"

# JS: one pass over the current DOM → findings for checks 1-4, 6-8. Sheets (5) are checked separately.
AUDIT_JS = r"""(safeTop)=>{
  const out = [], W = innerWidth, H = innerHeight;
  const vis = e => { const r = e.getBoundingClientRect(); if(!(r.width > 0 && r.height > 0)) return false; const c = getComputedStyle(e); return c.visibility !== 'hidden' && c.display !== 'none' && +c.opacity > 0; };
  const sig0 = e => { let s = e.tagName.toLowerCase(); const id = e.id ? '#' + e.id : ''; const cl = String(e.className && e.className.baseVal === undefined ? e.className : '').trim().split(/\s+/).filter(x=>x && !/^(on|show|open|sel|active|h44[abr])$/.test(x)).slice(0, 2).map(x=>'.' + x).join(''); const da = [...e.attributes].filter(a=>/^data-/.test(a.name) && a.name !== 'data-h44').slice(0, 1).map(a=>'[' + a.name + ']').join(''); return s + id + cl + da; };
  const sig = e => sig0(e) + (e.parentElement && e.parentElement !== document.body ? ' ‹ ' + sig0(e.parentElement).split('[')[0] : '');
  const txt = e => (e.innerText || e.value || e.getAttribute('aria-label') || e.title || '').replace(/\s+/g, ' ').trim().slice(0, 40);
  const root = document.body;
  const inScroller = e => { for(let n = e.parentElement; n && n !== document.body; n = n.parentElement){ const c = getComputedStyle(n); if(/(auto|scroll)/.test(c.overflowX) && n.scrollWidth > n.clientWidth + 1) return true; } return false; };
  const topLayer = e => { const ov = e.closest('.overlay.show, .ui-sheet-backdrop, .core-sheet, [role=dialog]'); return ov; };
  const hasOpenSheet = !![...document.querySelectorAll('.overlay.show, .ui-sheet-backdrop, .core-sheet, [role=dialog]')].some(vis);
  const scope = e => !hasOpenSheet || !!topLayer(e);
  // 2 · page edge
  if(document.documentElement.scrollWidth > W + 1) out.push({c:2, el:'html', w:'page scrolls sideways (' + document.documentElement.scrollWidth + ' > ' + W + ')'});
  // 1 · clipped / ellipsis text
  root.querySelectorAll('*').forEach(e=>{
    if(!vis(e) || !scope(e)) return;
    if(!/^(SPAN|DIV|B|I|A|BUTTON|LABEL|P|H1|H2|H3|H4|TD|TH|LI|SUMMARY|SMALL|EM|STRONG)$/.test(e.tagName)) return;
    const hasText = [...e.childNodes].some(n=>n.nodeType === 3 && n.textContent.trim().length > 1); if(!hasText) return;
    const c = getComputedStyle(e);
    // On phones the visible page name moves to the top bar, with a 1px semantic H1 left in place.
    // Only accept that H1 when its visible counterpart is present, matches and fits.
    if(e.matches(':is(#tabJournal,#tabMix) .lr5-hd .v491-page-title > h1') &&
       c.position==='absolute' && c.clipPath==='inset(50%)' && e.offsetWidth===1 && e.offsetHeight===1){
      const label = document.querySelector(e.closest('#tabJournal') ? '.topbar .phoneJournal' : '.topbar .phonePort');
      if(label && vis(label) && txt(label)===txt(e) && label.scrollWidth<=label.clientWidth+1 &&
         label.getBoundingClientRect().right<=W && label.getBoundingClientRect().left>=0) return;
    }
    let tw = 0; [...e.childNodes].forEach(n=>{ if(n.nodeType === 3 && n.textContent.trim()){ const rg = document.createRange(); rg.selectNodeContents(n); const rr = rg.getBoundingClientRect(); tw = Math.max(tw, rr.width); } });   /* text width itself (a 44px ::after hit area must not count as overflow) */
    const avail = e.clientWidth - parseFloat(c.paddingLeft) - parseFloat(c.paddingRight);
    const over = tw > avail + 1.5 && avail > 0;
    const ell = over && c.textOverflow === 'ellipsis';
    const clip = over && /(hidden|clip)/.test(c.overflowX) && c.textOverflow !== 'ellipsis';
    const sw = over && !/(hidden|clip|auto|scroll)/.test(c.overflowX) && !inScroller(e) && !e.closest('svg');
    const more = e.title || e.querySelector('[data-more], .more') || e.closest('[title]');
    if((ell || clip || sw) && !more) out.push({c:1, el:sig(e), w:(ell ? 'ellipsis' : clip ? 'clipped' : 'overflows') + ' · "' + txt(e) + '" ' + e.scrollWidth + '>' + e.clientWidth});
  });
  // 2 · element right edge
  root.querySelectorAll('button, a, input, select, textarea, [role=button], .card, section, h1, h2, .row, [data-ln4] *').forEach(e=>{
    if(!vis(e) || !scope(e) || inScroller(e)) return;
    const r = e.getBoundingClientRect(); if(r.right > W + 1 && r.left < W && !e.closest('[hidden], svg')){ const c = getComputedStyle(e); if(c.position === 'fixed' && r.left >= W) return; out.push({c:2, el:sig(e), w:'right ' + Math.round(r.right) + ' > ' + W + ' · "' + txt(e) + '"'}); }
  });
  // interactive set
  const ia = [...root.querySelectorAll('button, a[href], a[onclick], input:not([type=hidden]), select, textarea, [role=button], summary, [onclick]')].filter(e=>vis(e) && scope(e) && !e.disabled && !e.closest('[aria-hidden=true]'));
  // dedupe nested (an onclick wrapper that contains a button counts once: keep the innermost control)
  const leaf = ia.filter(e=>!ia.some(o=>o !== e && e.contains(o)));
  const fixedOf = e=>{ for(let n = e; n && n !== document.body; n = n.parentElement){ const p = getComputedStyle(n).position; if(p === 'fixed' || p === 'sticky') return n; } return null; };
  const ctl = e=>e && e.closest('button, a[href], input, select, textarea, summary, [role=button]');
  // 4 · tap targets (visible controls with text / icon; skip inline text links inside running text)
  leaf.forEach(e=>{
    const r = e.getBoundingClientRect(); if(r.bottom < 0 || r.top > H * 4) return;
    const inline = e.tagName === 'A' && getComputedStyle(e).display === 'inline' && e.parentElement && e.parentElement.childNodes.length > 1;
    if(inline) return;
    const hit = p=>{ const q = getComputedStyle(e, p); return q.content !== 'none' && q.content !== 'normal' && parseFloat(q.width) >= 43.5 && parseFloat(q.height) >= 43.5 && q.position === 'absolute'; }, okAfter = hit('::after') || hit('::before');   /* IPH1: a 44x44 hit area drawn by ::after counts */
    if((r.width < 44 - 0.5 || r.height < 44 - 0.5) && !okAfter){ const cs = getComputedStyle(e); const pad = e.matches('input[type=checkbox], input[type=radio]') && e.closest('label'); if(pad) return; out.push({c:4, el:sig(e), w:Math.round(r.width) + 'x' + Math.round(r.height) + ' · "' + txt(e) + '"'}); }
  });
  // 3 · overlap of controls
  const real = e=>/^(BUTTON|A|INPUT|SELECT|TEXTAREA|SUMMARY)$/.test(e.tagName) || e.getAttribute('role') === 'button';
  const boxes = leaf.filter(real).map(e=>({e, r:e.getBoundingClientRect()})).filter(b=>b.r.top < H * 4);
  for(let i = 0; i < boxes.length; i++){ for(let j = i + 1; j < boxes.length; j++){
    const a = boxes[i].r, b = boxes[j].r, ix = Math.min(a.right, b.right) - Math.max(a.left, b.left), iy = Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top);
    if(ix > 4 && iy > 4 && !boxes[i].e.contains(boxes[j].e) && !boxes[j].e.contains(boxes[i].e) && fixedOf(boxes[i].e) === fixedOf(boxes[j].e)){
      const px = Math.max(a.left, b.left) + ix / 2, py = Math.max(a.top, b.top) + iy / 2;
      const stack = px >= 0 && py >= 0 && px <= W && py <= H ? document.elementsFromPoint(px, py) : [];
      const first = boxes[i].e, second = boxes[j].e;
      // A scrolled control keeps its layout bounds even where its scroll container clips it.
      if(stack.length && (first.contains(stack[0]) || second.contains(stack[0])) &&
          stack.some(el=>first.contains(el)) && stack.some(el=>second.contains(el))) out.push({c:3, el:sig(boxes[i].e) + ' × ' + sig(boxes[j].e), w:'boxes overlap ' + Math.round(ix) + 'x' + Math.round(iy) + ' · "' + txt(boxes[i].e) + '" / "' + txt(boxes[j].e) + '"'});
    }
  } }
  // A layout centre outside an inner scrollport can land on its footer.
  // Require a real centre hit after revealing the control, then restore the fixture.
  function reachableAfterScroll(e, y){
    for(let pane = e.parentElement; pane && pane !== document.body; pane = pane.parentElement){
      if(pane.scrollHeight <= pane.clientHeight || !['auto','scroll'].includes(getComputedStyle(pane).overflowY)) continue;
      const top = pane.getBoundingClientRect().top + pane.clientTop, bottom = top + pane.clientHeight;
      if(y >= top && y < bottom) continue;
      const saved = pane.scrollTop;
      try {
        pane.scrollTo({top:saved + y - (top + bottom) / 2, behavior:'instant'});
        const r = e.getBoundingClientRect(), cy = r.top + r.height / 2;
        return cy >= top && cy < bottom && e.contains(document.elementFromPoint(r.left + r.width / 2, cy));
      } finally {
        pane.scrollTo({top:saved, behavior:'instant'});
      }
    }
    return false;
  }
  boxes.forEach(({e, r})=>{
    const x = r.left + r.width / 2, y = r.top + r.height / 2;
    if(x < 0 || y < 0 || x > W || y > H) return;
    const t = document.elementFromPoint(x, y);
    if(t && t !== e && !e.contains(t) && !t.contains(e) && !fixedOf(t) && ctl(t) && ctl(t) !== e && !reachableAfterScroll(e, y))
      out.push({c:3, el:sig(e), w:'centre covered by ' + sig(t) + ' · "' + txt(e) + '"'});
  });
  // 6 · more than one dark primary button in one card / sheet
  const dark = e=>{ const c = getComputedStyle(e).backgroundColor.match(/\d+(\.\d+)?/g); if(!c) return false; const [r, g, b, a] = c.map(Number); return (a === undefined || a > 0.5) && (0.2126 * r + 0.7152 * g + 0.0722 * b) < 70; };
  const groups = new Map();
  leaf.filter(e=>e.tagName === 'BUTTON' && txt(e) && dark(e)).forEach(e=>{ const g = e.closest('.card, .ui-sheet, .core-sheet, [role=dialog], section, .overlay') || document.body; if(!groups.has(g)) groups.set(g, []); groups.get(g).push(e); });
  groups.forEach((l, g)=>{ if(l.length > 1) out.push({c:6, el:sig(g), w:l.length + ' dark buttons: ' + l.map(txt).slice(0, 3).join(' / ')}); });
  // 7 · label column: a label cell (.k / .lab / .lbl / dt) wider than 38% of its row with the value squeezed beside it
  root.querySelectorAll('.k, .lab, .lbl, dt').forEach(e=>{
    if(!vis(e) || !scope(e)) return; const p = e.parentElement; if(!p) return; const pr = p.getBoundingClientRect(), r = e.getBoundingClientRect(); if(pr.width < 200) return;
    const sib = [...p.children].filter(x=>x !== e && vis(x)); if(!sib.length) return;
    const lines = Math.round(r.height / (parseFloat(getComputedStyle(e).lineHeight) || 16));
    const side = sib.some(x=>{ const q = x.getBoundingClientRect(); return q.left >= r.right - 1 && q.top < r.bottom && q.bottom > r.top; });
    if(side && r.width > pr.width * 0.38 && p.getBoundingClientRect().height > r.height * 1.8 && lines <= 1) out.push({c:7, el:sig(e), w:'label cell ' + Math.round(r.width) + 'px of ' + Math.round(pr.width) + ' with squeezed content · "' + txt(e) + '"'});
  });
  // 8 · chips wrapped onto several rows instead of one scroll row
  root.querySelectorAll('[class*=chip], [class*=seg], [role=group], .lr-seg').forEach(e=>{
    if(!vis(e) || !scope(e)) return; const k = [...e.children].filter(vis); if(k.length < 3) return;
    const c = getComputedStyle(e); if(/(auto|scroll)/.test(c.overflowX)) return;
    const tops = new Set(k.map(x=>Math.round(x.getBoundingClientRect().top / 4))); if(tops.size > 1 && k.every(x=>x.getBoundingClientRect().height < 60)) out.push({c:8, el:sig(e), w:k.length + ' controls wrap onto ' + tops.size + ' rows · "' + txt(k[0]) + '…"'});
  });
  return out;
}"""

# JS: sheets / drawers — the ✕ must be inside the viewport, below the safe area, also after scrolling the sheet; the page behind must not jump
SHEET_JS = r"""(safeTop)=>{
  const out = [], W = innerWidth, H = innerHeight;
  const vis = e => { const r = e.getBoundingClientRect(); return r.width > 0 && r.height > 0 && getComputedStyle(e).visibility !== 'hidden'; };
  const layers = [...document.querySelectorAll('.overlay.show, .ui-sheet-backdrop, .core-sheet, [role=dialog], .bd-drawer.show, [data-lr5-sheet]')].filter(vis);
  layers.forEach(L=>{
    const sig = (L.id ? '#' + L.id : '') + '.' + String(L.className).trim().split(/\s+/).slice(0, 2).join('.');
    const x = [...L.querySelectorAll('button, a, [role=button]')].find(b=>vis(b) && (/^[✕×xX]$/.test((b.innerText || '').trim()) || /close/i.test(b.getAttribute('aria-label') || '') || /(^|\s)(x|close|cx|lr5-x|ui-x)(\s|$)/.test(String(b.className))));
    if(!x){ return; }
    const r0 = x.getBoundingClientRect();
    const scrollY0 = window.scrollY;
    const sc = [...L.querySelectorAll('*')].concat([L]).filter(n=>n.scrollHeight > n.clientHeight + 20 && /(auto|scroll)/.test(getComputedStyle(n).overflowY)).sort((a, b)=>b.scrollHeight - a.scrollHeight)[0];
    if(sc) sc.scrollTop = sc.scrollHeight;
    const r1 = x.getBoundingClientRect();
    [['at open', r0], ['after scrolling the sheet', r1]].forEach(([when, r])=>{
      if(r.top < safeTop - 1) out.push({c:5, el:sig, w:'✕ ' + when + ' sits at y=' + Math.round(r.top) + ' (< safe area ' + safeTop + ')'});
      else if(r.bottom > H + 1 || r.right > W + 1 || r.left < -1) out.push({c:5, el:sig, w:'✕ ' + when + ' is outside the viewport (' + Math.round(r.left) + ',' + Math.round(r.top) + ')'});
    });
    if(sc) sc.scrollTop = 0;
    if(Math.abs(window.scrollY - scrollY0) > 1) out.push({c:5, el:sig, w:'the page behind jumps when the sheet scrolls (' + scrollY0 + ' → ' + window.scrollY + ')'});
  });
  return out;
}"""

LONG_FIXTURE_JS = r"""([th, tk])=>{
  try{ const a = acctList[0]; if(a) a.name = a.name + ' · ' + th.slice(0, 40); }catch(e){}
  try{
    const col = wlCol();
    for(let i = 0; i < 9; i++){ const t = (tk + i).slice(0, 12); col.doc(t).set({ticker:t, market:'US', port:'core', note:th, added_at:'2026-10-01T00:00:00Z'}); }
  }catch(e){}
  try{ (state.trades || []).forEach(t=>{ t.note = th; t.thesis = t.thesis || null; }); }catch(e){}
  try{ re1Cache = {}; }catch(e){}
}"""


def views():
    """(name, setup-js, kind) — every tab / sub-tab / sheet the THAI journey and the crawl know about."""
    v = [(nm, js_, "view") for nm, js_ in R.THAI_SCREENS if "drawer" not in nm.lower() or True]
    v += [("overlay " + oid, "(id)=>{ const o=document.getElementById(id); if(o) o.classList.add('show'); }", "overlay:" + oid) for oid in R.THAI_OVERLAYS]
    return v


def _safe_area(page):
    # simulated notch: the page is laid out below a 47px status-bar band, sheets/fixed bars must respect it
    page.add_style_tag(content="html{--iph1-safe:%dpx} body::before{content:'';position:fixed;left:0;right:0;top:0;height:%dpx;background:#000;z-index:2147483647;pointer-events:none}" % (SAFE_TOP, SAFE_TOP))


def audit(pw, only=None, long_text=True):
    found = []
    for (w, h) in VIEWPORTS:
        b, page, ce, pe = R.crawl_seed(pw, w) if False else _seed(pw, w, h)
        page.set_default_timeout(5000)
        try:
            if long_text:
                js(page, LONG_FIXTURE_JS, [LONG_TH, LONG_TICKER]); page.wait_for_timeout(300)
            if w <= 600: _safe_area(page)
            for nm, setup, kind in views():
                if only and not re.search(only, nm): continue
                js(page, R.RESET)
                try:
                    if kind.startswith("overlay:"): js(page, setup, kind.split(":", 1)[1])
                    else: js(page, setup)
                except Exception:
                    continue
                page.wait_for_timeout(700)
                for f in (js(page, AUDIT_JS, SAFE_TOP) or []) + (js(page, SHEET_JS, SAFE_TOP) or []):
                    if w > 600 and f["c"] not in DESKTOP_CHECKS: continue
                    found.append({"view": nm, "w": w, "check": f["c"], "el": f["el"], "what": f["w"], "sig": "%s|%d|%s" % (nm, f["c"], re.sub(r"\d+", "#", f["el"]))})
        finally:
            b.close()
        # the Watch tab needs the Watch fixture (Fact Sheets · thesis · Screen source) — same views the THAI journey checks
        import hw1_common as HW
        for (w2, h2) in [(w, h)]:
            b, page, pe2 = HW.open_hw(pw, w2, h2); page.set_default_timeout(5000)
            try:
                if long_text: js(page, LONG_FIXTURE_JS, [LONG_TH, LONG_TICKER]); page.wait_for_timeout(300)
                if w2 <= 600: _safe_area(page)
                for nm, setup in R.THAI_WATCH:
                    if only and not re.search(only, nm): continue
                    js(page, R.RESET)
                    try: js(page, setup)
                    except Exception: continue
                    page.wait_for_timeout(800)
                    for f in (js(page, AUDIT_JS, SAFE_TOP) or []) + (js(page, SHEET_JS, SAFE_TOP) or []):
                        if w2 > 600 and f["c"] not in DESKTOP_CHECKS: continue
                        found.append({"view": nm, "w": w2, "check": f["c"], "el": f["el"], "what": f["w"], "sig": ""})
            finally:
                b.close()
    # same finding on the two viewports counts once (keep the first)
    seen, out = set(), []
    for f in found:
        k = (f["view"], f["check"], f["el"], re.sub(r"\d+", "#", f["what"]))
        if k in seen: continue
        seen.add(k); out.append(f)
    return out


def _seed(pw, w, h):
    import run_tests_lrf as LF
    from re1d_common import launch
    b, page, ce, pe = launch(pw, w, h, c=LF.cards_today())
    LF.today(page)
    js(page, "()=>satWeekPickWrite(wpWeekKey(), ['XAUUSD','BTCUSD','S50','BRENT'])")
    js(page, "()=>{ const s = tdSettings(); s.products = Object.assign({}, s.products || {}, {BRENT:{sys:'lot', perPoint:100, lotStep:0.01, minLot:0.01, cur:'USD'}}); }")
    js(page, "()=>{ window.prompt = (m, d)=>String(d); ['main','fam'].forEach(a=>{ const st = ps1Settings(a); st.psRisk = Object.assign({}, st.psRisk || {}, {minStop:{XAUUSD:0.3, BTCUSD:0.5, S50:0.3, BRENT:0.3}}); }); re1Cache = {}; }")
    import hf5_common as H
    H.mk(page, "x1", "XAUUSD", "Short"); H.place(page, "x1"); H.fill(page, "x1")
    H.mk(page, "b1", "BTCUSD", "Short")
    js(page, R.INSTALL); page.wait_for_timeout(300)
    return b, page, ce, pe


PROPOSED_FILE = os.path.join(HERE, "iph1_proposed.json")


def norm(f):
    return "%d|%s|%s" % (f["check"], f["view"], re.sub(r"\d+", "#", f["el"]))


def totals(found):
    return {c: len([f for f in found if f["check"] == c]) for c in CHECK_NAMES}


def write_report(found, before=None):
    os.makedirs(REPORTS, exist_ok=True)
    now = totals(found); bt = before or {}
    bsig = {(f["view"], f["check"], f["el"], re.sub(r"\d+", "#", f["what"])) for f in (bt.get("findings") or [])}
    nsig = {(f["view"], f["check"], f["el"], re.sub(r"\d+", "#", f["what"])) for f in found}
    rows = []
    for f in sorted(found + [x for x in (bt.get("findings") or []) if (x["view"], x["check"], x["el"], re.sub(r"\d+", "#", x["what"])) not in nsig], key=lambda x: (x["check"] not in MECHANICAL, x["check"], x["view"])):
        k = (f["view"], f["check"], f["el"], re.sub(r"\d+", "#", f["what"]))
        status = "fixed" if (bsig and k not in nsig) else ("proposed — needs a layout / design decision" if f["check"] not in MECHANICAL else ("proposed — no mechanical fix" if bsig else "open"))
        rows.append((f, status))
    lines = ["# IPH1 — iPhone audit (390×844 · 375×667, safe area 47 px)", "",
             "Tool: `python3 tests/iph1_audit.py` (permanent). Checks 1–5 are fixed mechanically; 6–8 and anything needing a layout decision are **proposed** (for VS1). Same finding on both viewports counts once.", "",
             "| # | check | before | after |", "|---|---|---|---|"]
    for c, n in CHECK_NAMES.items():
        lines.append("| %d | %s | %s | %d |" % (c, n, (bt.get("totals", {}).get(str(c), "—") if bt else "—"), now[c]))
    lines += ["", "| view | # | element | what | fix applied / proposed |", "|---|---|---|---|---|"]
    for f, st in rows[:60]:
        lines.append("| %s | %d | `%s` | %s | %s |" % (f["view"], f["check"], f["el"].replace("|", "/")[:60], f["what"].replace("|", "/")[:90], st))
    if len(rows) > 60: lines.append("| … | | | %d more (see `IPH1-audit-before.json`) | |" % (len(rows) - 60))
    open(os.path.join(REPORTS, "IPH1-audit.md"), "w").write("\n".join(lines[:80 + 12]) + "\n")


if __name__ == "__main__":
    only = os.environ.get("IPH1_ONLY")
    with sync_playwright() as pw:
        found = audit(pw, only)
    t = totals(found)
    print("IPH1 audit:", " · ".join("%d %s" % (t[c], CHECK_NAMES[c]) for c in CHECK_NAMES), "· total", len(found))
    if os.environ.get("IPH1_VERBOSE"):
        for f in sorted(found, key=lambda x: (x["check"], x["view"]))[:200]: print("  #%d [%s] %s — %s" % (f["check"], f["view"], f["el"], f["what"]))
    if os.environ.get("IPH1_PROPOSE"):
        why = {1: "text would need a layout change to show fully", 2: "element would need a layout change to fit", 3: "two controls share the same pixels or their 44 px areas would collide with a neighbour — needs a layout decision (VS1)", 4: "no room for a 44 px area without moving a neighbour (dense row / header sync dot) — needs a layout decision (VS1)", 5: "sheet header change — needs a design decision (VS1)"}
        prop = {}
        for f in found:
            if f["check"] in MECHANICAL: prop[norm(f)] = why[f["check"]]
        json.dump(prop, open(PROPOSED_FILE, "w"), indent=1, ensure_ascii=False, sort_keys=True)
    if os.environ.get("IPH1_DUMP"): json.dump(found, open(os.environ["IPH1_DUMP"], "w"), indent=1, ensure_ascii=False)
    bp = os.path.join(REPORTS, "IPH1-audit-before.json")
    if os.environ.get("IPH1_BASELINE"):
        os.makedirs(REPORTS, exist_ok=True); json.dump({"totals": {str(k): v for k, v in t.items()}, "findings": found}, open(bp, "w"), indent=1, ensure_ascii=False)
    if os.environ.get("IPH1_WRITE"):
        write_report(found, json.load(open(bp)) if os.path.exists(bp) else None)
