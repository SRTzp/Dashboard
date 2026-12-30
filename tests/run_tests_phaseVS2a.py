#!/usr/bin/env python3
"""VS2a — tap targets >= 44 x 44 px at 390 / 375, look unchanged (docs/briefs/VS2a-brief.md).
A  every control VS2a fixed (the :where(...) list in the `VS2a` CSS block of index.html) gets a real >= 44 x 44 hit box on the audited screens: (1) IPH1 check 4 no longer flags it,
   (2) no other control's centre lies inside the enlarged box (neighbours stay tappable — a tight pair stays 'proposed'), (3) points of the box outside the control and outside every other control land on the control (nothing hides it, it is not clipped)
B  the fixed rows are gone from tests/iph1_proposed.json and cannot come back (check 4 on them is an assert here)
C  the rest of check 4 is still only what iph1_proposed.json lists (run_tests_phaseIPH1 asserts that too)
The 'look unchanged' proof (0 differing pixels at 1440 and 390 on 92 screens) is a before / after PNG diff — see docs/reports/VS2a-summary.md.
Run: python3 tests/run_tests_phaseVS2a.py"""
import json, os, re, sys
from playwright.sync_api import sync_playwright
import iph1_audit as AU
import run_tests_e2e1 as R
import hw1_common as HW
from re1d_common import js, check, results, NOANIM

HERE = os.path.dirname(os.path.abspath(__file__))
INDEX = open(os.path.join(HERE, "..", "index.html"), encoding="utf-8").read()
BLOCK = INDEX[INDEX.index("/* VS2a"):]
FIXED = re.search(r":where\((.*?)\)\{position:relative\}", BLOCK, re.S).group(1).split(",")
FIXED_ROWS = re.compile("|".join([r"button#cpxSave", r"button\.ccBtn ‹ div\.ccFoot", r"bd-chk\[data-bd-checks\]", r"editplan-foot", r"summary ‹ details\.pc#-fold", r"summary ‹ details#cnDet",
                                  r"button\.go\[data-bd-update\]", r"button\.bd-cx", r"summary ‹ details\.lrDef", r"data-nt#-ctx-add", r"imp-cancel", r"data-idea-import-top"]))
IPH = "button, a[href], summary, [role=button], select, input:not([type=hidden]):not([type=checkbox]):not([type=radio]):not([type=range]), textarea, [onclick]"
PROBE = """([sels, iph])=>{ const all=[...document.body.querySelectorAll(iph)].map(x=>({x,r:x.getBoundingClientRect()})).filter(o=>o.r.width&&o.r.height); const out=[];
 sels.forEach(sel=>{ document.querySelectorAll(sel).forEach(e=>{ const r=e.getBoundingClientRect(); if(!(r.width&&r.height)) return; const cs=getComputedStyle(e); if(cs.visibility==='hidden'||cs.display==='none') return;
  const c=document.elementFromPoint(r.left+r.width/2, r.top+r.height/2); if(c!==e&&!e.contains(c)) return;   /* covered by a sheet / overlay: not on screen */
  const a=getComputedStyle(e,'::after'), aw=parseFloat(a.width), ah=parseFloat(a.height), box=a.content!=='none'&&a.position==='absolute'&&aw>=43.5&&ah>=43.5;
  const W=Math.max(r.width,44),H=Math.max(r.height,44),L=r.left+r.width/2-W/2,R2=L+W,T=r.top+r.height/2-H/2,B=T+H;
  const clash=all.filter(o=>{ if(o.x===e||o.x.contains(e)||e.contains(o.x)) return false; const cx=o.r.left+o.r.width/2,cy=o.r.top+o.r.height/2; if(!(cx>L&&cx<R2&&cy>T&&cy<B)) return false; const t=document.elementFromPoint(cx,cy); return !t||o.x===t||o.x.contains(t); }).length;
  let bad=0; [[r.left+r.width/2,T+2],[r.left+r.width/2,B-2],[L+2,r.top+r.height/2],[R2-2,r.top+r.height/2]].forEach(([x,y])=>{ if(x<0||y<0||x>innerWidth||y>innerHeight) return; if(x>=r.left&&x<=r.right&&y>=r.top&&y<=r.bottom) return;
    if(all.some(o=>o.x!==e&&!o.x.contains(e)&&!e.contains(o.x)&&x>=o.r.left&&x<=o.r.right&&y>=o.r.top&&y<=o.r.bottom)) return; const t=document.elementFromPoint(x,y); if(!(t===e||(t&&e.contains(t)))) bad++; });
  out.push({sel, box: box || (r.width>=43.5&&r.height>=43.5), clash, bad, txt:(e.innerText||e.getAttribute('aria-label')||'').slice(0,20)}); }); }); return out; }"""


