#!/usr/bin/env python3
"""MV1 — A Move to Core / Move to Momentum (⋯ menu) · B Screen desktop without the Company column + short-name tooltip · C one dark button per area (docs/briefs/MV1-brief.md).
Run: python3 tests/run_tests_mv1.py   (MV1_SHOTS=1 writes docs/screenshots/mv1-*.png)"""
from watch_restore import restore_watch
import sys, os
from playwright.sync_api import sync_playwright
from re1d_common import js, check, results
import lr5_common as C
import rs2a_common as R

HERE = os.path.dirname(os.path.abspath(__file__))
SHOTS = os.path.join(HERE, "..", "docs", "screenshots")


def shot(page, name, **kw):
    if os.environ.get("MV1_SHOTS"):
        os.makedirs(SHOTS, exist_ok=True); page.wait_for_timeout(120); page.screenshot(path=os.path.join(SHOTS, "mv1-%s.png" % name), **kw)


def watch(pw, w, h=900):
    b, page, pe = C.open_watch(pw, w, h)
    restore_watch(page, 'stockTable', 'screenWorkbench')
    js(page, "()=>{ switchTab('watch'); wlSetView('wl'); }"); page.wait_for_timeout(500)
    return b, page, pe


def trk(page, s): return js(page, "(s)=>wl1TrkOf(wlItemOf(s))", s)
def menu(page, s):
    js(page, "(s)=>{ wlOpen(s, ''); ltMenuToggle(s); }", s); page.wait_for_timeout(250)
def mv(page): return js(page, "()=>{ const e = document.querySelector('[data-lr5-det] [data-mv1-move]'); return e ? {t:e.innerText.replace(/\\s+/g,' ').trim(), off:e.getAttribute('aria-disabled') === 'true', why:e.dataset.mv1Off || '', to:e.dataset.mv1Move} : null; }")
def toast(page): return js(page, "()=>{ const e = document.querySelector('[data-ux3-toast]'); return e ? e.innerText.replace(/\\s+/g,' ').trim() : ''; }")
def doc(page, s): return js(page, "(s)=>wlCol().doc(s).get().then(d=>d.data())", s)


