#!/usr/bin/env python3
"""IPH1 — iPhone audit + Journal empty month (docs/briefs/IPH1-brief.md).
A  the audit (tests/iph1_audit.py) runs on the fixtures + the long-text fixture at 390x844 and 375x667: checks 1-5 = 0 findings, or each remaining one is listed in PROPOSED with a reason; checks 6-8 are reported, not asserted
J  Journal empty month: `No trades in Dec yet · Nov (n) ›` (tap = Nov) on desktop and phone · no trades at all → `No closed trades yet` · a month with trades shows no line
Run: python3 tests/run_tests_phaseIPH1.py   (IPH1_SHOTS=1 writes docs/screenshots/iph1-{today,plan,watch-mom,watch-comp,journal-empty}-390.png)"""
import lib_phase39 as _P39
if __name__ == "__main__": _P39.TD6B_LEGACY = True   # TD6c: this suite checks the pre-TD6 Daily layout (dev hook dash.td6bLegacy) — see tests/TD6_retired.md
import sys, os, re, json
from playwright.sync_api import sync_playwright
import e2e1_common
from re1d_common import check, results, js
import iph1_audit as AU
import vs1_common as V

SH = bool(os.environ.get("IPH1_SHOTS"))
SHOTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "docs", "screenshots")
# findings of checks 1-5 that have no mechanical fix — (check, view regexp, element regexp) → reason  (they go to VS1 as "proposed")
PROPOSED = []
EMPTY = "()=>{ const e = document.querySelector('[data-lr5-empty]'); const b = e && e.querySelector('[data-iph1-jump]'); return e ? {t:e.innerText.replace(/\\s+/g, ' ').trim(), kind:e.dataset.iph1Empty || '', btn:b ? {to:b.dataset.iph1Jump, w:b.getBoundingClientRect().width, h:b.getBoundingClientRect().height} : null, label:(document.querySelector('[data-lr5-plabel]') || {}).innerText || ''} : null; }"


def shot(page, name):
    if not SH: return
    os.makedirs(SHOTS, exist_ok=True)
    js(page, "()=>{ const s=document.createElement('style'); s.id='iphshot'; s.textContent='@media (max-width:600px){#tabsMain{display:none!important}}'; document.head.appendChild(s); }")
    page.wait_for_timeout(250); page.screenshot(path=os.path.join(SHOTS, name + ".png"), full_page=False)
    js(page, "()=>{ const s=document.getElementById('iphshot'); if(s) s.remove(); }")


