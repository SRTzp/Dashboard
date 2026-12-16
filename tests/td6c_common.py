#!/usr/bin/env python3
"""TD6c — shared fixture: the Today screenshot SRTp reported (3 Do now · 1 Comp idea · 1 Comp planned · 2 Comp holding · Momentum planned + holding + 6 ideas · Satellite empty)."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import re1c_common as C
import re1d_common as K
from re1d_common import js
import lib_phase39 as P39

SHOTS = os.path.join(HERE, "..", "docs", "screenshots")


def doc_td6c():
    d = C.doc_c(mp_week=4)   # BL2 — the Momentum week limit is reached (4 entries this week) → the red pill in the Momentum header
    m = d["books"]["main"]
    m["trades"] = m["trades"] + [
        C.tr(id="tB", sym="PLTR", cur="USD", qty=36, entry=60, sl=55, sl0=55, posGroup="tB", date="2026-09-29"),     # Momentum holding, 3R (75) reached
        C.tr(id="tN", sym="NSTP", cur="USD", qty=20, entry=60, sl=55, sl0=55, posGroup="tN", date="2026-09-29"),     # Momentum holding, 0.2R above the stop
        C.tr(id="tG", sym="GOOGL", cur="USD", qty=15, entry=270, sl=250, sl0=250, posGroup="tG", date="2026-09-29"),
    ]
    return d


def cards_td6c():
    cs = C.cards()
    def hold(sym, tid, px, entry=60, stop=55, strat="W", qty=36, **kw):
        c = {"acct": "main", "ticker": sym, "market": "US", "strategy": strat, "status": "open", "trade_id": tid, "stopHistory": [], "lots": [{"n": 1, "px": entry, "qty": qty}], "plan": {"entry": entry, "stop": stop}, "px": px, "pxDate": "2026-10-01"}
        c.update(kw); return c
    cs["cB"] = hold("PLTR", "tB", 75.4)                        # 3R reached → Sell ⅓
    cs["cN"] = hold("NSTP", "tN", 56, qty=20)                  # 0.2R from the stop → Near stop
    cs["cG"] = hold("GOOGL", "tG", 262, entry=270, stop=250, qty=15, track="ladder")   # Compounder, homework not done → Homework ›
    cs["cA"]["track"] = "ladder"; cs["cA"]["px"] = 205; cs["cA"]["pxDate"] = "2026-10-01"   # AAPL → Compounder holding
    del cs["cL"]   # MSFT (3 lots) is not needed here
    cs["pC"] = {"acct": "main", "ticker": "CCC", "market": "US", "strategy": "W", "track": "ladder", "status": "plan", "px": 70.5, "pxDate": "2026-10-02", "plan": {"entry": 70, "stop": 64, "ready": True, "ps1": {"rows": [{"px": 70, "qty": 36}]}}}
    cs["pA"] = {"acct": "main", "ticker": "ANET", "market": "US", "strategy": "W", "status": "plan", "px": 130, "pxDate": "2026-10-01", "plan": {"entry": 135, "stop": 125, "ps1": {"rows": [{"px": 135, "qty": 20}]}}}
    return cs


MOM_IDEAS = [("ASML", 97, "XLK"), ("CRWD", 94, "XLK"), ("LLY", 91, "XLV"), ("COST", 88, "XLP"), ("UBER", 84, "XLC"), ("SHOP", 79, "XLK")]
COMP_IDEAS = [("SCC", "TH", -0.03)]


def seed_watch(page, mom=MOM_IDEAS, comp=COMP_IDEAS):
    items = []
    for t, rs, etf in mom:
        items.append({"ticker": t, "market": "US", "port": "core", "note": "", "industry": "", "sector_etf": etf, "added_at": "2026-09-01T00:00:00.000Z", "ladder_watch_set": True, "ladder_watch": False})
    for t, mk, vs in comp:
        items.append({"ticker": t + (".BK" if mk == "TH" else ""), "market": mk, "port": "core", "note": "", "industry": "", "added_at": "2026-09-01T00:00:00.000Z", "ladder_watch_set": True, "ladder_watch": True})
    page.evaluate("""(items)=>{ items.forEach(x=>window.firebase.__mockDb.__seedDoc(['users','testuid','watchlist',x.ticker], x)); wlStop(); wlStart(); }""", items)
    page.wait_for_timeout(500)
    set_px(page, mom, comp)


def set_px(page, mom=None, comp=None):
    """the prices job output is in memory only (pxAuto) — set it again after any save that reloads the book"""
    global _PX
    if mom is not None: _PX = (mom, comp)
    mom, comp = _PX
    js(page, """([mom, comp])=>{ mom.forEach(([t, rs])=>{ pxAuto[pxYSym({ticker:t, market:'US'})] = {rs:{rating:rs, last:100, offHigh:-0.05, line:'up'}}; });
      comp.forEach(([t, mk, vs])=>{ const tk = t + (mk === 'TH' ? '.BK' : ''); pxAuto[pxYSym({ticker:tk, market:mk})] = {rs:{last:100 * (1 + vs), ma200:100, vsMa:vs}}; }); re1Cache = {}; todayRefresh(true); }""", [[[t, rs] for t, rs, e in mom], [[t, mk, vs] for t, mk, vs in comp]])
    page.wait_for_timeout(300)


_PX = (MOM_IDEAS, COMP_IDEAS)


def open_today(pw, w=1440, h=900, watch=True, full=False):
    """full=False = SRTp's screenshot (Comp: 2 holding · 1 planned · 1 idea · Mom: 6 ideas only · Sat empty); full=True adds Mom holding / ordered / planned rows (every row type)"""
    cs = cards_td6c()
    if not full:
        for k in ("cB", "cN", "cP", "pA"): cs.pop(k, None)
    b, page, ce, pe = K.launch(pw, w, h, d=doc_td6c(), c=cs)
    js(page, "()=>{ serverConfirmed = true; stateFromServer = true; if(acctActive !== 'main') acctSwitch('main'); td3SetMode('d'); td6bMkt = false; re1Cache = {}; todayRefresh(true); }")
    page.wait_for_timeout(450)
    if watch: seed_watch(page)
    return b, page, pe


def setplan(page, comp="pullback", mom="riskoff", sat=(("XAUUSD", "up"), ("BTCUSD", "down")), big=None, notes=("", "", "")):
    js(page, """([comp, mom, sat, big, notes])=>{ td6Draft = null;
      td6PortsWrite(wpWeekKey(), c=>{ c.comp = {stance:comp, note:notes[0]}; c.mom = {stance:mom, sectors:['XLP','XLRE','XLC'], note:notes[1]}; c.sat = {assets:sat.map(a=>({k:a[0], dir:a[1]})), big:big, note:notes[2]}; c.saved = true;
        c.regime = {comp:td6DefStance('comp'), mom:td6DefStance('mom')}; });
      todayRefresh(true); }""", [comp, mom, [list(a) for a in sat], big, list(notes)])
    page.wait_for_timeout(700)
    set_px(page)