def part_a(pw, w):
    tag = "[A %d]" % w
    b, page, pe = watch(pw, w)
    restore_watch(page, 'stockTable', 'screenWorkbench')
    try:
        # seed: GE gets Focus + a note; AVGO is Planned, AAPL Holding; BRK pair for the duplicate rule
        js(page, "()=>{ const col = wlCol(); col.doc('GE').update({focus:true, note:'keep me'}); col.doc('BRK-B').set({ticker:'BRK-B', market:'US', port:'core', note:'', added_at:'2026-10-01T00:00:00Z', exch:'NYSE'}); col.doc('BRK.B').set({ticker:'BRK.B', market:'US', port:'core', note:'', added_at:'2026-10-01T00:00:00Z', exch:'NYSE', ladder_watch:true, ladder_watch_set:true}); }"); page.wait_for_timeout(500)
        menu(page, "GE")
        # Exercise the real temporary anchor while the menu is open.
        with page.expect_download(timeout=5000) as download:
            js(page, "()=>bkTriggerDownload('{}', 'offline-menu-test.json')")
        check(f"{tag} backup download keeps the Watch menu open",
              download.value.suggested_filename == 'offline-menu-test.json' and
              js(page, "()=>wlMenu==='GE' && !!document.querySelector('[data-bk-download][aria-hidden=true][tabindex=\"-1\"]')"))
        m = mv(page)
        check(f"{tag} 1 Momentum No-plan stock: item 'Move to Core' + 'Keeps notes, homework and alerts'", m and m["t"] == "Move to Core Keeps notes, homework and alerts" and not m["off"], m)
        order = js(page, "()=>[...document.querySelectorAll('[data-lr5-det] .ltMenu > *')].map(e=>e.getAttribute('role') === 'separator' ? '|' : (e.innerText || '').split('\\n')[0].trim())")
        ie, im, ia = order.index("Edit"), order.index("Move to Core"), order.index("Archive…")
        check(f"{tag} 1 order: Edit → Move to … → … → divider → Archive (Remove)", ie < im < ia and order[ia - 1] == "|", order)
        if w <= 600:
            g = js(page, "()=>{ const e = document.querySelector('[data-lr5-det] .ltMenu'), r = e.getBoundingClientRect(); return {pos:getComputedStyle(e).position, bottom:Math.round(window.innerHeight - r.bottom), w:Math.round(r.width), rows:[...e.querySelectorAll('[role=menuitem]')].map(x=>Math.round(x.getBoundingClientRect().height))}; }")
            check(f"{tag} 1 phone: ⋯ is a bottom sheet, full width, every row >= 44px", g["pos"] == "fixed" and g["bottom"] <= 1 and g["w"] >= w - 2 and min(g["rows"]) >= 44, g)
            shot(page, "move-menu-390", full_page=False)
        else:
            shot(page, "move-menu", full_page=False)
        # blocked rows
        for s, why in (("AAPL", "Holding"), ("AVGO", "Planned")):
            menu(page, s); m = mv(page)
            check(f"{tag} 2 {why} ({s}): grey, not clickable, 'Has a plan · change it in Plan ›'", m and m["off"] and m["why"] == "plan" and m["t"] == "Move to Core Has a plan · change it in Plan ›", m)
            js(page, "()=>document.querySelector('[data-lr5-det] [data-mv1-move]').click()"); page.wait_for_timeout(200)
            check(f"{tag} 2 {s}: clicking the grey item changes nothing", trk(page, s) == "winner" and not toast(page))
            if s == "AVGO":
                if w <= 600: shot(page, "move-blocked-390", full_page=False)
                menu(page, s) if not js(page, "()=>!!document.querySelector('[data-lr5-det] [data-mv1-plan]')") else None
                js(page, "()=>document.querySelector('[data-lr5-det] [data-mv1-plan]').click()"); page.wait_for_timeout(500)
                check(f"{tag} 2 'Plan ›' opens that stock's plan (Plan tab)", js(page, "()=>activeTab") == "plan", js(page, "()=>activeTab"))
                js(page, "()=>{ switchTab('watch'); wlSetView('wl'); }"); page.wait_for_timeout(400)
        # duplicate
        menu(page, "BRK-B"); m = mv(page)
        check(f"{tag} 3 ticker already in Core → grey 'Already in Core'", m and m["off"] and m["why"] == "dup" and m["t"].endswith("Already in Core"), m)
        # move GE
        js(page, "()=>wlOpen('GE', '')"); page.wait_for_timeout(200)
        before = js(page, "()=>wlRowsView().rows.map(r=>r.sym)"); i = before.index("GE"); exp = before[i + 1] if i + 1 < len(before) else before[i - 1]
        menu(page, "GE")
        js(page, "()=>document.querySelector('[data-lr5-det] [data-mv1-move]').click()"); page.wait_for_timeout(500)
        d = doc(page, "GE")
        check(f"{tag} 4 one tap, no confirm: GE is Compounder now (one field + movedAt)", trk(page, "GE") == "ladder" and d.get("ladder_watch") is True and isinstance(d.get("movedAt"), str) and len(d["movedAt"]) > 10, d)
        check(f"{tag} 4 toast 'Moved GE to Core · Undo'", toast(page) == "Moved GE to Core Undo", toast(page))
        check(f"{tag} 4 no dialog opened", js(page, "()=>!document.querySelector('[data-ux3-dlg]')"))
        check(f"{tag} 4 stays on Momentum and selects the next row ({exp})", js(page, "()=>wl1Trk") == "winner" and js(page, "()=>wlSel") == exp, [js(page, "()=>wlSel"), exp])
        check(f"{tag} 4 GE left the Momentum list", "GE" not in js(page, "()=>wlRowsView().rows.map(r=>r.sym)"))
        check(f"{tag} 4 Focus + note + homework survive (same doc)", d.get("focus") is True and d.get("note") == "keep me" and bool((d.get("hw") or {}).get("doneAt")) and js(page, "()=>wlItemOf('GE').focus") is True)
        if w > 600: shot(page, "move-toast", full_page=False)
        js(page, "()=>document.querySelector('[data-ux3-undo]').click()"); page.wait_for_timeout(500)
        d = doc(page, "GE")
        check(f"{tag} 5 Undo: GE is back in Momentum with Focus + note, same doc", trk(page, "GE") == "winner" and d.get("ladder_watch") is False and d.get("focus") is True and d.get("note") == "keep me" and "GE" in js(page, "()=>wlRowsView().rows.map(r=>r.sym)"), d)
        # Compounder → Momentum
        js(page, "()=>wl1TrkSet('ladder')"); page.wait_for_timeout(300)
        menu(page, "COST"); m = mv(page)
        check(f"{tag} 6 Core: item reads 'Move to Momentum · Stock'", m and m["t"] == "Move to Momentum · Stock Keeps notes, homework and alerts" and not m["off"], m)
        js(page, "()=>document.querySelector('[data-lr5-det] [data-mv1-move]').click()"); page.wait_for_timeout(500)
        check(f"{tag} 6 COST moved to Momentum · toast · stays on Core", trk(page, "COST") == "winner" and toast(page) == "Moved COST to Momentum · Stock Undo" and js(page, "()=>wl1Trk") == "ladder", toast(page))
        js(page, "()=>document.querySelector('[data-ux3-undo]').click()"); page.wait_for_timeout(400)
        check(f"{tag} 6 Undo puts COST back in Compounder", trk(page, "COST") == "ladder")
        # toast closes by itself after 6 s
        js(page, "()=>{ wl1TrkSet('winner'); }"); page.wait_for_timeout(200)
        menu(page, "PLTR"); js(page, "()=>document.querySelector('[data-lr5-det] [data-mv1-move]').click()"); page.wait_for_timeout(400)
        page.wait_for_timeout(6300)
        check(f"{tag} 7 toast is gone after 6 s", toast(page) == "", toast(page))
        check(f"{tag} no page errors", not pe, pe)
    finally:
        b.close()


