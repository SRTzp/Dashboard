#!/usr/bin/env python3
"""QA3-F1 — Watch + Homework layout checks (standalone; NOT in run_regression.sh until the fix lands).
Fixture: hw1_common.open_hw (the Watch / Homework fixture).  Viewports: 375x667, 390x844, 1280x800, 1440x900.

  W1  Ideas chip strip: after scrolling it to the end, "Ready" and "Import JSON" are each hit at their own centre,
      and their hit boxes (incl. ::after 44-px boxes) do not overlap                         (375, 390)
  W2  Focus star ☆: hit box >= 44x44, centre hits the star, and it does NOT cover the centre of the status pill
      next to it                                                                                    (375, 390)
  W3  Desktop list header: "Sector vs SPY" is not clipped (scrollWidth <= clientWidth) and keeps >= 8 px to "RS · high"
                                                                                                    (1280, 1440)
  H1  Desktop Homework footer: "Copy for AI challenge ›" and "Edit chips" are vertically centred on the Save buttons
      (|centre diff| <= 2 px) and none of the four overlap                                         (1280, 1440)
Run: python3 tests/run_tests_qa3f1.py   (exit 1 if any check fails)."""
from watch_restore import restore_watch
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from playwright.sync_api import sync_playwright
import hw1_common as HW
from e2e1_common import js

RES = []
def ok(name, cond, detail=""):
    RES.append((name, bool(cond), detail)); print(("PASS " if cond else "FAIL ") + name + (("  · " + str(detail)) if detail else ""))

HITBOX = r"""(e)=>{ const b=e.getBoundingClientRect(); const a=getComputedStyle(e,'::after'); let l=b.left,r=b.right,t=b.top,bo=b.bottom;
  if(a && a.content && a.content!=='none' && a.position==='absolute'){ const w=parseFloat(a.width)||0, h=parseFloat(a.height)||0; const cx=(b.left+b.right)/2, cy=(b.top+b.bottom)/2; l=Math.min(l,cx-w/2); r=Math.max(r,cx+w/2); t=Math.min(t,cy-h/2); bo=Math.max(bo,cy+h/2); }
  return {l,r,t,b:bo,w:r-l,h:bo-t}; }"""

def w1(page, w):
    js(page, "()=>{ switchTab('watch'); wlSetView('idea'); }"); page.wait_for_timeout(600)
    r = js(page, r"""(HB)=>{ const hb=eval(HB); const rd=[...document.querySelectorAll('.nt1-chip')].find(e=>/Ready/.test(e.innerText)); const im=document.querySelector('.lr5-imp'); if(!rd||!im) return null;
      let sc=rd.parentElement; while(sc && !(sc.scrollWidth>sc.clientWidth)) sc=sc.parentElement; if(sc) sc.scrollLeft=sc.scrollWidth;
      const c=e=>{const b=e.getBoundingClientRect(); const t=document.elementFromPoint(b.left+b.width/2,b.top+b.height/2); return t===e||e.contains(t);};
      const a=hb(rd), b=hb(im); return {ready:c(rd), imp:c(im), gap:Math.round((b.l-a.r)*10)/10}; }""", HITBOX)
    ok("W1 %d Ready / Import JSON each hit at their own centre" % w, r and r["ready"] and r["imp"], r)
    ok("W1 %d Ready / Import JSON hit boxes do not overlap" % w, r and r["gap"] >= 0, r)