REVIEW_TARGETS = {
    ".review .tradeRoutes button": 3,
    ".review .rActions button[data-bd-update]": 1,
    ".review .rActions button, .review .tradeRoutes button": 4,
    ".review > details > summary": 1,
    ".review details.pc2-fold > summary": 2,
}


def probe(pw):
    rows = []
    for (w, h) in ((390, 844), (375, 667)):
        b, page, ce, pe = AU._seed(pw, w, h); page.set_default_timeout(5000); page.add_style_tag(content=NOANIM)
        try:
            js(page, "()=>v491Parking.set('plan.formulaDetails')")
            for nm, setup, kind in AU.views():
                js(page, R.RESET)
                try:
                    if kind.startswith("overlay:"): js(page, setup, kind.split(":", 1)[1])
                    else: js(page, setup)
                except Exception: continue
                page.wait_for_timeout(450)
                for o in js(page, PROBE, [FIXED, IPH]) or []: o.update(view=nm, w=w); rows.append(o)
                if nm == "Manage drawer":
                    # The Today review has its own action bar. Check it before expanding
                    # details, then exercise the existing folded controls inside it.
                    review = page.locator("#bdDr .review")
                    review.wait_for(state="visible")
                    for sel in REVIEW_TARGETS:
                        if "pc2-fold" in sel:
                            review.locator(":scope > details > summary").click()
                        controls = page.locator(sel)
                        for i in range(controls.count()):
                            control = controls.nth(i)
                            if not control.is_visible(): continue
                            control.evaluate("el=>{el.scrollIntoView({block:'center',behavior:'instant'});el.dataset.vsReview='1'}")
                            try:
                                for item in js(page, PROBE, [["[data-vs-review]"], IPH]):
                                    item.update(sel=sel, view=nm, w=w)
                                    rows.append(item)
                            finally:
                                control.evaluate("el=>delete el.dataset.vsReview")

        finally:
            b.close()
        b, page, pe2 = HW.open_hw(pw, w, h); page.set_default_timeout(5000); page.add_style_tag(content=NOANIM)
        try:
            for nm, setup in R.THAI_WATCH:
                js(page, R.RESET)
                try: js(page, setup)
                except Exception: continue
                page.wait_for_timeout(500)
                for o in js(page, PROBE, [FIXED, IPH]) or []: o.update(view=nm, w=w); rows.append(o)
        finally:
            b.close()
    return rows


DO_NOW = ".v491-today .td6c-dl[data-td6c-doact]"
RISK_LINK = ".v491-today .v491-risk-link"