def imp_state(page):
    return js(page, "()=>{ const q = s=>{ const e = document.querySelector(s); return e ? e.innerText.replace(/\\s+/g, ' ').trim() : ''; }; return {n:q('[data-wl1-n-new]'), inn:q('[data-wl1-n-in]'), skip:q('[data-wl1-n-skip]'), list:q('[data-wl1-imp-list]'), err:q('[data-wl1-imp-err]'), btn:q('[data-wl1-imp-add]'), dis:!!(document.getElementById('wl1ImpAdd') || {}).disabled}; }")


def part_d(pw, w):
    tag = "[D %d]" % w
    b, page, pe = watch(pw, w)
    restore_watch(page, 'stockTable', 'screenWorkbench')
    try:
        js(page, "()=>window.firebase.__mockDb.__seedDoc(['users','testuid','rs2','latest'], {asOf:'2026-11-18', n:3, rows:[{t:'NVDA', r:99},{t:'AMD', r:90},{t:'TSLA', r:80}]})"); page.wait_for_timeout(100)
        js(page, "()=>{ rs2.rows = [{t:'NVDA'},{t:'AMD'},{t:'TSLA'},{t:'PLTR'}]; rs2.at = Date.now(); rs2.state = 'ok'; wl1ImpOpen(); }"); page.wait_for_timeout(300)
        ph = js(page, "()=>document.querySelector('[data-wl1-imp-text]').placeholder + ' | ' + document.querySelector('.wl1-up').innerText + ' | ' + document.querySelector('[data-wl1-imp-file]').accept")
        hd = js(page, "()=>[document.querySelector('.wl1-imph b').innerText, getComputedStyle(document.getElementById('wl1ImpAdd')).backgroundColor]")
        check(f"{tag} 0 sheet title 'Add stocks' · Add button is dark (same as .pri)", hd[0] == "Add stocks" and hd[1] == "rgb(20, 22, 26)", hd)
        check(f"{tag} 1 placeholder + upload label + accept .txt/.csv", ph.startswith("NVDA, PTT.BK — or paste the TradingView export | upload .txt / .csv") and ".csv" in ph, ph)

        def typed(txt):
            page.fill("[data-wl1-imp-text]", txt); page.wait_for_timeout(150); return imp_state(page)
        r = typed("NVDA")
        check(f"{tag} 2 'NVDA' -> 1 new US · button 'Add 1 to Momentum · Stock'", r["n"] == "1" and "NVDA" in r["list"] and r["btn"] == "Add 1 to Momentum · Stock" and "not in the US list" not in r["list"], r)
        r = typed("PTT.BK")
        mk = js(page, "()=>{ const R = wl1ParseTv('PTT.BK', 'winner'); return [R.items[0].market, R.items[0].ticker, R.items[0].exch]; }")
        check(f"{tag} 2 'PTT.BK' -> TH (SET)", r["n"] == "1" and mk == ["TH", "PTT.BK", "SET"], [r, mk])
        r = typed("nvda, amd\nNASDAQ:TSLA")
        check(f"{tag} 2 'nvda, amd + NASDAQ:TSLA' -> 3 (AMD already in Watch -> 2 new + 1 already in)", r["n"] == "2" and r["inn"] == "1" and "AMD" in r["list"] and "already in" in r["list"], r)
        r = typed("SET:PTT nasdaq:nvda")
        check(f"{tag} 2 'SET:PTT nasdaq:nvda' (space split, EX:SYM) -> 2 new", r["n"] == "2" and "SET:PTT" in r["list"], r)
        r = typed("GE")
        check(f"{tag} 2 existing ticker -> 'already in', Add disabled", r["inn"] == "1" and r["n"] == "0" and r["dis"], r)
        r = typed("$$$")
        check(f"{tag} 2 '$$$' -> skipped with a reason", r["skip"] == "1" and "skipped" in r["list"] and r["dis"], r)
        r = typed("ZZZ")
        check(f"{tag} 3 plain US ticker not in the Screen list: amber hint, still addable", "not in the US list · check spelling" in r["list"] and r["n"] == "1" and not r["dis"], r)
        r = typed("NVDA")
        check(f"{tag} 3 a ticker that is in the Screen list has no hint", "check spelling" not in r["list"], r)
        # old format unchanged
        old = "###CANDIDATE,NASDAQ:AAPL,###WATCHLIST,SET:HANA,NASDAQ:NVDA,NASDAQ:AMD,LSE:VOD,NASDAQ:NVDA"
        r = typed(old)
        check(f"{tag} 4 old ###WATCHLIST text: same result (HANA + NVDA new, AMD in, LSE skipped, 1 ignored)", r["n"] == "2" and r["inn"] == "1" and r["skip"] == "1" and "ignored" in r["list"] and "exchange not supported" in r["list"], r)
        r = typed("###WATCHLIST,AAPLX")
        check(f"{tag} 4 old text without EX: still 'needs EXCHANGE:SYMBOL' (skipped, not a US ticker)", "no exchange" in r["list"], r)
        r = typed("###OTHER,NASDAQ:AAPL")
        check(f"{tag} 4 old text without a WATCHLIST section: 'No WATCHLIST section found'", r["err"] == "No WATCHLIST section found", r)
        # CSV
        js(page, "()=>wl1ImpTrk('ladder')"); page.wait_for_timeout(100)
        page.set_input_files("[data-wl1-imp-file]", os.path.join(HERE, "fixtures", "tv-screener.csv")); page.wait_for_timeout(500)
        r = imp_state(page)
        check(f"{tag} 5 CSV fixture: 7 new + 1 already in (AMD) · quoted commas OK · button 'Add 7 to Core'", r["n"] == "7" and r["inn"] == "1" and r["btn"] == "Add 7 to Core" and "ADI" in r["list"] and "Analog" not in r["list"], r)
        if w > 600: shot(page, "add-csv", full_page=False)
        else: shot(page, "add-csv-390", full_page=False)
        cases = js(page, r"""()=>{ const g = (t)=>{ const R = wl1ParseCsv(t, 'winner'); return R.err || R.items.map(x=>x.tok + '/' + x.market).join(',') + '|' + R.skipped.length; };
          return [g('\ufeffSymbol,Exchange,Name\r\n"NVDA","NASDAQ",x\r\n'), g('Ticker\nNASDAQ:TSLA\nPTT.BK\n'), g('symbol,exchange\nHANA,SET\n'), g('Name,Price\nfoo,1\n'), g('Description,Symbol\n"A, B",ZZ9\n')]; }""")
        check(f"{tag} 5 CSV: BOM + quotes + Exchange column · Ticker header · EX:SYM value · SET exchange · missing column -> error",
              cases == ["NASDAQ:NVDA/US|0", "NASDAQ:TSLA/US,PTT.BK/TH|0", "SET:HANA/TH|0", "No Symbol column found in this CSV", "ZZ9/US|0"], cases)
        page.set_input_files("[data-wl1-imp-file]", {"name": "bad.csv", "mimeType": "text/csv", "buffer": b"Name,Price\nfoo,1\n"}); page.wait_for_timeout(400)
        r = imp_state(page)
        check(f"{tag} 5 CSV without Symbol column: error 'No Symbol column found in this CSV' · Add disabled", r["err"] == "No Symbol column found in this CSV" and r["dis"], r)
        # typed shot + apply
        js(page, "()=>wl1ImpOpen()"); page.wait_for_timeout(300)
        page.fill("[data-wl1-imp-text]", "NVDA, ptt.bk\nnasdaq:tsla, zzz"); page.wait_for_timeout(200)
        shot(page, "add-typed" + ("-390" if w <= 600 else ""), full_page=False)
        page.click("[data-wl1-imp-add]"); page.wait_for_timeout(600)
        have = js(page, "()=>['NVDA','PTT.BK','TSLA','ZZZ'].map(t=>{ const i = wlItemOf(t); return i ? [i.market, i.exch, i.ladder_watch] : null; })")
        check(f"{tag} 6 Add writes the typed tickers (US / TH / EX:SYM / unknown-list ticker), Momentum, no plan", have == [["US", "", False], ["TH", "SET", False], ["US", "NASDAQ", False], ["US", "", False]], have)
        check(f"{tag} no page errors", not pe, pe)
    finally:
        b.close()


