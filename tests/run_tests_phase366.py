#!/usr/bin/env python3
"""WK1 — Weekend = one list in routine order (SAT · CORE · OVERVIEW) · ⑤ New ideas · ⑥ Raise stops · ⑦ change_if · Copy prompt/Paste JSON when data missing
· news read per item (✓ toggle · Unread|All · Mark all read) · Today Daily news line = one button · เทส 366 · Chromium · 390 + 1440 · SAMPLE data only
นาฬิกาปลอม พฤ. 1 ต.ค. 2026 12:00 ICT (สัปดาห์ 28 ก.ย. – 4 ต.ค.) · รัน: python3 run_tests_phase366.py"""
import lib_phase39 as _P39
if __name__ == "__main__": _P39.TD6B_LEGACY = True   # TD6c: this suite checks the pre-TD6 Daily layout (dev hook dash.td6bLegacy) — see tests/TD6_retired.md
import json, sys
from playwright.sync_api import sync_playwright
import net_stub  # TS1: no real network in tests
import ln3fix_common as C   # ต้องมาก่อน
import lib_phase4 as base
import lib_phase44 as P44
import lib_phase106 as T

ENGINE = base.BROWSER_ENGINE
results = []
js = C.js
settle = T.settle
cnt, txt, S = T.cnt, T.txt, T.S
NOW, WEEK = T.NOW, T.WEEK
ED = "2026-09-28"


def check(name, ok, detail=""):
    results.append((name, bool(ok), detail))
    detail = detail if isinstance(detail, str) else json.dumps(detail, ensure_ascii=False)
    d = (detail[:900] + "...") if (detail and len(detail) > 900) else detail
    print(("PASS" if ok else "FAIL") + " - " + name + (("  :: " + d) if (d and not ok) else ""))


def trade(i, sl, bias="Long", entry=100):
    return {"id": f"t{i}", "status": "open", "port": "core", "bias": bias, "sym": f"S{i}", "entry": entry, "qty": 10, "sl": sl, "mult": 1, "date": "2026-09-20", "openedAt": "2026-09-20"}


def set_trades(page, main, fam=()):
    js(page, "([m,f])=>{ const A=getBook('main'); A.trades=m; saveBook('main'); const B=getBook('fam'); B.trades=f; saveBook('fam'); render(); todayRefresh(true); }", [list(main), list(fam)])
    settle(page, 400)


def set_ideas(page, stamps):
    js(page, "(L)=>{ ideaList = L.map((s,i)=>({id:'i'+i, idea:{name:'I'+i}, log:[], imported_at:s})); todayRefresh(true); }", list(stamps)); settle(page, 300)


def seed_news(page, tickers=("AAA", "BBB", "CCC")):
    stocks = {t: {"coverage": "ok", "status": "review" if i == 0 else "info", "headline_th": f"{t} headline", "happened_th": f"{t} fact", "groups": ["watchlist"]} for i, t in enumerate(tickers)}
    js(page, "(L)=>{ window.stkLists = ()=>({wl:L, cand:[]}); }", list(tickers))
    page.evaluate("([id,st])=>{ window.firebase.__mockDb.__seedDoc(['users','testuid','stockNews',id], {stocks:st, period_start:'2026-09-28', period_end:'2026-10-02', asof:'2026-10-02T10:00:00+07:00', sources:{}}); stkStop(); stkStart(); }", [ED, stocks])
    settle(page, 800); js(page, "()=>todayRefresh(true)"); settle(page, 300)


def weekend(page):
    page.locator('[data-td3-tab="w"]').click(); settle(page, 400)
    js(page, "()=>{ ['comp','mom','sat'].forEach(p=>wk2OpenSet(p, true)); wk2Redraw(); }"); settle(page, 200)   # WK2: the phone folds the port cards — open them so the rows are reachable


def stops_model(page): return js(page, "()=>{ const i = td3WeekModel({today:thaiToday()}).items.find(x=>x.id==='wk_stops'); return {ok:i.ok, auto:i.auto, sub:i.sub, need:i.need, pok:i.pok}; }")


