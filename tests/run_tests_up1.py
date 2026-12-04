#!/usr/bin/env python3
"""UP1 / UP1b — Display settings in the ⋯ menu · pop-ups use the chosen time, no hold-to-pause. phaseUP1
Run: python3 tests/run_tests_up1.py"""
import sys
from playwright.sync_api import sync_playwright
from re1d_common import js, check, results
import hf5_common as H


def run(pw, w):
    t = "[%d]" % w
    b, page, ce, pe = H.start(pw, w, 900 if w > 600 else 844)
    try:
        # ---------- header = + Plan · ⋯ only
        ids = js(page, "()=>[...document.querySelectorAll('.topbar .hbtns>button')].map(x=>x.id)")
        check(f"{t} header buttons = + Plan · ⋯ only", ids == ["hdrPlanBtn", "hdrMoreBtn"], ids)
        check(f"{t} no ⚙ Display or Transfer button left in the header", not js(page, "()=>!!document.getElementById('hdrPrefBtn') || [...document.querySelectorAll('.topbar .hbtns>button')].some(x=>/transfer/i.test(x.innerText + x.title))"))
        js(page, "()=>toggleMoreMenu({stopPropagation(){}, preventDefault(){}})"); page.wait_for_timeout(250)
        check(f"{t} ⋯ menu lists Display next to the other settings", js(page, "()=>{ const m = document.getElementById('mmDisplay'); return !!m && m.getClientRects().length > 0 && /Display/.test(m.innerText) && m.closest('#moreMenu') && [...document.querySelectorAll('#moreMenu .lrMi')].indexOf(m) > 0; }"))
        js(page, "()=>document.getElementById('mmDisplay').click()"); page.wait_for_timeout(300)
        check(f"{t} Display opens the sheet and closes the menu", js(page, "()=>document.getElementById('uiPrefOverlay').classList.contains('show') && !document.getElementById('moreMenu').classList.contains('show')"))
        js(page, "()=>uiPrefSet('pop', 15)")
        check(f"{t} choosing 15 s stores it (per device)", js(page, "()=>localStorage.getItem('dash.popSec') === '15' && uiPopSec() === 15 && uiPopMs(6000) === 15000 && uiPopMs(20000) === 20000"))
        check(f"{t} hint no longer promises hold-to-pause", not js(page, "()=>/hold/i.test(document.getElementById('uiPrefOverlay').innerText)"))
        js(page, "()=>{ uiPrefClose(); uiPrefSet('pop', 5); }")
        # ---------- uiPopArm: plain timer, no pointer listeners, fires at the chosen time
        r = js(page, """()=>new Promise(res=>{
          const el = document.createElement('div'); document.body.appendChild(el);
          const seen = []; const add = el.addEventListener.bind(el); el.addEventListener = (k, ...a)=>{ seen.push(k); return add(k, ...a); };
          let fired = 0; const id = uiPopArm(el, ()=>{ fired++; }, 400);
          el.dispatchEvent(new Event('pointerdown')); const t0 = Date.now();
          setTimeout(()=>{ const early = fired; setTimeout(()=>res({seen, early, fired, id: typeof id, props: Object.keys(el.__up1 || {}), dt: Date.now() - t0}), 450); }, 200);
        })""")
        check(f"{t} uiPopArm adds no pointer listeners and keeps no pause state", r["seen"] == [] and r["props"] == [], r)
        check(f"{t} pressing the pop-up does not pause it: fires once at the set time", r["early"] == 0 and r["fired"] == 1 and r["id"] == "number", r)
        r = js(page, """()=>new Promise(res=>{
          const el = document.createElement('div'); document.body.appendChild(el); let fired = 0;
          const id = uiPopArm(el, ()=>{ fired++; }, 300); clearTimeout(id);
          setTimeout(()=>res(fired), 500);
        })""")
        check(f"{t} a manual close clears the timer (clearTimeout on the returned id) → never fires", r == 0, r)
        r = js(page, """()=>new Promise(res=>{
          const el = document.createElement('div'); document.body.appendChild(el); let fired = 0;
          uiPopArm(el, ()=>{ fired++; }, 200); el.remove();
          setTimeout(()=>res(fired), 400);
        })""")
        check(f"{t} a pop-up that is already gone does nothing", r == 0, r)
        # ---------- a real pop-up: Undo clears its timer
        r = js(page, """()=>new Promise(res=>{
          const el = document.createElement('div'); el.id = 'up1Probe'; document.body.appendChild(el);
          let undone = 0, closed = 0; td5Undo = null;
          const f = nt1bUndo = ()=>{ undone++; };
          nt1bToastT = uiPopArm(el, ()=>{ closed++; }, 300);
          nt1bUndoDo();
          setTimeout(()=>res({undone, closed}), 500);
        })""")
        check(f"{t} Undo → runs the undo and the old auto-close timer is cleared", r["undone"] == 1 and r["closed"] == 0, r)
        # ---------- UP1c: 20 s -> every pop-up reads the saved value at show time (setTimeout delays recorded)
        js(page, "()=>{ uiPrefSet('pop', 20); }")
        r = js(page, """()=>{
          const rec = []; const st = window.setTimeout; window.setTimeout = (f, ms, ...a)=>{ rec.push(ms); return st(f, ms, ...a); };
          const out = {};
          const run = (k, fn)=>{ rec.length = 0; try{ fn(); }catch(e){ out[k] = 'ERR ' + e.message; return; } out[k] = rec.slice(); };
          run('td3', ()=>td3ToastShow('x', false)); run('td5', ()=>td5ToastShow('x')); run('tv1', ()=>tv1Toast(['x'])); run('cg', ()=>showGuideToast(['x']));
          run('sd', ()=>sdToast('x')); run('ux3', ()=>ux3Toast('x')); run('nt1', ()=>nt1Toast('x')); run('nt1b', ()=>nt1bToast('x')); run('rs2', ()=>rs2ToastShow('x'));
          run('ng1', ()=>ng1Show([{sym:'AAA', port:'core', reason:'r', label:'Open', fn:''}]));
          out.bar = (document.querySelector('.ng1-bar i') || {style:{}}).style.animationDuration;
          out.barCss = document.querySelector('.ng1-bar i') ? getComputedStyle(document.querySelector('.ng1-bar i')).animationDuration : null;
          try{ ng1Close(true); }catch(e){}
          window.setTimeout = st; return out;
        }""")
        for k in ("td3", "td5", "tv1", "cg", "sd", "ux3", "nt1", "nt1b", "rs2", "ng1"):
            v = r.get(k)
            check(f"{t} 20 s: {k} pop-up armed for >= 20000 ms", isinstance(v, list) and any(x >= 20000 for x in v), v)
        check(f"{t} 20 s: NG1 countdown bar animates 20 s", r["bar"] == "20000ms", r)
        js(page, "()=>{ uiPrefSet('pop', 5); }")
        # ---------- UP1c: text size steps Normal / +0.5 / +1 (+ migration of the old saved value)
        names = js(page, "()=>UP1_FS.map(x=>x[0]).join('|')")
        check(f"{t} text size steps = Normal | +0.5 | +1", names == "Normal|+0.5|+1", names)
        for old, want in (("1", 2), ("2", 2), (None, 0)):
            js(page, "(o)=>{ localStorage.removeItem('dash.fontStep2'); if(o === null) localStorage.removeItem('dash.fontStep'); else localStorage.setItem('dash.fontStep', o); }", old)
            got = js(page, "()=>uiFsStep()")
            check(f"{t} old saved step {old} -> step {want}", got == want, got)
        for i, z in ((0, 1), (1, 1.05), (2, 1.1)):
            js(page, "(i)=>uiPrefSet('fs', i)", i)
            m = js(page, "()=>document.querySelector('meta[name=viewport]').getAttribute('content')")
            ok = ("initial-scale=1.0" in m) if i == 0 else (f"initial-scale={z}" in m)
            check(f"{t} step {i} viewport = {m}", ok, m)
            ov = js(page, "()=>document.documentElement.scrollWidth > window.innerWidth + 1")
            check(f"{t} step {i} no sideways overflow", not ov)
        js(page, "()=>uiPrefSet('fs', 0)")
        check(f"{t} no page errors", not pe, pe[:3])
    finally:
        b.close()


def main():
    with sync_playwright() as pw:
        for w in (1440, 390): run(pw, w)
    bad = [r for r in results if not r[1]]
    print(f"SUMMARY up1: {len(results)} checks, {len(bad)} failing")
    for r in bad: print("FAIL", r[0])
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