def long_rows():
    rows = R.rows()
    nm = {"APP": "AppLovin Corporation Class A Common Stock", "CRDO": "Credo Technology Group Holding Ltd Ordinary Shares", "HOOD": "Robinhood Markets, Inc. Class A Common Stock", "GE": "GE Aerospace Common Stock"}
    for r in rows:
        if r["t"] in nm: r["n"] = nm[r["t"]]
    rows.append(dict(rows[0], t="CLS", n="Celestica Inc. Common Shares", i="Electronic Components", s="Technology"))
    rows.append(dict(rows[0], t="TSM", n="Taiwan Semiconductor Manufacturing Company Ltd. American Depositary Shares", i="Semiconductors", s="Technology", e="NYSE"))
    return rows


def part_b(pw):
    tag = "[B 1440]"
    b, page, pe, ce = R.open_screen(pw, 1440, 900, data=long_rows())
    restore_watch(page, 'stockTable', 'screenWorkbench')
    try:
        names = js(page, "()=>[['AppLovin Corporation Class A Common Stock'],['Celestica Inc. Common Shares'],['Robinhood Markets, Inc. Class A Common Stock'],['Taiwan Semiconductor Manufacturing Company Ltd. American Depositary Shares'],['Credo Technology Group Holding Ltd Ordinary Shares'],['GE Aerospace Common Stock'],['NVIDIA'],[''],['Vodafone Group PLC'],['Acme Group Holdings, Inc.'],['Inc.']].map(a=>rs2ShortName(a[0]))")
        check(f"{tag} 1 short names: APP · CLS · HOOD · an ADR · an 'Ordinary Shares' name · 'Common Stock' · plain · empty",
              names == ["AppLovin", "Celestica", "Robinhood Markets", "Taiwan Semiconductor Manufacturing Company", "Credo Technology Group Holding", "GE Aerospace", "NVIDIA", "", "Vodafone", "Acme", "Inc."], names)
        js(page, "()=>{ rs2.q = ''; renderWatchlist(); }"); page.wait_for_timeout(300)
        cols = js(page, "()=>{ const r = document.querySelector('[data-rs2-row]'), h = document.querySelector('[data-rs2-th-row]'); const n = e=>getComputedStyle(e).gridTemplateColumns.split(' ').length; return {row:n(r), head:n(h), nm:getComputedStyle(r.querySelector('.c-stock .nm')).display, th:[...h.children].map(c=>c.innerText.trim())}; }")
        check(f"{tag} 2 no Company column: Ticker header, name hidden, columns match header", cols["nm"] == "none" and cols["th"][1].lower() == "ticker" and cols["row"] == cols["head"], cols)
        g = js(page, "()=>{ const r = document.querySelector('[data-rs2-row]'); return [...r.children].filter(c=>getComputedStyle(c).display !== 'none' && !c.classList.contains('l2')).map(c=>Math.round(c.getBoundingClientRect().width)); }")
        check(f"{tag} 2 Ticker column is narrow (<=90px), Sector column wider than before", g[1] <= 90 and g[2] >= 112, g)
        cut = js(page, "()=>[...document.querySelectorAll('[data-rs2-row] .c-sec .sec .nm')].filter(e=>e.scrollWidth > e.clientWidth + 1).length")
        check(f"{tag} 2 sector text is not cut with '…' in any row", cut == 0, cut)
        # tooltip on hover
        for sym, exp in (("HOOD", "Robinhood Markets"), ("CLS", "Celestica"), ("APP", "AppLovin")):
            js(page, "(q)=>{ rs2.q = q; renderWatchlist(); }", sym); page.wait_for_timeout(250)
            row = page.locator('[data-rs2-row][data-sym="%s"]' % sym).first
            row.hover(); page.wait_for_timeout(150)
            tip = js(page, "(s)=>{ const e = document.querySelector('[data-rs2-row][data-sym=\"'+s+'\"] .c-stock'); const c = getComputedStyle(e, '::after'); return {content:c.content, bg:c.backgroundColor}; }", sym)
            check(f"{tag} 3 hover {sym}: dark tooltip '{exp}'", tip["content"] == '"%s"' % exp and tip["bg"] == "rgb(20, 22, 26)", tip)
            if sym == "HOOD": js(page, "()=>{ rs2.q = ''; renderWatchlist(); }"); page.wait_for_timeout(250); page.locator('[data-rs2-row][data-sym="HOOD"]').first.hover(); page.wait_for_timeout(150); shot(page, "screen", full_page=False)
        # keyboard focus shows it too
        js(page, "()=>{ rs2.q = ''; renderWatchlist(); }"); page.wait_for_timeout(250)
        page.locator('[data-rs2-row][data-sym="HOOD"] input[type=checkbox]').first.focus(); page.mouse.move(5, 5); page.wait_for_timeout(120)
        c = js(page, "()=>getComputedStyle(document.querySelector('[data-rs2-row][data-sym=\"HOOD\"] .c-stock'), '::after').content")
        check(f"{tag} 3 keyboard focus on the row shows the tooltip too", c == '"Robinhood Markets"', c)
        # not shown when not hovered
        c0 = js(page, "()=>getComputedStyle(document.querySelector('[data-rs2-row][data-sym=\"APP\"] .c-stock'), '::after').content")
        check(f"{tag} 3 no tooltip on rows that are not hovered", c0 in ("none", "normal"), c0)
        # search still matches company names
        js(page, "(q)=>{ rs2.q = q; renderWatchlist(); }", "ROBINHOOD"); page.wait_for_timeout(250)
        syms = js(page, "()=>[...document.querySelectorAll('[data-rs2-row]')].map(r=>r.dataset.sym)")
        check(f"{tag} 4 search 'robinhood' still finds HOOD by company name", syms == ["HOOD"], syms)
        js(page, "()=>{ rs2.q = ''; rs2Pick('HOOD'); }"); page.wait_for_timeout(300)
        dn = js(page, "()=>{ const e = document.querySelector('[data-rs2-dname]'); return e ? e.innerText : ''; }")
        check(f"{tag} 5 stock panel header uses the short name", dn.startswith("Robinhood Markets · ") and "Class A" not in dn, dn)
        check(f"{tag} no page errors", not pe, pe)
    finally:
        b.close()
    tag = "[B 1099]"
    b, page, pe, ce = R.open_screen(pw, 1099, 900, data=long_rows())
    restore_watch(page, 'stockTable', 'screenWorkbench')
    try:
        d = js(page, "()=>getComputedStyle(document.querySelector('[data-rs2-row] .c-stock .nm')).display")
        check(f"{tag} below 1100 nothing changes: the name column is still there", d != "none", d)
    finally:
        b.close()
    tag = "[B 390]"
    b, page, pe, ce = R.open_screen(pw, 390, 844, data=long_rows())
    restore_watch(page, 'stockTable', 'screenWorkbench')
    try:
        r = js(page, "()=>{ const r = document.querySelector('[data-rs2-row][data-sym=\"HOOD\"]') || document.querySelector('[data-rs2-row]'); const l2 = r.querySelector('.l2 .t'); return {cols:getComputedStyle(r).gridTemplateColumns.split(' ').length, l2:l2.innerText, ws:getComputedStyle(l2).whiteSpace, after:getComputedStyle(r.querySelector('.c-stock'), '::after').content, nm:getComputedStyle(r.querySelector('.c-stock .nm')).display, th:getComputedStyle(document.querySelector('[data-rs2-th-row]')).display}; }")
        check(f"{tag} phone: same 2-column row, line 2 = short name · sector (wraps, no '…'), no tooltip, header hidden", r["cols"] == 2 and "Class A" not in r["l2"] and r["l2"].startswith("Robinhood Markets") and r["ws"] == "normal" and r["after"] in ("none", "normal") and r["nm"] == "none" and r["th"] == "none", r)
        check(f"{tag} no horizontal scroll", js(page, "()=>document.documentElement.scrollWidth <= document.documentElement.clientWidth + 1"))
        shot(page, "screen-390", full_page=False)
    finally:
        b.close()


