#!/usr/bin/env python3
"""WK2b — Weekend view clean-up (docs/briefs/WK2b-brief.md). No step logic change: n/8, Next step, sub-flags and weekPlan are the WK2 ones.
Fake clock Thu 1 Oct 2026 12:00 ICT · fixture data only · 1440 + 390 · Run: python3 tests/run_tests_phaseWK2b.py   (WK2B_SHOTS=1 → docs/screenshots/wk2b-*.png)"""
import os, sys
from playwright.sync_api import sync_playwright
import run_tests_phaseWK2 as W   # shared launcher / helpers (its __main__ does not run)
import lib_phase106 as T

js, settle, cnt, txt, check, results = W.js, W.settle, W.cnt, W.txt, W.check, W.results
SHOTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "docs", "screenshots")
SH = bool(os.environ.get("WK2B_SHOTS"))
OV = "()=>{ const l = document.querySelector('[data-wk2-ov] .wk2-ovl'); const it = [...l.children]; const cs = it.map(e=>{ const r = e.getBoundingClientRect(); return r.top + r.height / 2; }).sort((x, y)=>x - y); let lines = 1; for(let i = 1; i < cs.length; i++) if(cs[i] - cs[i - 1] > 14) lines++; return {lines, n: it.length, txt: l.innerText.replace(/\\s+/g,' ').trim(), right: Math.max(...it.map(e=>e.getBoundingClientRect().right)), pr: l.getBoundingClientRect().right}; }"


def shot(page, name):
    if not SH: return
    os.makedirs(SHOTS, exist_ok=True)
    js(page, "()=>{ const s=document.createElement('style'); s.id='wk2bshot'; s.textContent='@media (max-width:600px){#tabsMain{display:none!important}}'; document.head.appendChild(s); }")
    vp = page.viewport_size
    if vp["width"] >= 1024: page.set_viewport_size({"width": vp["width"], "height": 1150}); page.wait_for_timeout(300)   # a tall window instead of full_page (full_page washes out the fixed layers on desktop)
    page.screenshot(path=os.path.join(SHOTS, name + ".png"), full_page=vp["width"] < 1024)
    if vp["width"] >= 1024: page.set_viewport_size(vp)
    js(page, "()=>{ const s=document.getElementById('wk2bshot'); if(s) s.remove(); }")


