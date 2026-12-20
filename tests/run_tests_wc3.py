#!/usr/bin/env python3
"""WC3 — Watch › Momentum earnings warning (docs/briefs/WC3-brief.md · docs/mockups/wc3-mockup.html).
A  list (1440): pill at the start of NEXT CHECK, pill alone (no date next to it) · holding amber · not held blue · day 0 'earnings today' · 18 d / no date / past date → nothing
B  panel strip: holding '⚠ Earnings 5 d · <day> · check stop' (amber) · not held 'Earnings 5 d · <day> · gap risk' (blue) · one line · header meta count (only when > 0)
C  1440 + 390: no overflow, no '…', one dark button per area unchanged · Compounder untouched
D  390: pill at the right end of line 1 · sheet strip (wrap allowed, never '…')
Screenshots: tests/screenshots/wc3-{list-1440,panel-1440,list-390,sheet-390}.png (also docs/screenshots/)
Run: python3 tests/run_tests_wc3.py"""
from watch_restore import restore_watch
import sys, os, re
from playwright.sync_api import sync_playwright
import lr5_common as L
from re1d_common import js, check, results

HERE = os.path.dirname(os.path.abspath(__file__))
SHD = [os.path.join(HERE, "screenshots"), os.path.join(HERE, "..", "docs", "screenshots")]
TX = "(q)=>{ const e=document.querySelector(q); return e ? e.innerText.replace(/\\s+/g,' ').trim() : null; }"


def shot(page, name):
    js(page, "()=>{ if(!document.getElementById('wc3shot')){ const s=document.createElement('style'); s.id='wc3shot'; s.textContent='@media (max-width:600px){#tabsMain{display:none!important}}'; document.head.appendChild(s); } }")
    page.wait_for_timeout(250)
    for d in SHD:
        os.makedirs(d, exist_ok=True); page.screenshot(path=os.path.join(d, "wc3-" + name + ".png"))


def day_plus(page, n):
    return js(page, "(n)=>new Date(lr5Utc(thaiToday()) + n*86400000).toISOString().slice(0,10)", n)


def earn(page, rows):
    js(page, "(rows)=>{ rs2.rows = Object.keys(rows).map(t=>({t, nx: rows[t]})); rs2.state = 'ok'; rs2.at = Date.now(); renderWatchlist(); }", rows)
    page.wait_for_timeout(350)


def sel(page, sym):
    js(page, "(s)=>{ wlSel=s; renderWatchlist(); }", sym); page.wait_for_timeout(350)


PILL = "(s)=>{ const r=document.querySelector('[data-sym='+s+']'); const e=r&&r.querySelector('.c-nx [data-wc3-pill]'); return e ? [e.innerText.trim(), e.className, getComputedStyle(e).color, getComputedStyle(e).backgroundColor] : null; }"
NXT = "(s)=>{ const e=document.querySelector('[data-sym='+s+'] .c-nx'); return e ? e.innerText.replace(/\\s+/g,' ').trim() : null; }"
STRIP = "()=>{ const e=document.querySelector('[data-lr5-det] [data-wc3-ew]'); if(!e) return null; const r=e.getBoundingClientRect(); const lh=parseFloat(getComputedStyle(e).lineHeight); const dh=document.querySelector('[data-lr5-det] .lr5-dh').getBoundingClientRect(); return {t:e.innerText.replace(/\\s+/g,' ').trim(), c:getComputedStyle(e).color, oneLine:r.height < lh*1.6+20 && !/…/.test(e.innerText), sw:e.scrollWidth<=e.clientWidth+1, below:r.top >= dh.bottom-1}; }"