def pri_audit(pw, w):
    """C — visible dark buttons per area, on the main stock screens."""
    tag = "[C %d]" % w
    COUNT = "()=>{ const vis = e=>{ const r = e.getBoundingClientRect(), cs = getComputedStyle(e); return r.width > 0 && r.height > 0 && cs.visibility !== 'hidden' && cs.display !== 'none' && cs.backgroundColor === 'rgb(20, 22, 26)'; }; return [...document.querySelectorAll('.pri, .ui-btn-pri')].filter(vis).map(e=>(e.innerText || '').replace(/\\s+/g, ' ').trim().slice(0, 28) + '|' + (e.closest('[data-lr5-det]') ? 'detail' : e.closest('.wlList, .wlListBody') ? 'list' : 'page')); }"
    out = {}
    b, page, pe = watch(pw, w)
    restore_watch(page, 'stockTable', 'screenWorkbench')
    try:
        for s in ("GE", "PLTR", "AAPL", "AVGO"):
            js(page, "(s)=>{ wlOpen(s, ''); }", s); page.wait_for_timeout(350)
            out["Watch detail " + s] = js(page, COUNT)
            det = [x for x in out["Watch detail " + s] if x.endswith("|detail")]
            check(f"{tag} Watch detail {s}: dark button in the panel is only 'Make plan ›' (Homework ›, Open plan › are white)", all(x.startswith("Make plan") for x in det), det)
            lst = [x for x in out["Watch detail " + s] if x.endswith("|list")]
            check(f"{tag} Watch detail {s}: list row Make plan › is {'dark (phone: no panel)' if w <= 600 else 'white (panel visible)'}", (len(lst) == 0), lst)
            if s == "GE": shot(page, "dark-watch" + ("-390" if w <= 600 else ""), full_page=False)
        js(page, "()=>wlOpen('PLTR','')"); page.wait_for_timeout(200)
        js(page, "()=>{ wl5Full('PLTR','sum'); }"); page.wait_for_timeout(300)
        out["Watch full thesis PLTR"] = js(page, COUNT)
    finally:
        b.close()
    for k, v in out.items(): print("  C%d %s: %s" % (w, k, v))
    return out


if __name__ == "__main__":
    with sync_playwright() as pw:
        part_a(pw, 1440); part_a(pw, 390)
        part_b(pw)
        part_d(pw, 1440); part_d(pw, 390)
        for w in (1440, 390): pri_audit(pw, w)
    bad = [r for r in results if not r[1]]
    print("\n%d checks, %d failed" % (len(results), len(bad)))
    sys.exit(1 if bad else 0)