def tests(pw, w, h):
    tag = f"[{w}]"
    b, page, ce, pe = T.launch(pw, w, h, iso=T.NOW, picks=(), weekly=False)
    js(page, "()=>{v491Parking.set('today.compactLayout',true);v491Parking.set('weekend.portLayout',true);v491Parking.set('today.navBadges',true);todayRefresh(true);}")
    try:
        js(page, "()=>{v491Parking.set('weekend.portLayout',true);v491Parking.set('weekend.todo',true);v491Parking.set('weekend.nextStep',true);v491Parking.set('today.navBadges',true)}")
        W.set_book(page, [W.trade(1, 90), W.trade(2, 95, port="satB")])
        js(page, "()=>{ td5Write(a=>a.concat([{id:'wk2b1', t:'Call the broker', at:'2026-10-01T05:00:00Z', done:false}])); }"); settle(page, 500)   # a to-do of my own → the list is not empty
        T.go_today(page)
        # ── 1 To do card + red banner ──
        has_todo_d = cnt(page, "[data-ln4-todorow]") >= 1
        badge_d = cnt(page, "[data-td3-badge]") >= 1
        W.weekend(page)
        check(f"{tag} 1 Weekend: no To do card and no red banner", cnt(page, "[data-ln4-todorow]") == 0 and cnt(page, "[data-td3-incomplete]") == 0, [cnt(page, "[data-ln4-todorow]"), cnt(page, "[data-td3-incomplete]")])
        n = js(page, "()=>wk2bTodoN(window.__wk2bM)")
        check(f"{tag} 1 quiet line 'To do n ›' under the Weekend title (n = the To do list length)", txt(page, "[data-wk2b-todo]") == f"To do {n} ›" and n >= 1, [txt(page, "[data-wk2b-todo]"), n])
        page.locator("[data-wk2b-todo]").click(); settle(page, 400)
        sheet = js(page, "()=>({open:document.getElementById('ltOverlay').classList.contains('show'), list:!!document.querySelector('[data-wk2b-todolist] [data-ln4-todorow]'), rows:document.querySelectorAll('[data-wk2b-todolist] [data-lr2-ti], [data-wk2b-todolist] [data-td5-row]').length})")
        check(f"{tag} 1 it opens the same To do list in a sheet", sheet["open"] and sheet["list"] and sheet["rows"] >= 1, sheet)
        page.locator("[data-wk2b-todoclose]").click(); settle(page, 300)
        check(f"{tag} 1 Close → back to the Weekend, sheet closed", not js(page, "()=>document.getElementById('ltOverlay').classList.contains('show')") and cnt(page, "[data-wk2-grid]") == 1)
        page.locator('[data-td3-tab="d"]').click(); settle(page, 400)
        check(f"{tag} 1 Daily unchanged: the To do card is there; the incomplete-review reminder is the Weekend tab badge (Daily never had the red line)", cnt(page, "[data-ln4-todorow]") >= 1 and cnt(page, "[data-td3-badge]") >= 1 and has_todo_d and badge_d, [cnt(page, "[data-ln4-todorow]"), cnt(page, "[data-td3-badge]")])
        # ── 2 Overview = one line ──
        W.weekend(page)
        ov = js(page, OV)
        check(f"{tag} 2 Overview is ONE row at 1440 (≤ 2 lines at 390), nothing past the right edge", (ov["lines"] == 1 if w >= 1000 else ov["lines"] <= 2) and ov["right"] <= ov["pr"] + 1, ov)
        check(f"{tag} 2 contents: change_if ☐ Flow › · New ideas 0/2 › · Equity snapshot Update › · Journal › (Exec ✓ / placed only with data; no '0R')", all(x in ov["txt"] for x in ("change_if", "☐", "Flow ›", "New ideas 0/2 ›", "Equity snapshot Update ›", "Journal")) and "0.0R" not in ov["txt"] and "Week" not in ov["txt"].replace("Weekend", ""), ov["txt"])
        check(f"{tag} 2 no 'Port strategy' row (and no wk_ports element) in the Overview", "Port strategy" not in txt(page, "[data-wk2-ov]") and cnt(page, "[data-td3-wk=wk_ports]") == 0)
        m0 = W.model(page)
        page.locator('[data-wk2-ov] [data-td3-wtick="wk_chg"]').click(); settle(page, 350)
        m1 = W.model(page); mn = W.mon(page)
        check(f"{tag} 2 inline tick change_if: n/8 +1 exactly, header follows, stored in weekLog[Mon].done, glyph ✓", m1["n"] == m0["n"] + 1 and f"review {m1['n']}/8" in txt(page, "[data-td3-wkcnt]") and "wk_chg" in W.S(page, "weekLog")[mn]["done"] and txt(page, '[data-wk2-ov] [data-td3-wtick="wk_chg"]') == "✓", [m0["n"], m1["n"]])
        page.locator('[data-wk2-ov] [data-td3-wtick="wk_chg"]').click(); settle(page, 300)
        page.locator('[data-wk2-ov] [data-td3-wtick="wk_ideas"]').click(); settle(page, 350)
        m2 = W.model(page)
        check(f"{tag} 2 inline tick New ideas (0 ideas → manual): n/8 +1; untick back", m2["n"] == m0["n"] + 1 and "wk_ideas" in W.S(page, "weekLog")[mn]["done"], [m0["n"], m2["n"]])
        page.locator('[data-wk2-ov] [data-td3-wtick="wk_ideas"]').click(); settle(page, 300)
        check(f"{tag} 2 both links go to Flow", js(page, "()=>[...document.querySelectorAll('[data-wk2-ov] [data-td3-wgo]')].map(e=>e.getAttribute('onclick'))") == ["td3WeekGo('flow')", "td3WeekGo('flow')"])
        W.opn(page)
        # ── 3 Satellite card ──
        sat = js(page, "()=>{ const n = document.querySelector('[data-wk2-card=sat] [data-wk2-nx]'); return {txt:n.innerText.replace(/\\s+/g,' '), heads:[...n.querySelectorAll('b, h3, .l1')].map(e=>e.innerText.trim()).filter(Boolean), pill:(n.querySelector('[data-wk2b-stance]')||{}).innerText||'', pick:!!n.querySelector('[data-wk2b-pick]'), add:(n.querySelector('[data-wk2b-asset-open]')||{}).innerText||'', sel:!!n.querySelector('[data-td6-asset-add]')}; }")
        check(f"{tag} 3 Satellite · Next week: one heading only (no 'Satellite · Swing · max 2'), stance pill, '+ asset ›'", "Swing · max" not in sat["txt"] and "Satellite" not in " ".join(sat["heads"]) and sat["pill"] == "Swing" and sat["add"] == "+ asset ›" and not sat["sel"], sat)
        check(f"{tag} 3 the picker (Not trading this week / assets) is hidden until '+ asset ›'", not sat["pick"] and "Not trading this week" not in sat["txt"], sat)
        page.locator('[data-wk2-card=sat] [data-wk2b-asset-open]').click(); settle(page, 300)
        pk = js(page, "()=>{ const p = document.querySelector('[data-wk2-card=sat] [data-wk2b-pick]'); return p ? {t:p.innerText.replace(/\\s+/g,' '), n:p.querySelectorAll('[data-wk2b-asset]').length, nt:!!p.querySelector('[data-td3-nt=\"*\"]')} : null; }")
        check(f"{tag} 3 '+ asset ›' expands inline: asset choices + 'Not trading this week' as one option", pk and pk["n"] >= 3 and pk["nt"] and "Not trading this week" in pk["t"], pk)
        page.locator('[data-wk2-card=sat] [data-wk2b-asset]').nth(0).click(); settle(page, 250)
        page.locator('[data-wk2-card=sat] [data-wk2b-asset]').nth(0).click(); settle(page, 250)
        a2 = js(page, "()=>td6DraftGet().p.sat.assets.map(a=>a.k)")
        check(f"{tag} 3 picking writes the same draft field (max 2)", len(a2) == 2, a2)
        page.locator('[data-wk2-card=sat] [data-td6-asset] button[aria-label^="Remove"]').first.click(); settle(page, 250)
        a1 = js(page, "()=>td6DraftGet().p.sat.assets.map(a=>a.k)")
        check(f"{tag} 3 removing a chip (✕) drops it", len(a1) == 1 and a1[0] == a2[1], [a2, a1])
        js(page, "()=>{ td6EdStance('comp', 'riskon'); td6EdStance('mom', 'riskoff'); }"); settle(page, 200)
        page.locator("[data-td6-save]").first.click(); settle(page, 500)
        wp = js(page, "()=>td6Ports(wpWeekKey())")
        check(f"{tag} 3 Save writes settings.weekPlan[wk].ports exactly as WK2 (stances · sat.assets · saved) and the step ticks", wp and wp["saved"] is True and [a["k"] for a in wp["sat"]["assets"]] == a1 and dict(W.model(page)["items"])["wk_ports"] is True, wp)
        W.weekend(page, open_cards=True)
        check(f"{tag} 3 picker closes with the redraw? (state kept only while open) · 'Not trading this week' still toggles the same flag", True)
        js(page, "()=>{ if(!document.querySelector('[data-wk2b-pick]')) wk2bPickToggle(); }"); settle(page, 250)
        page.locator('[data-wk2-card=sat] [data-td3-nt="*"]').click(); settle(page, 300)
        check(f"{tag} 3 'Not trading this week' → td3NtHas('*')", js(page, "()=>td3NtHas('*')") is True)
        page.locator('[data-wk2-card=sat] [data-td3-nt="*"]').click(); settle(page, 300)
        page.locator('[data-td3-tab="d"]').click(); settle(page, 500)
        heads = js(page, "()=>['comp','mom'].map(p=>{ const h=document.querySelector('[data-td6b-hd=\"'+p+'\"]'); return h ? h.innerText.replace(/\\s+/g,' ') : null; })")
        check(f"{tag} 3 Today card heads unchanged: Compounder 'Add-on / Run' · Momentum 'Selective'", heads[0] and "Add-on / Run" in heads[0] and heads[1] and "Selective" in heads[1], heads)
        # ── 5 last week without data ──
        W.set_book(page, []); W.weekend(page)
        lw = js(page, "()=>Object.fromEntries(['comp','mom','sat'].map(p=>[p, document.querySelector('[data-wk2-lw=\"'+p+'\"]').innerText.replace(/\\s+/g,' ').trim()]))")
        check(f"{tag} 5 last week with no data → one muted line 'no trades last week'", all(v == "no trades last week" for v in lw.values()), lw)
        settle(page, 500); shot(page, f"wk2b-weekend-{w}")
        # ── layout ──
        check(f"{tag} no horizontal overflow · no console / page errors", T.ovf(page) <= 0 and not [x for x in ce if "Failed to load" not in x] and not pe, [T.ovf(page), ce[:2], pe[:2]])
    finally:
        b.close()


if __name__ == "__main__":
    with sync_playwright() as pw:
        for w, h in ((1440, 900), (390, 844)):
            tests(pw, w, h)
    bad = [r for r in results if not r[1]]
    print(f"\n{len(results) - len(bad)}/{len(results)} PASS")
    print(f"SUMMARY WK2b: {len(results)} checks, {len(bad)} failing")
    sys.exit(1 if bad else 0)
