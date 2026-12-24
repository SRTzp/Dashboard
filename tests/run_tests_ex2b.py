#!/usr/bin/env python3
"""EX2b — Sat arrows in colour · one-tap Mark placed (+ 5 s Undo) · Decide = the Place order sheet body + Decide footer. phaseEX2b
Run: python3 tests/run_tests_ex2b.py   (EX2B_SHOTS=1 writes docs/screenshots/ex2b-{sat,comp,mom}-{390,1440}.png)"""
import sys, os
from playwright.sync_api import sync_playwright
from re1d_common import js, check, results
import hf5_common as H

GRN = RED = None
SHOT = os.environ.get("EX2B_SHOTS"); SHOTS = H.SHOTS


def shot(page, name):
    if SHOT:
        js(page, "()=>{ document.querySelectorAll('.td3-toast').forEach(e=>e.style.display='none'); }")
        page.screenshot(path=os.path.join(SHOTS, name + ".png"))


def sheet(page): return js(page, "()=>{ const s = document.querySelector('[data-ex2-sheet]'); return s ? {k:s.dataset.ex2Sheet, t:s.innerText.replace(/\\s+/g, ' ').trim()} : null; }")
def status(page, id): return js(page, "(id)=>{ const i = bdById(id); return i ? i.status : null; }", id)
def toast(page): return js(page, "()=>{ const t = document.getElementById('td3Toast'); return t && t.style.display !== 'none' ? {t:t.innerText.replace(/\\s+/g, ' ').trim(), undo:!!t.querySelector('[data-td3-undo]')} : null; }")
def plan(page): return js(page, "()=>{ const i = sat7dIdea('s1'); return {at:i.alertAt || null, log:i.alertLog || [], placed:!!(i.ln4 && i.ln4.placedAt), nlog:(i.log || []).length}; }")
def popen(page): return js(page, "()=>!!document.getElementById('bdPop')")
def close_all(page): js(page, "()=>{ try{ ex2Close(); bdPopClose(); pb2 = null; }catch(e){} document.querySelectorAll('.ui-sheet-backdrop').forEach(n=>n.remove()); const t = document.getElementById('td3Toast'); if(t) t.style.display = 'none'; td3Undo = null; }")
def set_card(page, sym, patch):
    js(page, "([s, p])=>{ coreCardsList.forEach(c=>{ if(c.ticker === s) Object.assign(c, p); }); (coreCardsRaw || []).forEach(c=>{ if(c.ticker === s) Object.assign(c, p); }); re1Cache = {}; todayRefresh(true); }", [sym, patch]); page.wait_for_timeout(350)