def ids(page): return js(page, "()=>[...document.querySelectorAll('[data-td3-wk]')].map(e=>e.dataset.td3Wk)")
def done(page, i): return js(page, "(i)=>document.querySelector('[data-td3-wk=\"'+i+'\"]').dataset.done", i)
def sub(page, i): return txt(page, f'[data-td3-wk="{i}"] [data-td3-wsub]')
def mon(page): return js(page, "()=>tdMonday(thaiToday())")


def tests(pw, w, h):
    tag = f"[{ENGINE}/{w}]"
    b, page, ce, pe = T.launch(pw, w, h, iso=NOW, picks=(), weekly=False)
    try:
        set_trades(page, [], [])
        T.go_today(page); weekend(page)
        # ── 1 order · tags · header · bar ──
        check(f"{tag} 1 Weekend = ONE list of 8 in routine order (AU2: + wk_exec)", ids(page) == ["wk_exec", "wk_chg", "wk_ideas", "wk_news", "wk_cands", "wk_impact"] and js(page, "()=>td3WeekModel({today:thaiToday()}).items.map(i=>i.id)")[:2] == ["wk_impact", "wk_ports"] and js(page, "()=>td3WeekModel({today:thaiToday()}).N") == 8, ids(page))   # WK2b: the Port strategy row is gone (edited in each card's Next week) — the step is still the 8-step model; WK2: Overview inline items, then Compounder · Momentum · Satellite cards; wk_stops = one row per port (data-wk2-stop)
        check(f"{tag} 1 one panel only (no Overview/Core/Satellite panels)", cnt(page, "[data-td3-panels] > [data-td3-panel]") == 1 and cnt(page, '[data-td3-panel="week"]') == 1 and cnt(page, '[data-td3-panel="ov"],[data-td3-panel="core"],[data-td3-panel="sat"]') == 0)
        tags = js(page, "()=>[...document.querySelectorAll('[data-td3-wk]')].map(e=>e.querySelector('[data-td3-gt]')).filter(Boolean).map(g=>g.innerText)")   # WK2b: Overview items are inline (no group tag) — the rows left in the cards keep theirs
        check(f"{tag} 1 group tags SAT · PORTS · CORE · CORE · OVERVIEW · CORE · OVERVIEW · CORE", tags == ["CORE", "CORE", "LEV"], tags)
        nums = js(page, "()=>[...document.querySelectorAll('[data-td3-wk]')].map(e=>e.querySelector('.td3-ck')).filter(Boolean).map(c=>c.innerText)")   # WK2b: Overview ticks are ☐ / ✓ (change_if · New ideas); Exec is not a tick
        # stops auto-ticked (no positions) → ⑥ shows ✓
        check(f"{tag} 1 rows numbered 1..8 (✓ when done)", nums == ["☐", "☐", "3", "4", "1"], nums)
        hd = txt(page, "[data-td3-panel=week] .td3-wkh")
        check(f"{tag} 1 header 'Weekend review · n/N done · ~45 min' (n/N = counted items: 2/8 — Raise stops and Execution goal (no Ready plans = met) auto-tick)", hd == "Weekend · Thu 1 Oct · review 2/8 · ~35 min left", hd)
        bar = js(page, "()=>{ const b=document.querySelector('[data-td3-bar]'); return [b.getAttribute('aria-valuenow'), b.getAttribute('aria-valuemax'), b.firstElementChild.style.width]; }")
        check(f"{tag} 1 progress bar matches n/N (2/8 = 25%)", bar == ["2", "8", "25%"], bar)
        sw = txt(page, "[data-td3-badge]")
        check(f"{tag} 1 Weekend tab badge uses the same n/N", sw == "2/8", sw)
        # ── 2 ⑤ ideas ──
        set_ideas(page, ["2026-09-20T03:00:00Z", "2026-10-05T03:00:00Z"])   # last week · next week
        check(f"{tag} 5 ideas of other weeks are not counted → 'New ideas 0/2' · not ticked · link ›", "New ideas 0/2" in txt(page, '[data-td3-wk="wk_ideas"] .nm') and done(page, "wk_ideas") == "false" and txt(page, '[data-td3-wk="wk_ideas"] [data-td3-wgo]') == "›", [txt(page, '[data-td3-wk="wk_ideas"]')])
        set_ideas(page, ["2026-09-20T03:00:00Z", "2026-09-29T03:00:00Z", "2026-10-04T16:00:00Z", "2026-10-04T17:30:00Z"])   # Mon · Sun 23:00 ICT in · Sun 00:30 ICT next-Mon out
        check(f"{tag} 5 counts Mon–Sun (ICT) only: Mon + Sun 23:00 in, last week + Mon 00:30 ICT out → 2/2 · auto ✓", "New ideas 2/2" in txt(page, '[data-td3-wk="wk_ideas"] .nm') and done(page, "wk_ideas") == "true" and cnt(page, '[data-td3-wauto="wk_ideas"]') == 1, txt(page, '[data-td3-wk="wk_ideas"]'))
        set_ideas(page, ["2026-09-30T03:00:00Z"])
        check(f"{tag} 5 ≥ 1 this week → ticks itself", done(page, "wk_ideas") == "true" and "New ideas 1/2" in txt(page, '[data-td3-wk="wk_ideas"] .nm'))
        set_ideas(page, [])
        page.locator('[data-td3-wtick="wk_ideas"]').click(); settle(page, 400)
        check(f"{tag} 5 0 ideas → manual tick works and is stored in weekLog[Mon].done", done(page, "wk_ideas") == "true" and "wk_ideas" in S(page, "weekLog")[mon(page)]["done"])
        page.locator('[data-td3-wtick="wk_ideas"]').click(); settle(page, 300)
        # ── 3 ⑥ stops ──
        set_trades(page, [trade(1, 90), trade(2, 100), trade(3, 110)])   # stop < avg · = avg · > avg
        m6 = stops_model(page)
        check(f"{tag} 6 3 positions (stop<avg, =avg, >avg) → N=1: '1 position with stop below avg entry' · not done · one row in the port that holds it (Momentum) · Port ›", m6["sub"] == "1 position with stop below avg entry" and not m6["ok"] and m6["need"] == ["mom"] and cnt(page, '[data-wk2-stop]') == 1 and cnt(page, '[data-wk2-card="mom"] [data-wk2-stop="mom"]') == 1 and txt(page, '[data-wk2-stop="mom"] [data-td3-wgo]') == "Port ›", m6)
        set_trades(page, [trade(1, 90), trade(2, 80), trade(3, 0)], [trade(4, 95)])   # 3 counted (2 main + 1 fam) · 1 without stop
        s6b = stops_model(page)["sub"]
        check(f"{tag} 6 counts every account · trades without a stop are not counted and the sub-text says so", s6b == "3 positions with stop below avg entry · 1 without a stop not counted", s6b)
        page.locator('[data-wk2-stoptick="mom"]').click(); settle(page, 300)
        check(f"{tag} 6 N>0 → tick the port row → step done (stored weekLog[Mon].portDone.wk_stops.mom + wk_stops in done)", stops_model(page)["ok"] and S(page, "weekLog")[mon(page)]["portDone"]["wk_stops"]["mom"] is True and "wk_stops" in S(page, "weekLog")[mon(page)]["done"])
        page.locator('[data-wk2-stoptick="mom"]').click(); settle(page, 300)
        check(f"{tag} 6 untick → not done again · removed from done", not stops_model(page)["ok"] and "wk_stops" not in S(page, "weekLog")[mon(page)]["done"])
        set_trades(page, [trade(1, 100), trade(2, 105)])
        m6 = stops_model(page)
        check(f"{tag} 6 N=0 → auto ✓ (no port rows, no tick button)", m6["ok"] and m6["auto"] and cnt(page, '[data-wk2-stop]') == 0 and cnt(page, '[data-td3-wtick="wk_stops"]') == 0, m6)
        sh = trade(5, 110, "Short"); sh2 = trade(6, 90, "Short")
        set_trades(page, [sh, sh2])
        check(f"{tag} 6 Short mirrors it (stop above entry counts · at/below entry is locked)", "1 position with stop" in stops_model(page)["sub"] and not stops_model(page)["ok"], stops_model(page))
        set_trades(page, [])
        # ── 4 ⑦ change_if ──
        check(f"{tag} 7 change_if: hit status is not stored anywhere → manual tick (fallback) · Flow ›", cnt(page, '[data-td3-wtick="wk_chg"]') == 1 and txt(page, '[data-td3-wk="wk_chg"] [data-td3-wgo]') == "Flow ›" and done(page, "wk_chg") == "false")
        page.locator('[data-td3-wtick="wk_chg"]').click(); settle(page, 300)
        check(f"{tag} 7 manual tick stored", done(page, "wk_chg") == "true" and "wk_chg" in S(page, "weekLog")[mon(page)]["done"])
        page.locator('[data-td3-wtick="wk_chg"]').click(); settle(page, 300)
        # ── 5 missing data: Copy prompt / Paste JSON ──
        miss = js(page, "()=>[...document.querySelectorAll('[data-td3-wk]')].filter(e=>e.querySelector('[data-td3-wprompt]')).map(e=>e.dataset.td3Wk)")
        check(f"{tag} 1/3 no Weekly Impact + no news edition → 'Copy prompt ›' + 'Paste JSON ›' on ① and ③ only", sorted(miss) == ["wk_impact", "wk_news"] and cnt(page, "[data-td3-wpaste]") == 2, miss)
        # Exercise the real manual-copy fallback without touching the host clipboard.
        copy = page.locator('[data-td3-wprompt="wi"]')
        js(page, """()=>Object.defineProperty(navigator, 'clipboard', {configurable:true,
            value:{writeText:async()=>{throw new DOMException('Denied','NotAllowedError')}}}) && true""")
        copy.click()
        dialog = page.get_by_role("dialog", name="Copy AI Prompt")
        manual = dialog.locator("textarea").input_value(timeout=4000)
        check(f"{tag} denied permission offers the exact prompt for manual copy", manual == js(page, "()=>window.__td3LastPrompt") and dialog.locator("textarea").evaluate("e=>e.readOnly"))
        dialog.get_by_role("button", name="Close").click()
        js(page, "()=>{navigator.clipboard.writeText=async text=>{window.__copied=text}}")
        copy.click()
        page.wait_for_function("()=>!!window.__copied", timeout=4000)
        lp = js(page, "()=>window.__copied")
        check(f"{tag} clipboard receives the full prompt without blocking Paste", lp == manual and not dialog.is_visible())
        js(page, "()=>delete navigator.clipboard")
        check(f"{tag} ① Copy prompt → text starts with the skill name 'weekly-impact:' + manifest JSON", lp.startswith("weekly-impact:\n\n{") and '"assets"' in lp, lp[:80])
        page.locator('[data-td3-wpaste="wi"]').click(); settle(page, 400)
        check(f"{tag} ① Paste JSON ✓ opens the existing Weekly Impact paste sheet", cnt(page, ".wi-sheet") == 1)
        js(page, "()=>wiPasteClose()")
        page.evaluate("([w,b])=>{ window.firebase.__mockDb.__seedDoc(['users','testuid','weeklyImpact',w], b); wiStop(); wiStart(); }", [WEEK, T.P100_body()]); settle(page, 700)
        js(page, "()=>todayRefresh(true)"); settle(page, 300)
        check(f"{tag} ① data exists → Copy prompt / Paste JSON hidden · row auto ✓", cnt(page, '[data-td3-wk="wk_impact"] [data-td3-wprompt]') == 0 and done(page, "wk_impact") == "true")
        # ── 6 news per item ──
        seed_news(page)
        check(f"{tag} ③ edition present → no Copy prompt/Paste on ③ · sub '0/3 read'", cnt(page, '[data-td3-wk="wk_news"] [data-td3-wprompt]') == 0 and sub(page, "wk_news") == "0/3 read" and done(page, "wk_news") == "false", [sub(page, "wk_news")])
        weekend(page) if cnt(page, "[data-td3-wk]") == 0 else None
        page.locator('[data-td3-wgo="wk_news"]').click(); settle(page, 500)
        rows = js(page, "()=>[...document.querySelectorAll('[data-stk-row]')].map(e=>e.dataset.stkRow)")
        check(f"{tag} 6 news sheet: 3 items, each with its own ✓ toggle · filter Unread|All (default Unread) · 'Mark all read' · header '0/3 read'", len(rows) == 3 and cnt(page, "[data-stk-ck]") == 3 and js(page, "()=>document.querySelector('[data-stk-f=unread]').classList.contains('on')") and txt(page, "[data-stk-read]") == "Mark all read" and txt(page, "[data-stk-rc]") == "0/3 read", [rows, txt(page, "[data-stk-rc]")])
        check(f"{tag} 6 header 'Mark all read' stays on the title row (no wrap)", js(page, "()=>{ const h=document.querySelector('.stkBody .pbShH'), b=h.querySelector('[data-stk-read]'), t=h.querySelector('b'); return Math.abs(b.getBoundingClientRect().top - t.getBoundingClientRect().top) < 20 && h.scrollWidth <= h.clientWidth + 1; }"))
        page.locator('[data-stk-ck="AAA"]').click(); settle(page, 500)
        check(f"{tag} 6 tick one → sheet 1/3 · row hidden by the Unread filter", txt(page, "[data-stk-rc]") == "1/3 read" and cnt(page, '[data-stk-row="AAA"]') == 0 and cnt(page, "[data-stk-row]") == 2, txt(page, "[data-stk-rc]"))
        store = S(page, "stockNewsRead")
        check(f"{tag} 6 stored per item: stockNewsRead[edition] = {{readIds:[AAA]}}", store == {ED: {"readIds": ["AAA"]}}, store)
        check(f"{tag} 6 Weekend ③ shows 1/3 read · not ticked yet", sub(page, "wk_news") == "1/3 read" and done(page, "wk_news") == "false", sub(page, "wk_news"))
        page.locator('[data-stk-f="all"]').click(); settle(page, 300)
        faded = js(page, "()=>[...document.querySelectorAll('[data-stk-row]')].map(e=>[e.dataset.stkRow, e.classList.contains('rd'), getComputedStyle(e).opacity])")
        check(f"{tag} 6 filter All → 3 rows · the read one fades (opacity .5)", len(faded) == 3 and [f for f in faded if f[1]] == [["AAA", True, "0.5"]], faded)
        page.locator('[data-stk-ck="AAA"]').click(); settle(page, 400)
        check(f"{tag} 6 tap again = unread → 0/3 · store has no AAA", txt(page, "[data-stk-rc]") == "0/3 read" and S(page, "stockNewsRead")[ED]["readIds"] == [], S(page, "stockNewsRead"))
        page.locator('[data-stk-ck="BBB"]').click(); page.locator('[data-stk-ck="CCC"]').click(); settle(page, 400)
        page.locator('[data-stk-f="unread"]').click(); settle(page, 300)
        check(f"{tag} 6 2/3 read; Unread shows just the remaining one", txt(page, "[data-stk-rc]") == "2/3 read" and js(page, "()=>[...document.querySelectorAll('[data-stk-row]')].map(e=>e.dataset.stkRow)") == ["AAA"])
        page.locator("[data-stk-read]").click(); settle(page, 500)
        check(f"{tag} 6 Mark all read → 3/3 · 'All read ✓ · Show all' under Unread · button disabled", txt(page, "[data-stk-rc]") == "3/3 read" and cnt(page, "[data-stk-allread]") == 1 and "All read ✓ · Show all" in txt(page, "[data-stk-allread]") and js(page, "()=>document.querySelector('[data-stk-read]').disabled"), txt(page, "[data-stk-allread]"))
        page.locator("[data-stk-showall]").click(); settle(page, 300)
        check(f"{tag} 6 'Show all' → All filter, 3 rows", cnt(page, "[data-stk-row]") == 3 and js(page, "()=>document.querySelector('[data-stk-f=all]').classList.contains('on')"))
        check(f"{tag} 6 all read → Weekend ③ auto-ticks", done(page, "wk_news") == "true" and sub(page, "wk_news") == "3/3 read", sub(page, "wk_news"))
        js(page, "()=>stkCloseView()")
        # reload keeps state
        P44.reload_keep(page); js(page, "()=>{ window.stkLists = ()=>({wl:['AAA','BBB','CCC'], cand:[]}); }"); T.go_today(page); weekend(page)
        check(f"{tag} 6 reload keeps the read state (③ still done · 3/3)", done(page, "wk_news") == "true" and sub(page, "wk_news") == "3/3 read", [sub(page, "wk_news"), S(page, "stockNewsRead")])
        # legacy flag = all items read
        js(page, "()=>{ satSettingsWrite(stg=>{ stg.stockNewsRead = {'%s': true}; }); todayRefresh(true); }" % ED); settle(page, 500)
        check(f"{tag} 6 old edition-level read flag (true) → all items read (3/3) without rewriting", sub(page, "wk_news") == "3/3 read" and done(page, "wk_news") == "true" and S(page, "stockNewsRead") == {ED: True}, S(page, "stockNewsRead"))
        js(page, "()=>{ stkOpenView(); }"); settle(page, 400)
        page.locator('[data-stk-f="all"]').click(); settle(page, 300)
        page.locator('[data-stk-ck="BBB"]').click(); settle(page, 500)
        check(f"{tag} 6 un-tick from a legacy flag → expands to per-item (AAA, CCC stay read)", sorted(S(page, "stockNewsRead")[ED]["readIds"]) == ["AAA", "CCC"] and txt(page, "[data-stk-rc]") == "2/3 read", S(page, "stockNewsRead"))
        js(page, "()=>stkCloseView()")
        # ── 7 Daily line ──
        weekend(page) if False else None
        js(page, "()=>{ switchTab('today'); todayRefresh(true); }"); settle(page, 400)
        page.locator('[data-td3-tab="d"]').click(); settle(page, 400)
        ln = js(page, "()=>{ const e=document.querySelector('[data-td3-wnews]'); if(!e) return null; const cs=getComputedStyle(e), b=e.querySelector('button'); return {tag:e.tagName, txt:e.innerText.replace(/\\s+/g,' ').trim(), inCore:!!e.closest('[data-td3-panel=core],[data-ln4-find]'), nb:e.querySelectorAll('button').length, bt:b?b.innerText.trim():'', bw:b?getComputedStyle(b).borderTopStyle:'', border:cs.borderTopWidth, bg:cs.backgroundColor, dot:!!e.querySelector('.dot'), fs:cs.fontSize, tab:e.tabIndex, onclick:e.hasAttribute('onclick')}; }")
        check(f"{tag} 7 LR-F2: Weekly News = a To do row 'NEWS · Weekly News · n unread · Read ›' · only the Read › button is a button", ln and ln["tag"] == "DIV" and ln["txt"].replace("\n", " ") == "NEWS Weekly News · 1 unread Read ›" and ln["nb"] == 1 and ln["bt"] == "Read ›" and not ln["dot"] and not ln["onclick"], ln)
        page.locator("[data-td3-wnews] b, [data-td3-wnews]").first.click(position={"x": 8, "y": 6}); settle(page, 400)
        check(f"{tag} 7 tapping the text does nothing (sheet stays closed)", cnt(page, ".stk-sheet, .stk-panel") == 0)
        page.locator("[data-td3-wnews] button").click(); settle(page, 500)
        check(f"{tag} 7 the Read › pill opens the news sheet", cnt(page, ".stk-sheet, .stk-panel") == 1)
        js(page, "()=>stkCloseView()")
        page.focus("[data-td3-wnews] button"); page.keyboard.press("Enter"); settle(page, 400)
        check(f"{tag} 7 keyboard: Enter on the pill opens the sheet", cnt(page, ".stk-sheet, .stk-panel") == 1)
        check(f"{tag} 7 To do row text size (≤ 16.5px)", float(ln["fs"][:-2]) <= 16.5, ln["fs"])
        js(page, "()=>stkCloseView()")
        js(page, "()=>{ stkMarkRead('%s'); }" % ED); settle(page, 500)
        check(f"{tag} 7 all read → the line is hidden · no Watchlist-card/Plan-form news added", cnt(page, "[data-td3-wnews]") == 0 and cnt(page, "[data-wl-news],[data-plan-news]") == 0)
        # ── NS1 · Esc + click outside close the news panel/sheet ──
        js(page, "()=>{ satSettingsWrite(stg=>{ stg.stockNewsRead = {}; }); todayRefresh(true); }"); settle(page, 300)
        isopen = lambda: cnt(page, ".stk-panel, .stk-sheet") == 1
        js(page, "()=>stkOpenView()"); settle(page, 300)
        page.keyboard.press("Escape"); settle(page, 200)
        check(f"{tag} NS1 open → Esc closes", cnt(page, ".stk-panel, .stk-sheet") == 0 and not js(page, "()=>stkOpen"))
        js(page, "()=>stkOpenView()"); settle(page, 300)
        if w >= 900:
            page.mouse.click(60, 450)
        else:
            page.mouse.click(195, 30)   # backdrop above the sheet
        settle(page, 300)
        check(f"{tag} NS1 open → click outside closes", cnt(page, ".stk-panel, .stk-sheet") == 0)
        js(page, "()=>stkOpenView()"); settle(page, 300)
        page.locator('[data-stk-ck="AAA"]').click(); settle(page, 300)
        check(f"{tag} NS1 click ✓ inside → stays open", isopen())
        page.locator('[data-stk-f="all"]').click(); settle(page, 300)
        page.locator('[data-stk-f="unread"]').click(); settle(page, 300)
        check(f"{tag} NS1 click filter inside → stays open", isopen())
        page.locator('[data-stk-read]').click(); settle(page, 300)
        check(f"{tag} NS1 Mark all read inside → stays open", isopen())
        # sheet on top: Esc closes only the paste sheet
        js(page, "()=>stkOpenPaste()"); settle(page, 300)
        page.keyboard.press("Escape"); settle(page, 200)
        check(f"{tag} NS1 paste sheet on top → Esc closes only it, news stays", cnt(page, ".stk-psheet") == 0 and isopen())
        page.keyboard.press("Escape"); settle(page, 200)
        check(f"{tag} NS1 second Esc closes the news", cnt(page, ".stk-panel, .stk-sheet") == 0)
        # text field focus: first Esc blurs, second closes
        js(page, "()=>{ stkOpenView(); const h=document.getElementById('stkHost'); const i=document.createElement('input'); i.id='ns1in'; h.appendChild(i); i.focus(); }"); settle(page, 200)
        page.keyboard.press("Escape"); settle(page, 200)
        check(f"{tag} NS1 field focused → first Esc only blurs", isopen() and js(page, "()=>document.activeElement.id") != "ns1in")
        page.keyboard.press("Escape"); settle(page, 200)
        check(f"{tag} NS1 second Esc closes", cnt(page, ".stk-panel, .stk-sheet") == 0)
        # reopen 3x then one Esc
        for _ in range(3):
            js(page, "()=>stkOpenView()"); settle(page, 150)
        check(f"{tag} NS1 reopen 3× → exactly one panel/sheet", isopen())
        page.keyboard.press("Escape"); settle(page, 200)
        check(f"{tag} NS1 one Esc → closed, listener removed, no errors", cnt(page, ".stk-panel, .stk-sheet") == 0 and not js(page, "()=>stkOutsideOn") and not pe, pe[:2])
        page.mouse.click(60, 450); settle(page, 200)
        check(f"{tag} NS1 click after close does nothing (no errors)", not pe, pe[:2])
        # ── shots ──
        js(page, "()=>{ satSettingsWrite(stg=>{ stg.stockNewsRead = {'%s': {readIds:['AAA']}}; }); todayRefresh(true); }" % ED); settle(page, 400)
        weekend(page); js(page, "()=>document.querySelector('[data-td3-panel=week]').scrollIntoView({block:'start'})")
        C.shot(page, f"wk1-weekend-{w}.png", full=True)
        page.emulate_media(color_scheme="dark"); settle(page, 300)
        C.shot(page, f"wk1-weekend-dark-{w}.png", full=True)
        page.emulate_media(color_scheme="light")
        js(page, "()=>{ stkOpenView(); }"); settle(page, 400)
        C.shot(page, f"wk1-news-{w}.png")
        page.emulate_media(color_scheme="dark"); settle(page, 300)
        C.shot(page, f"wk1-news-dark-{w}.png")
        page.emulate_media(color_scheme="light")
        sx = js(page, "()=>document.documentElement.scrollWidth - innerWidth")
        check(f"{tag} no horizontal overflow (sheet open) · no console/page errors", sx <= 0 and not [x for x in ce if "Failed to load" not in x] and not pe, [sx, ce[:2], pe[:2]])
        js(page, "()=>stkCloseView()")
        T.go_today(page); weekend(page)
        if w == 390:
            # WK1fix: every row's text uses the width (no one-char-per-line wrap)
            wd = js(page, "()=>[...document.querySelectorAll('[data-wk2-card] [data-td3-wk]')].map(e=>{ const n=e.querySelector('.nm'); const r=n.getBoundingClientRect(); const lh=parseFloat(getComputedStyle(n).lineHeight)||16; return [e.dataset.td3Wk, Math.round(r.width), Math.round(r.height/lh), Math.round(e.getBoundingClientRect().width)]; })")
            check(f"{tag} WK1fix 390 the 3 step rows left in the port cards (WK2b: change_if · New ideas · Exec are inline in the Overview line): text block >= 55% of row width · no char-per-line wrap", len(wd) == 3 and all(x[1] >= 0.55 * x[3] and x[2] <= 8 for x in wd), wd)
            # WK1fix2: tag and first word of the title share the same line top (tag never alone on its own line)
            td = js(page, "()=>[...document.querySelectorAll('[data-wk2-card] [data-td3-wk]')].map(e=>{ const g=e.querySelector('[data-td3-gt]'); const x=e.querySelector('.td3-wtx'); const rg=g.getBoundingClientRect(); const rg2=document.createRange(); const tn=[...x.childNodes].find(n=>n.nodeType===3&&n.textContent.trim()); rg2.setStart(tn, tn.textContent.search(/\\S/)); rg2.setEnd(tn, tn.textContent.search(/\\S/)+1); const rc=rg2.getBoundingClientRect(); return [e.dataset.td3Wk, Math.round(rg.top), Math.round(rc.top), Math.round(rg.bottom), Math.round(rc.bottom)]; })")
            check(f"{tag} WK1fix2 390 the 3 card step rows: tag and first title word on the same line (overlapping vertical span)", len(td) == 3 and all(x[2] < x[3] and x[4] > x[1] and abs(x[1] - x[2]) <= 8 for x in td), td)
        check(f"{tag} no overflow on the Weekend list", T.ovf(page) <= 0, T.ovf(page))
    finally:
        b.close()


if __name__ == "__main__":
    with sync_playwright() as pw:
        for w, h in ((390, 844), (1440, 900)): tests(pw, w, h)
    bad = [r for r in results if not r[1]]
    print(f"\n{len(results) - len(bad)}/{len(results)} PASS")
    sys.exit(1 if bad else 0)