def run(pw, w):
    tag = "[%d]" % w
    ph = w < 600
    b, page, pe = L.open_watch(pw, w, 900 if w > 600 else 844)
    restore_watch(page, 'stockTable')
    try:
        js(page, "()=>{ switchTab('watch'); wlSetView('wl'); wl1TrkSet('winner'); rs2.rows = []; rs2.state = 'ok'; rs2.at = Date.now(); renderWatchlist(); }"); page.wait_for_timeout(500)
        d5, d9, d0, d18, dm1 = (day_plus(page, n) for n in (5, 9, 0, 18, -1))
        day5 = js(page, "(d)=>wc2Day(d)", d5)
        day9 = js(page, "(d)=>wc2Day(d)", d9)
        # AAPL = holding · AVGO = planned · AMD / PLTR = watching · GE = watching with a next-check date
        earn(page, {"AAPL": d5, "AVGO": d9, "AMD": d0, "PLTR": d18})
        if not ph:
            a, v, z, n18 = (js(page, PILL, s) for s in ("AAPL", "AVGO", "AMD", "PLTR"))
            check(f"{tag} A holding 5 d → amber filled pill 'earnings 5 d' at the start of NEXT CHECK", a and a[0] == "earnings 5 d" and "pa" in a[1].split() and a[2] == "rgb(154, 91, 0)" and a[3] != "rgba(0, 0, 0, 0)", a)
            check(f"{tag} A planned (not held) 9 d → blue pill 'earnings 9 d'", v and v[0] == "earnings 9 d" and "pb" in v[1].split() and v[2] == "rgb(37, 87, 184)", v)
            check(f"{tag} A day 0 → 'earnings today'", z and z[0] == "earnings today", z)
            check(f"{tag} A 18 d → no pill, plain date kept", n18 is None and js(page, NXT, "PLTR") == "—", [n18, js(page, NXT, "PLTR")])
            earn(page, {"AAPL": d5, "GE": d9}); 
            check(f"{tag} A pill shows ALONE in NEXT CHECK (the next-check date is not repeated next to it)", js(page, NXT, "GE") == "earnings 9 d", js(page, NXT, "GE"))
            earn(page, {"GE": dm1, "AAPL": d5})
            check(f"{tag} A past date → nothing (date only)", js(page, PILL, "GE") is None and re.fullmatch(r"\d{1,2} [A-Z][a-z]{2}", js(page, NXT, "GE") or "") is not None, [js(page, PILL, "GE"), js(page, NXT, "GE")])
            check(f"{tag} A no date → nothing", js(page, PILL, "AMD") is None and js(page, PILL, "AVGO") is None)
            earn(page, {"AAPL": day_plus(page, 14), "AMD": day_plus(page, 15)})
            check(f"{tag} A EARN_WARN_DAYS = 14: 14 d shows, 15 d does not", js(page, PILL, "AAPL") is not None and js(page, PILL, "AMD") is None)
            earn(page, {"AAPL": d5, "AVGO": d9, "AMD": d0, "PLTR": d18})
            # header meta
            sm = js(page, TX, "[data-wl1-sum]")
            check(f"{tag} A header meta: '1 earnings within 14 d with a position' (amber) — only the holding one counts", "1 earnings within 14 d with a position" in sm and js(page, "()=>getComputedStyle(document.querySelector('[data-wc3-sum]')).color") == "rgb(154, 91, 0)", sm)
            earn(page, {"AVGO": d9, "AMD": d0})
            check(f"{tag} A header meta hidden when no holding has earnings ≤ 14 d", js(page, "()=>!document.querySelector('[data-wc3-sum]')"), js(page, TX, "[data-wl1-sum]"))
            earn(page, {"AAPL": d5, "AVGO": d9, "AMD": d0, "PLTR": d18})
            # overflow / no dots / headers / one dark button
            m = js(page, """()=>{ const d=document.documentElement; const bad=[]; document.querySelectorAll('.lr5-tbl .lr5r, .lr5-tbl .lr5r *').forEach(e=>{ if(e.closest('.lr5-arch') || e.matches('.l1,.lr5-fs,.lr5-rm,.c-rm,.c-end')) return; const cs=getComputedStyle(e); if(cs.display==='inline'||cs.display==='contents') return; if(e.scrollWidth>e.clientWidth+1) bad.push([e.className, (e.innerText||'').slice(0,20), e.scrollWidth, e.clientWidth]); });
              const th=[...document.querySelectorAll('.lr5-th .lbl, .lr5-th span')].some(x=>x.getBoundingClientRect().height>24 && x.children.length===0);
              const dots=[...document.querySelectorAll('.lr5-tbl .lr5r')].some(r=>/…|\\.\\.\\./.test(r.innerText));
              const tb=document.querySelector('.topbar'), tbb=tb?tb.getBoundingClientRect().bottom:0;
              const dark=[...document.querySelectorAll('button')].filter(x=>{ const r=x.getBoundingClientRect(); return r.width>0&&r.height>0&&r.top>=tbb-1&&getComputedStyle(x).backgroundColor==='rgb(20, 22, 26)'; }).map(x=>x.innerText.trim());
              const nx=[...document.querySelectorAll('.lr5-tbl .wl1-row .c-nx')].map(e=>e.scrollWidth<=e.clientWidth+1);
              return {bad:bad.slice(0,5), dots, ow:d.scrollWidth<=innerWidth+1, dark, nx, th}; }""")
            check(f"{tag} C list: no clipped cell · no '…' · no horizontal overflow · NEXT CHECK cells fit", not m["bad"] and not m["dots"] and m["ow"] and all(m["nx"]), m)
            check(f"{tag} C one dark button under the top bar (unchanged: one primary per area)", len(m["dark"]) <= 1, m["dark"])
            sel(page, "AAPL"); shot(page, "list-1440")
            # B · panel strip
            s1 = js(page, STRIP)
            check(f"{tag} B holding strip: amber '⚠ Earnings 5 d · {day5} · check stop' · one line · under the header", s1 and s1["t"] == f"⚠ Earnings 5 d · {day5} · check stop" and s1["c"] == "rgb(154, 91, 0)" and s1["oneLine"] and s1["sw"] and s1["below"], s1)
            shot(page, "panel-1440")
            sel(page, "AVGO"); s2 = js(page, STRIP)
            check(f"{tag} B not-held strip: blue 'Earnings 9 d · {day9} · gap risk' · one line", s2 and s2["t"] == f"Earnings 9 d · {day9} · gap risk" and s2["c"] == "rgb(37, 87, 184)" and s2["oneLine"] and s2["sw"], s2)
            sel(page, "AMD"); s3 = js(page, STRIP)
            check(f"{tag} B day 0 → 'Earnings today' · one line", s3 and s3["t"].startswith("Earnings today ·") and s3["oneLine"], s3)
            sel(page, "PLTR")
            check(f"{tag} B 18 d → no strip", js(page, STRIP) is None)
            earn(page, {"GE": dm1}); sel(page, "GE")
            check(f"{tag} B past date → no strip", js(page, STRIP) is None)
            earn(page, {"AAPL": d5}); sel(page, "AAPL")
            dk = js(page, "()=>[...document.querySelectorAll('[data-lr5-det] button')].filter(b=>getComputedStyle(b).backgroundColor==='rgb(20, 22, 26)').map(b=>b.innerText.trim())")
            check(f"{tag} B panel keeps at most one dark button (unchanged), no new button", len(dk) <= 1 and js(page, "()=>!document.querySelector('[data-lr5-det] [data-wc3-ew] button')"), dk)
            # Compounder untouched
            js(page, "()=>{ wl1TrkSet('ladder'); renderWatchlist(); }"); page.wait_for_timeout(300)
            check(f"{tag} C Compounder list shows no WC3 pill / strip", js(page, "()=>!document.querySelector('[data-wc3-pill],[data-wc3-sum],[data-wc3-ew]')"))
        else:
            pg = js(page, "()=>({sx:document.documentElement.scrollWidth<=innerWidth+1, dots:/…|\\.\\.\\./.test(document.querySelector('[data-lr5]').innerText)})")
            check(f"{tag} C no horizontal overflow · no '…' on the page", pg["sx"] and not pg["dots"], pg)
            ln = js(page, """()=>{ const o={}; document.querySelectorAll('.lr5-tbl .wl1-row').forEach(r=>{ const p=r.querySelector('.lr5-id>[data-wc3-pill]'), id=r.querySelector('.lr5-id').getBoundingClientRect(), st=r.querySelector('.lr5-id .st').getBoundingClientRect(); o[r.dataset.sym]={pill:p?p.innerText.trim():null, cls:p?p.className:'', right:p?id.right-p.getBoundingClientRect().right:null, sameLine:p?Math.abs(p.getBoundingClientRect().top-st.top)<14:null, afterStatus:p?p.getBoundingClientRect().left>=st.right-1:null, stTxt:r.querySelector('.lr5-id .st').innerText.trim()}; }); return o; }""")
            check(f"{tag} D holding 5 d → amber pill 'earnings 5 d' at the right end of line 1, status untouched", ln["AAPL"]["pill"] == "earnings 5 d" and "pa" in ln["AAPL"]["cls"].split() and ln["AAPL"]["sameLine"] and ln["AAPL"]["afterStatus"] and ln["AAPL"]["right"] < 12 and ln["AAPL"]["stTxt"] == "Holding", ln["AAPL"])
            check(f"{tag} D not held 9 d → blue pill · day 0 → 'earn today' (phone short form, as WC2) · 18 d → none", ln["AVGO"]["pill"] == "earnings 9 d" and "pb" in ln["AVGO"]["cls"].split() and ln["AMD"]["pill"] == "earn today" and ln["PLTR"]["pill"] is None, [ln["AVGO"], ln["AMD"], ln["PLTR"]])
            tt = js(page, """()=>{ const bad=[]; document.querySelectorAll('.lr5-tbl .wl1-row button').forEach(e=>{ const r=e.getBoundingClientRect(); if(r.width===0||r.height===0||e.classList.contains('lr5-fs')) return; if(r.width<43.5||r.height<43.5) bad.push([e.className,(e.innerText||'').slice(0,14),Math.round(r.width),Math.round(r.height)]); }); return bad.slice(0,6); }""")
            check(f"{tag} D tap targets ≥ 44px unchanged", not tt, tt)
            shot(page, "list-390")
            page.click("[data-sym=AAPL] .lr5-id .c-stock"); page.wait_for_timeout(700)
            sh = js(page, """()=>{ const p=document.querySelector('[data-lr5-det]'); const e=p.querySelector('[data-wc3-ew]'); const dark=[...p.querySelectorAll('button')].filter(b=>getComputedStyle(b).backgroundColor==='rgb(20, 22, 26)').map(b=>b.innerText.trim()); return {strip:e?e.innerText.replace(/\\s+/g,' ').trim():null, dots:/…/.test(p.innerText), dark, sx:document.documentElement.scrollWidth<=innerWidth+1, sw:e?e.scrollWidth<=e.clientWidth+1:false}; }""")
            check(f"{tag} D sheet strip: '⚠ Earnings 5 d · … · check stop' (wrap allowed, never '…') · one dark button", sh["strip"] and sh["strip"].startswith("⚠ Earnings 5 d ·") and sh["strip"].endswith("· check stop") and not sh["dots"] and sh["sx"] and sh["sw"] and len(sh["dark"]) <= 1, sh)
            shot(page, "sheet-390")
            page.click("[data-lr5-det] [data-lr5-close]"); page.wait_for_timeout(400)
        check(f"{tag} no console errors", not pe, pe[:3] if pe else "")
    finally:
        b.close()


if __name__ == "__main__":
    with sync_playwright() as pw:
        for w in (1440, 390):
            try: run(pw, w)
            except Exception as ex:
                import traceback; traceback.print_exc(); check(f"[{w}] suite crashed: {ex}", False)
    bad = [r for r in results if not r[1]]
    print("\nWC3: %d checks · %d fail" % (len(results), len(bad)))
    sys.exit(1 if bad else 0)