def part_j(pw, w):
    b, page, pe = V.journal(pw, w, 900 if w > 600 else 844); tag = "[J %d]" % w
    try:
        js(page, "()=>{ switchTab('journal'); }"); page.wait_for_timeout(300)
        r = js(page, EMPTY); check(f"{tag} a month with trades shows no empty line", r is None, r)
        # fixture: 5 trades close in Nov 2025 (harness clock 19 Nov) → pick Dec
        js(page, "()=>{ LR5.per = 'month'; LR5.ym = '2025-12'; lr5Render(); }"); page.wait_for_timeout(250)
        r = js(page, EMPTY)
        check(f"{tag} Dec empty, Nov has 5 → one line 'No trades in Dec yet · Nov (5) ›'", bool(r) and r["t"] == "No trades in Dec yet · Nov (5) ›", r)
        check(f"{tag} the line is plain text + one link, link tap area ≥ 44px high", bool(r) and r["btn"] and r["btn"]["h"] >= 43.5, r)
        check(f"{tag} no empty table / old empty sentence", js(page, "()=>!/No closed trades in this period/.test(document.body.innerText)"))
        if w < 600: shot(page, "iph1-journal-empty-390")
        js(page, "()=>document.querySelector('[data-iph1-jump]').click()"); page.wait_for_timeout(300)
        r2 = js(page, "()=>({label:(document.querySelector('[data-lr5-plabel]') || {}).innerText || (document.querySelector('.lr5-kpis') || {getAttribute:()=>''}).getAttribute('aria-label'), rows:document.querySelectorAll('[data-lr5-list] [data-lr5-row], [data-lr5-list] .lr5-jr:not(.lr5-jh), [data-lr5-list] .lr5-pr').length, empty:!!document.querySelector('[data-lr5-empty]')})")
        check(f"{tag} tap → switches to Nov (rows shown, no empty line)", "Nov" in r2["label"] and not r2["empty"], r2)
        # port filter: COMP has nothing in Dec either → same rule with the filter on
        js(page, "()=>{ LR5.per = 'month'; LR5.ym = '2025-12'; LR5.port = 'all'; lr5Render(); }"); page.wait_for_timeout(200)
        js(page, "()=>{ LR5.port = 'SAT'; lr5Render(); }"); page.wait_for_timeout(200)
        r3 = js(page, EMPTY); check(f"{tag} with a port filter the count follows the filter (or no line text of other ports)", bool(r3) and r3["t"].startswith("No trades in Dec yet") or (r3 and r3["t"] == "No closed trades yet"), r3)
        # a period button clears the picked month
        js(page, "()=>{ LR5.port = 'all'; lr5Set('per', 'all'); lr5Set('per', 'month'); }"); page.wait_for_timeout(200)
        check(f"{tag} a period button clears the picked month", js(page, "()=>LR5.ym === ''"))
        # no trades at all
        js(page, "()=>{ LR5.per = 'month'; LR5.ym = ''; lrSwIds('journal').forEach(id=>withAccount(id, ()=>{ state.trades = state.trades.filter(t=>t.status !== 'closed'); })); lr5Render(); }"); page.wait_for_timeout(250)
        r4 = js(page, EMPTY); check(f"{tag} no trades at all → 'No closed trades yet'", bool(r4) and r4["t"] == "No closed trades yet", r4)
        check(f"{tag} no page errors", not pe, pe[:2])
    finally:
        b.close()


def part_shots(pw):
    for name, fn, post in (("today", lambda: V.today(pw, 390, 844), None), ("plan", lambda: V.plan(pw, 390, 844), None),
                           ("watch-mom", lambda: V.watch(pw, 390, 844), "()=>{ wl1Trk='winner'; wlSetView('wl'); }"), ("watch-comp", lambda: V.watch(pw, 390, 844), "()=>{ wl1Trk='ladder'; wlSetView('wl'); }")):
        b, page, pe = fn()
        try:
            if post: js(page, post); page.wait_for_timeout(500)
            page.wait_for_timeout(700); shot(page, "iph1-%s-390" % name)
        finally:
            b.close()


def part_a(pw):
    found = AU.audit(pw)
    tot = AU.totals(found)
    print("IPH1 audit totals:", tot)
    prop = json.load(open(AU.PROPOSED_FILE)) if os.path.exists(AU.PROPOSED_FILE) else {}
    for c in AU.MECHANICAL:
        rest = [AU.norm(f) for f in found if f["check"] == c and AU.norm(f) not in prop]
        check(f"[A] check {c} ({AU.CHECK_NAMES[c]}): every finding fixed or listed in tests/iph1_proposed.json with a reason ({len([f for f in found if f['check'] == c])} left, all proposed)", not rest, rest[:6])
    check("[A] every proposed entry has a reason", all(prop.values()))
    check("[A] checks 6-8 are reported (not asserted): %d / %d / %d" % (tot[6], tot[7], tot[8]), True)
    return found


if __name__ == "__main__":
    with sync_playwright() as pw:
        for w in (1440, 390): part_j(pw, w)
        if SH: part_shots(pw)
        if not os.environ.get('IPH1_NOAUDIT'): part_a(pw)
    if not os.environ.get('IPH1_NOAUDIT'):
        # A fresh process avoids this suite's legacy Today and Watch switches.
        import subprocess
        subprocess.run([sys.executable, os.path.join(os.path.dirname(__file__), 'phone_layout.py')], check=True)
    fails = [r for r in results if not r[1]]
    print("SUMMARY phaseIPH1: %d checks, %d failing" % (len(results), len(fails)))
    sys.exit(1 if fails else 0)
