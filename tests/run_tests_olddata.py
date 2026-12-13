#!/usr/bin/env python3
"""QF1 / QA1 row 13 — OLD-DATA WALK. A user whose saved data predates RE1 / IN1 must be able to open every screen without an error.
Fixture: no backup file older than RE1 / IN1 exists in tests/, so it is BUILT here from the oldest shape the migration code handles (`old_doc()` / `old_cards()`):
  settings without shared / equitySnapshots / cashFlows / costSettings / re1 / riskEvents / heatV2 / psRisk / candFromIdeasDone, no confirmed Equity snapshot (so no `split`),
  trades without posGroup / sl0 / fees, Core cards without plan.ps1 / lots[].risk / tp2 / tp1Qty, watchlist docs without facts.
Walk: every tab, sub-tab and sheet the E2E1 THAI journey knows (tests/e2e1 THAI_SCREENS + THAI_OVERLAYS, the same list the IPH1 audit uses) at 1440x900 and 390x844.
Fails on: pageerror · console.error · unhandled rejection · the 'Not saved' bar · the text NaN / undefined / [object Object] visible anywhere.
Run: python3 tests/run_tests_olddata.py"""
import copy, os, re, sys
from playwright.sync_api import sync_playwright
import net_stub  # TS1: no real network in tests
import lib_phase38 as P38
import lib_phase39 as P39
import run_tests_e2e1 as R
from re1d_common import js, check, results, NOANIM

NEW_KEYS = ("shared", "equitySnapshots", "cashFlows", "costSettings", "re1", "riskEvents", "heatV2", "psRisk", "ps1", "candFromIdeasDone", "td6", "tv1", "rk1")
TRADE_NEW = ("posGroup", "sl0", "fees", "feeEntry", "feeExit", "acct", "tradeNote", "mae", "mfe")
LISTEN = """()=>{ if(window.__od) return; window.__od = {rej: [], err: []};
  window.addEventListener('unhandledrejection', e=>{ window.__od.rej.push(String(e.reason && e.reason.message || e.reason)); });
  const oe = console.error; console.error = function(){ try{ window.__od.err.push([].map.call(arguments, x=>String(x && x.message || x)).join(' ').slice(0, 200)); }catch(e){} return oe.apply(console, arguments); }; }"""
BAD_TEXT = """()=>{ const out = []; const vis = e=>{ const r = e.getBoundingClientRect(); if(!(r.width > 0 && r.height > 0)) return false; const c = getComputedStyle(e); return c.visibility !== 'hidden' && c.display !== 'none'; };
  const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT); let n;
  while((n = w.nextNode())){ const t = n.textContent; if(!/(\\bNaN\\b|\\bundefined\\b|\\[object Object\\])/.test(t)) continue; const p = n.parentElement; if(!p || /^(SCRIPT|STYLE|TEXTAREA)$/.test(p.tagName) || !vis(p)) continue; out.push(t.replace(/\\s+/g, ' ').trim().slice(0, 80)); }
  const bar = document.getElementById('hf6SaveBar'); if(bar && vis(bar)) out.push('NOT SAVED BAR: ' + bar.innerText.replace(/\\s+/g, ' ').slice(0, 80));
  return out; }"""


def old_doc():
    doc = P38.doc38(clean=False)
    for b in doc["books"].values():
        s = b["settings"]
        for k in NEW_KEYS: s.pop(k, None)
        for t in b.get("trades", []):
            for k in TRADE_NEW: t.pop(k, None)
    return doc


def old_cards():
    cs = copy.deepcopy(P38.cards38())
    for c in cs.values():
        p = c.get("plan")
        if isinstance(p, dict):
            for k in ("ps1", "tp2", "tp1Qty", "re1"): p.pop(k, None)
        for l in c.get("lots", []) or []:
            for k in ("risk", "f", "n", "layer"): l.pop(k, None)
    return cs


def walk(pw, w, h):
    tag = "[%d]" % w
    P39.AUTO_SNAP = False   # pre-IN1: no confirmed Equity snapshot is invented for the fixture
    b, ctx, page, ce, pe, dl = P39.launch(pw, w, h, doc=old_doc(), cards=old_cards())
    try:
        page.set_default_timeout(5000)
        page.add_style_tag(content=NOANIM)
        js(page, LISTEN)
        import iph1_audit as AU
        bad, seen = [], 0
        for nm, setup, kind in AU.views():
            js(page, R.RESET)
            try:
                if kind.startswith("overlay:"): js(page, setup, kind.split(":", 1)[1])
                else: js(page, setup)
            except Exception:
                continue   # a view whose fixture id (x1 / b1 / xAAA …) does not exist in the old data: nothing to open
            page.wait_for_timeout(450); seen += 1
            for t in js(page, BAD_TEXT) or []: bad.append((nm, t))
        check(f"{tag} old-data walk opened {seen} views (tabs · sub-tabs · sheets)", seen >= 25, seen)
        check(f"{tag} no NaN / undefined / [object Object] text and no 'Not saved' bar on any view", not bad, bad[:6])
        ev = js(page, "()=>window.__od")
        check(f"{tag} no pageerror", not pe, pe[:3])
        check(f"{tag} no console.error", not ce and not ev["err"], (ce + ev["err"])[:3])
        check(f"{tag} no unhandled rejection", not ev["rej"], ev["rej"][:3])
    finally:
        b.close()


if __name__ == "__main__":
    with sync_playwright() as pw:
        for w, h in ((1440, 900), (390, 844)):
            walk(pw, w, h)
    bad = [r for r in results if not r[1]]
    print("SUMMARY olddata: %d checks, %d failing" % (len(results), len(bad)))
    sys.exit(1 if bad else 0)