def run(pw, w):
    global GRN, RED
    t = "[%d]" % w
    b, page, ce, pe = H.start(pw, w, 900 if w > 600 else 844)
    page.evaluate("flags=>{flags.forEach(k=>v491Parking.set(k));todayRefresh(true)}", ['orders.legacy'])
    GRN, RED, side_up = js(page, "()=>{ const f = v=>{ const d = document.createElement('i'); d.style.color = v; document.getElementById('mainWrap').appendChild(d); const c = getComputedStyle(d).color; d.remove(); return c; }; return [f('var(--v491-color-087b58)'), f('var(--v491-color-c23437)'), f('var(--popup-direction-up)')]; }")
    dialogs = []
    page.on("dialog", lambda d: dialogs.append(d.message))
    try:
        js(page, "()=>{ const s = document.createElement('style'); s.textContent = '#tabsMain{display:none!important}'; document.head.appendChild(s); window.prompt = (m, d)=>String(d); }")
        H.mk(page, "s1", "XAUUSD", "Long", created_at="2026-10-02T01:00:00Z"); page.wait_for_timeout(300)
        # ---------- 1 · arrows
        js(page, "()=>{ td6PortsWrite(wpWeekKey(), c=>{ c.sat.assets = [{k:'XAUUSD', dir:'up'}, {k:'BTCUSD', dir:'down'}]; c.sat.big = {k:'XAUUSD', dir:'up', tf:'Week'}; c.saved = true; }); todayRefresh(true); }"); page.wait_for_timeout(500)
        # Swing / Big Move and the Long direction badge use distinct design tokens.
        ar = js(page, "()=>[...document.querySelectorAll('[data-td6b-card=\"sat\"] .v49-strategy [data-ex2b-ar]')].filter(e=>e.getClientRects().length).map(e=>[e.textContent, getComputedStyle(e).color, getComputedStyle(e.parentElement).color, e.parentElement.innerText.replace(/\\s+/g, ' ').slice(0, 60)])")
        up = [a for a in ar if a[0] == "↑"]; dn = [a for a in ar if a[0] == "↓"]
        check(f"{t} Sat card (Focus line + Big move): ↑ green · ↓ red", len(up) == 2 and len(dn) == 1 and all(a[1] == GRN for a in up) and all(a[1] == RED for a in dn), ar)
        check(f"{t} …only the glyph is coloured (asset text keeps its own colour)", all(a[2] != a[1] for a in ar), ar)
        badge = js(page, """()=>[...document.querySelectorAll('[data-td6b-card="sat"] [data-vs-side="Long"] [data-ex2b-ar]')].filter(e=>e.getClientRects().length).map(e=>[e.textContent,getComputedStyle(e).color,getComputedStyle(e.parentElement).color])""")
        check(f"{t} Long badge: green ↑ distinct from text", badge and all(g == "↑" and c == side_up and c != parent for g,c,parent in badge), badge)
        asset = js(page, "()=>{ const e = [...document.querySelectorAll('[data-td6b-card=\"sat\"] *')].find(x=>x.children.length === 0 && /^XAU\\b/.test(x.textContent)); return e ? getComputedStyle(e).color : null; }")
        js(page, "()=>td3SetMode('w')"); page.wait_for_timeout(500)
        wk = js(page, "()=>[...document.querySelectorAll('[data-td6-asset] [data-ex2b-ar], [data-td6-big] [data-ex2b-ar]')].map(e=>[e.textContent, getComputedStyle(e).color])")
        check(f"{t} Weekend Port strategy step: chips and Big move arrows coloured", wk and all((a[0] == "↑" and a[1] == GRN) or (a[0] == "↓" and a[1] == RED) for a in wk), wk)
        js(page, "()=>td3SetMode('d')"); page.wait_for_timeout(400)
        # ---------- 2 · Decide = Place order body
        js(page, "()=>ex2AlertHit('s1')"); page.wait_for_timeout(500)
        s = sheet(page)
        check(f"{t} Decide opens as the Place order sheet (Orders to place · tiles · checklist · More)", s and s["k"] == "decide" and js(page, "()=>!!document.querySelector('#bdPop [data-pb2-order]') && !!document.querySelector('#bdPop .lr3-tiles') && !!document.querySelector('#bdPop [data-pb2-checks]') && !!document.querySelector('#bdPop [data-ef-more]')"), s and s["t"][:120])
        d_body = js(page, "()=>({o:document.querySelector('[data-pb2-order]').innerText.replace(/\\s+/g, ' '), t:document.querySelector('.lr3-tiles').innerText.replace(/\\s+/g, ' '), c:document.querySelector('[data-pb2-checks]').innerText.replace(/\\s+/g, ' ')})")
        why = js(page, "()=>document.querySelector('[data-ex2-why]').innerText")
        check(f"{t} only the top reason line is added: 'Alert HH:MM · Long'", why.startswith("Alert ") and why.endswith("· Long") and ":" in why, why)
        shot(page, f"ex2b-sat-{w}")
        close_all(page)
        js(page, "()=>pb2PlaceOpen('s1')"); page.wait_for_timeout(250)
        p_body = js(page, "()=>({o:document.querySelector('[data-pb2-order]').innerText.replace(/\\s+/g, ' '), t:document.querySelector('.lr3-tiles').innerText.replace(/\\s+/g, ' '), c:document.querySelector('[data-pb2-checks]').innerText.replace(/\\s+/g, ' ')})")
        check(f"{t} Orders to place / tiles / checklist identical to the Place order sheet of the same plan", d_body == p_body, [d_body, p_body])
        close_all(page)
        js(page, "()=>ex2DecideOpen('s1', 'alert')"); page.wait_for_timeout(300)
        btns = js(page, "()=>[...document.querySelectorAll('[data-ex2b-ft] button')].map(b=>[b.innerText.trim(), Math.round(b.getBoundingClientRect().height), Math.round(b.getBoundingClientRect().top), Math.round(b.getBoundingClientRect().bottom), Math.round(b.getBoundingClientRect().right)])")
        check(f"{t} footer = Mark placed · Skip · not a valid setup · Later ▾ (3 buttons, each ≥ 44px, inside the screen)", [x[0] for x in btns] == ["Mark placed", "Skip · not a valid setup", "Later ▾"] and all(x[1] >= 44 and x[3] <= 900 and x[4] <= w for x in btns), btns)
        rows = len({x[2] for x in btns})
        check(f"{t} footer rows: " + ("2 on phone" if w <= 600 else "1 on desktop"), rows == (2 if w <= 600 else 1), btns)
        drop = js(page, "()=>{ const d = document.querySelector('[data-ex2-drop]'); const m = document.querySelector('[data-ex2b-menu]'); return {in_menu:!!(d && m && m.contains(d)), hidden:m.hidden, footer:!!document.querySelector('[data-ex2b-ft] [data-ex2-drop]')}; }")
        check(f"{t} Drop… lives in the sheet's ⋯ menu, not in the footer", drop["in_menu"] and drop["hidden"] and not drop["footer"], drop)
        js(page, "()=>ex2bMenu()")
        check(f"{t} ⋯ opens the menu", js(page, "()=>!document.querySelector('[data-ex2b-menu]').hidden && document.querySelector('[data-ex2b-dots]').getAttribute('aria-expanded') === 'true'"))
        js(page, "()=>ex2LaterToggle()")
        check(f"{t} Later ▾ offers tomorrow / 3 days / next week", js(page, "()=>[...document.querySelectorAll('[data-ex2-l]')].map(b=>b.innerText.trim())") == ["Tomorrow", "In 3 days", "Next week"])
        vis = js(page, "()=>{ const f = document.querySelector('[data-ex2b-ft]').getBoundingClientRect(); return [Math.round(f.bottom), innerHeight, document.documentElement.scrollWidth <= innerWidth + 1, /…|\\.\\.\\./.test(document.querySelector('#bdPop').innerText.replace('Skip · not a valid setup', '').replace('Drop…', '').replace('Later ▾', ''))]; }")
        check(f"{t} footer visible without scrolling the page · no overflow · no '…'", vis[0] <= vis[1] and vis[2] and not vis[3], vis)
        close_all(page)
        # ---------- 3 · Mark placed = one tap (Sat)
        before = plan(page); n0 = len(dialogs)
        js(page, "()=>ex2DecideOpen('s1', 'alert')"); page.wait_for_timeout(300)
        before = plan(page)
        js(page, "()=>document.querySelector('[data-ex2-mark]').click()"); page.wait_for_timeout(500)
        tt = toast(page)
        check(f"{t} Mark placed: ONE tap → sheet closes, plan moves to Ordered, no confirm dialog", not popen(page) and status(page, "s1") == "ord" and len(dialogs) == n0, [status(page, "s1"), popen(page)])
        check(f"{t} Undo toast 'Marked placed · XAU long #n · Undo'", tt and tt["undo"] and tt["t"].startswith("Marked placed · XAU long #") and tt["t"].endswith("Undo"), tt)
        js(page, "()=>document.querySelector('[data-td3-undo]').click()"); page.wait_for_timeout(600)
        after = plan(page)
        check(f"{t} Undo restores the plan exactly: Planned again, alertAt / alertLog unchanged, no placed record, log unchanged", status(page, "s1") == "plan" and after["at"] == before["at"] and after["log"] == before["log"] and not after["placed"] and after["nlog"] == before["nlog"], [before, after, status(page, "s1")])
        check(f"{t} …and it shows as Decide again on Today", js(page, "()=>{ const r = document.querySelector('[data-td6b-it][data-re2-row=\"XAU\"] [data-td6b-act]'); return r ? r.innerText.trim() : ''; }").startswith("decide"))
        js(page, "()=>ex2DecideOpen('s1', 'alert')"); page.wait_for_timeout(300)
        js(page, "()=>document.querySelector('[data-ex2-mark]').click()"); page.wait_for_timeout(5800)
        check(f"{t} after 5 s the toast (and Undo) is gone; the plan stays Ordered", toast(page) is None and status(page, "s1") == "ord", [toast(page), status(page, "s1")])
        # back to Planned for the next checks
        js(page, "()=>{ const i = sat7dIdea('s1'); sat7dWrite('satIdeas', 's1', {ln4:{placedAt:null, snap:null}}); i.ln4 = {placedAt:null, snap:null}; ln4Write(o=>{ if(o.valid) delete o.valid.s1; }); re1Cache = {}; todayRefresh(true); }"); page.wait_for_timeout(500)
        # ---------- 4 · Not placed sheet
        js(page, "()=>{ au2Sync(); ex2NotPlacedOpen(); }"); page.wait_for_timeout(300)
        rowt = js(page, "()=>{ const r = document.querySelector('[data-ex2-np=\"s1\"]'); return r ? {has:!!r.querySelector('[data-ex2-mark]'), t:r.innerText.replace(/\\s+/g, ' ')} : null; }")
        if rowt and rowt["has"]:
            shot(page, f"ex2b-notplaced-{w}")
            js(page, "()=>document.querySelector('[data-ex2-np=\"s1\"]').click()"); page.wait_for_timeout(300)
            check(f"{t} Not placed: tapping the row opens this same Decide sheet", (sheet(page) or {}).get("k") == "decide" and popen(page), sheet(page))
            close_all(page)
            js(page, "()=>{ ex2NotPlacedOpen(); document.querySelector('[data-ex2-np=\"s1\"] [data-ex2-mark]').click(); }"); page.wait_for_timeout(500)
            check(f"{t} Not placed › Mark placed: one tap → Ordered + Undo toast, no second sheet", status(page, "s1") == "ord" and not popen(page) and (toast(page) or {}).get("undo") and len(dialogs) == n0, [status(page, "s1"), toast(page)])
            js(page, "()=>document.querySelector('[data-td3-undo]').click()"); page.wait_for_timeout(500)
            check(f"{t} …Undo → Planned", status(page, "s1") == "plan", status(page, "s1"))
        else:
            check(f"{t} Not placed sheet lists the Sat plan (Mark placed)", False, rowt)
        close_all(page)
        # ---------- 5 · Do now dark Place (stock plan): commit + Undo
        ko = js(page, "()=>{ const x = td6bItems().find(y=>y.it && y.it.status === 'plan' && y.it.kind === 'core' && td6cAct(y).k === 'place'); return x ? {id:x.it.id, sym:x.sym, port:x.port} : null; }")
        if ko:
            js(page, "(id)=>ex2bQuick(id)", ko["id"]); page.wait_for_timeout(600)
            st = status(page, ko["id"])
            check(f"{t} Do now Place (stock {ko['sym']}): commits at once — Ordered + Undo toast, no confirm", (st == "ord" and not popen(page) and (toast(page) or {}).get("undo")) or (popen(page) and st == "plan"), [st, popen(page), toast(page)])
            if st == "ord":
                check(f"{t} …toast reads 'Marked placed · {ko['sym']} #n'", toast(page)["t"].startswith("Marked placed · " + ko["sym"]), toast(page))
                js(page, "()=>document.querySelector('[data-td3-undo]').click()"); page.wait_for_timeout(600)
                check(f"{t} …Undo → Planned", status(page, ko["id"]) == "plan", status(page, ko["id"]))
            else:
                check(f"{t} blocked → the normal Place order sheet stays open", popen(page), None)
            close_all(page)
        else:
            check(f"{t} a stock plan with Place exists", False, None)
        # ---------- 6 · port sheets (screenshots + decide body)
        for port in ("comp", "mom"):
            x = js(page, "(p)=>{ const y = td6bItems().find(z=>z.it && z.it.status === 'plan' && z.it.kind === 'core' && z.port === p); return y ? {id:y.it.id, sym:y.sym} : null; }", port)
            if not x: continue
            js(page, "(id)=>ex2DecideOpen(id)", x["id"]); page.wait_for_timeout(300)
            s = sheet(page)
            check(f"{t} {port}: Decide = Place order body + Mark placed / Skip / Later footer", s and s["k"] == "decide" and js(page, "()=>!!document.querySelector('#bdPop [data-pb2-order]') && document.querySelectorAll('[data-ex2b-ft] button').length === 3"), s and s["t"][:100])
            shot(page, f"ex2b-{port}-{w}")
            close_all(page)
        # ---------- 7 · missing numbers → the existing sheet to fill them
        js(page, "()=>{ const i = sat7dIdea('s1'); window.__tp = i.tp; sat7dWrite('satIdeas', 's1', {tp:null}); i.tp = null; re1Cache = {}; todayRefresh(true); }"); page.wait_for_timeout(400)
        js(page, "()=>ex2DecideOpen('s1', 'alert')"); page.wait_for_timeout(300)
        s = sheet(page)
        js(page, "()=>{ const m = document.querySelector('[data-ex2-mark]'); if(m) m.click(); }"); page.wait_for_timeout(500)
        check(f"{t} plan without a number: Mark placed does NOT commit (plan stays Planned, Place/edit sheet to fill it)", status(page, "s1") == "plan" and toast(page) is None, [status(page, "s1"), toast(page), s and s["k"]])
        close_all(page)
        js(page, "()=>{ const i = sat7dIdea('s1'); sat7dWrite('satIdeas', 's1', {tp:window.__tp}); i.tp = window.__tp; re1Cache = {}; todayRefresh(true); }"); page.wait_for_timeout(300)
        # ---------- 8 · toast does not stay past 5 s and does not cover the Do now actions
        js(page, "()=>ex2DecideOpen('s1', 'alert')"); page.wait_for_timeout(250)
        js(page, "()=>document.querySelector('[data-ex2-mark]').click()"); page.wait_for_timeout(600)
        cov = js(page, "()=>{ const t = document.getElementById('td3Toast'); if(!t || t.style.display === 'none') return null; const r = t.getBoundingClientRect(); return {top:Math.round(r.top), h:innerHeight, w:Math.round(r.width), vw:innerWidth, ovf:document.documentElement.scrollWidth <= innerWidth + 1}; }")
        check(f"{t} toast inside the screen, no overflow", cov and cov["w"] <= cov["vw"] and cov["ovf"], cov)
        page.wait_for_timeout(5200)
        check(f"{t} toast gone after 5 s", toast(page) is None, toast(page))
        check(f"{t} no page errors", not pe, pe[:3])
    finally:
        b.close()


def main():
    with sync_playwright() as pw:
        for w in (1440, 390, 375): run(pw, w)
    bad = [r for r in results if not r[1]]
    print(f"SUMMARY ex2b: {len(results)} checks, {len(bad)} failing")
    for r in bad: print("FAIL", r[0])
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