def today_probe(pw):
    # Default V4.9.1 views: scroll each target clear of fixed navigation first.
    selectors = {
        "Today · Daily": [".v491-today .market46[data-td3-rg]", ".v491-today .ftZone.ftActive .ftPick", DO_NOW, RISK_LINK],
        "Today · Weekend": [".v491-today [data-td3-wk=wk_stops] :is(summary,button[data-td3-wgo])", ".v491-today .td3-wk:not([data-td3-wk=wk_stops]) .td3-lk[data-td3-wgo]"],
    }
    rows = []
    for w, h in ((390,844),(375,667)):
        b, page, ce, pe = AU._seed(pw,w,h)
        try:
            js(page, "()=>v491Parking.set('plan.formulaDetails')")
            for nm, setup, kind in AU.views():
                if nm not in selectors: continue
                js(page,R.RESET); js(page,setup); page.wait_for_timeout(400)
                if nm == "Today · Daily":
                    page.locator(".ftZone.ftActive .ftPick:visible").first.wait_for(timeout=10000)
                for sel in selectors[nm]:
                    targets = page.locator(sel)
                    n = targets.count()
                    for k in range(n):
                        target=targets.nth(k)
                        if not target.is_visible(): continue
                        # On short phones the sticky Focus panel covers the viewport centre.
                        target.evaluate("""e=>{
                            e.scrollIntoView({block:'center',behavior:'instant'});
                            if(e.matches('.ftPick')){
                                const r=e.getBoundingClientRect();
                                window.scrollBy({top:r.top+r.height/2-innerHeight*0.30,behavior:'instant'});
                            }
                            e.dataset.v491Probe='1';
                        }""")
                        page.wait_for_timeout(100)
                        for row in js(page,PROBE,[["[data-v491-probe]"],IPH]):
                            row.update(sel=sel,w=w,view=nm); rows.append(row)
                        target.evaluate("e=>delete e.dataset.v491Probe")
        finally:
            b.close()
    return rows


if __name__ == "__main__":
    prop = json.load(open(AU.PROPOSED_FILE))
    with sync_playwright() as pw:
        rows = probe(pw)
        today = today_probe(pw)
        AU.VIEWPORTS = [(390, 844), (375, 667)]
        found = AU.audit(pw)
    sels = {o["sel"] for o in rows if o["sel"] in FIXED}
    check(f"[A] {len(rows)} fixed controls probed on screen ({len(sels)} of {len(FIXED)} selectors seen)", len(rows) >= 40 and len(sels) >= 8, sorted(sels)[:12])
    for sel, minimum in REVIEW_TARGETS.items():
        counts = {w: sum(o["sel"] == sel and o["w"] == w for o in rows) for w in (375, 390)}
        check(f"[Focus] {sel} probed on both phones", min(counts.values()) >= minimum, counts)
    check("[A] every probed control has a >= 44 x 44 hit box (own size or ::after)", all(o["box"] for o in rows), [o for o in rows if not o["box"]][:4])
    check("[A] no other control's centre inside any enlarged box (neighbours stay tappable)", all(o["clash"] == 0 for o in rows), [o for o in rows if o["clash"]][:4])
    check("[A] the enlarged box is not clipped / covered (free points of the box hit the control)", all(o["bad"] == 0 for o in rows), [o for o in rows if o["bad"]][:4])
    c4 = [AU.norm(f) for f in found if f["check"] == 4]
    check("[B] IPH1 check 4 finds none of the fixed controls", not [k for k in c4 if FIXED_ROWS.search(k)], [k for k in c4 if FIXED_ROWS.search(k)][:5])
    check("[B] the fixed rows are gone from tests/iph1_proposed.json", not [k for k in prop if k.startswith("4|") and FIXED_ROWS.search(k)], [k for k in prop if k.startswith("4|") and FIXED_ROWS.search(k)][:5])
    check("[C] every other check-4 finding is still listed as proposed", all(k in prop for k in c4), [k for k in c4 if k not in prop][:5])
    check("[Job 7] all four Today target patterns seen on both phone sizes", len({(o["sel"],o["w"]) for o in today if o["sel"] not in (DO_NOW, RISK_LINK)}) == 8, today)
    check("[Focus] Do now targets probed on both phone sizes", {o["w"] for o in today if o["sel"] == DO_NOW} == {375, 390}, today)
    check("[Focus] Risk link probed on both phone sizes", {o["w"] for o in today if o["sel"] == RISK_LINK} == {375, 390}, today)
    check("[Job 7] Today target boxes >=44px with no neighbouring clash or clipping after scrolling", bool(today) and all(o["box"] and not o["clash"] and not o["bad"] for o in today), [o for o in today if not o["box"] or o["clash"] or o["bad"]])
    bad = [r for r in results if not r[1]]
    print("SUMMARY phaseVS2a: %d checks, %d failing" % (len(results), len(bad)))
    sys.exit(1 if bad else 0)