def w2(page, w):
    js(page, "()=>{ switchTab('watch'); wl1Trk='winner'; wlSetView('wl'); }"); page.wait_for_timeout(600)
    r = js(page, r"""(HB)=>{ const hb=eval(HB); const s=document.querySelector('.lr5-fs'); if(!s) return null; s.scrollIntoView({block:'center'});
      const box=hb(s); const b=s.getBoundingClientRect(); const t=document.elementFromPoint(b.left+b.width/2,b.top+b.height/2);
      const pill=s.parentElement && [...s.parentElement.querySelectorAll('.st, .wl1-st, .pill, span')].find(p=>p!==s && p.getBoundingClientRect().right<=b.left+1 && p.getBoundingClientRect().width>20);
      let pillHit=null; if(pill){ const pb=pill.getBoundingClientRect(); const pt=document.elementFromPoint(pb.left+pb.width/2,pb.top+pb.height/2); pillHit= !(pt===s||s.contains(pt)); }
      return {w:Math.round(box.w),h:Math.round(box.h),centre:t===s||s.contains(t),pillCentreFree:pillHit}; }""", HITBOX)
    ok("W2 %d star hit box >= 44x44 and centre hits the star" % w, r and r["w"] >= 44 and r["h"] >= 44 and r["centre"], r)
    ok("W2 %d star hit box does not cover the status pill centre" % w, r and r["pillCentreFree"] is not False, r)

def w3(page, w):
    js(page, "()=>{ switchTab('watch'); wl1Trk='winner'; wlSetView('wl'); }"); page.wait_for_timeout(600)
    r = js(page, r"""()=>{ const L=[...document.querySelectorAll('span.lbl')]; const a=L.find(e=>/Sector vs SPY/i.test(e.textContent)), b=L.find(e=>/^RS · high/i.test(e.textContent.trim())); if(!a||!b) return null;
      const rng=document.createRange(); rng.selectNodeContents(a); const tw=rng.getBoundingClientRect().right;
      return {sw:a.scrollWidth,cw:a.clientWidth,gap:Math.round(b.getBoundingClientRect().left-tw)}; }""")
    ok("W3 %d 'Sector vs SPY' not clipped" % w, r and r["sw"] <= r["cw"], r)
    ok("W3 %d 'Sector vs SPY' keeps >= 8 px to 'RS · high'" % w, r and r["gap"] >= 8, r)

def h1(page, w):
    js(page, "()=>{ switchTab('watch'); wl1Trk='winner'; wlSetView('wl'); hwOpen('AAPL'); }"); page.wait_for_timeout(700)
    r = js(page, r"""()=>{ const f=t=>[...document.querySelectorAll('button')].find(e=>e.getBoundingClientRect().width>0 && new RegExp(t).test(e.innerText||''));
      const els=[f('^Save draft'),f('mark done'),f('Copy for AI'),f('^Edit chips')]; if(els.some(e=>!e)) return null; const B=els.map(e=>e.getBoundingClientRect());
      const cy=b=>(b.top+b.bottom)/2; let ov=false; for(let i=0;i<4;i++) for(let j=i+1;j<4;j++){ const a=B[i],b=B[j]; if(a.left<b.right-0.5&&b.left<a.right-0.5&&a.top<b.bottom-0.5&&b.top<a.bottom-0.5) ov=true; }
      return {dCopy:Math.round(Math.abs(cy(B[2])-cy(B[0]))*10)/10, dEdit:Math.round(Math.abs(cy(B[3])-cy(B[0]))*10)/10, overlap:ov}; }""")
    ok("H1 %d footer links centred on the Save buttons" % w, r and r["dCopy"] <= 2 and r["dEdit"] <= 2, r)
    ok("H1 %d footer controls do not overlap" % w, r and not r["overlap"], r)

def main():
    with sync_playwright() as pw:
        for (w, h) in [(375, 667), (390, 844), (1280, 800), (1440, 900)]:
            b, page, pe = HW.open_hw(pw, w, h); page.set_default_timeout(6000)
            restore_watch(page, 'stockTable', 'aiWorkbench')
            try:
                if w <= 600: w1(page, w); w2(page, w)
                else: w3(page, w); h1(page, w)
                ok("no page errors at %d" % w, not pe, pe[:3])
            finally:
                b.close()
    bad = [r for r in RES if not r[1]]
    print("SUMMARY QA3-F1: %d checks, %d failing" % (len(RES), len(bad)))
    sys.exit(1 if bad else 0)

if __name__ == "__main__":
    main()
