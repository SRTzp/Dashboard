#!/usr/bin/env python3
"""NT1c — (1) Today › Ideas card never truncates with "…" (title wraps, short pills, button stays right) at 1280 / 1440 / 390 ·
(2) Watch › Ideas: the heading precedes the strategy tabs. In the list card, source tabs precede filters and their Find or Import JSON control.
Run: python3 tests/run_tests_nt1c.py"""
import lib_phase39 as _P39
if __name__ == "__main__": _P39.TD6B_LEGACY = True   # TD6c: this suite checks the pre-TD6 Daily layout (dev hook dash.td6bLegacy) — see tests/TD6_retired.md
import sys
from playwright.sync_api import sync_playwright
import net_stub
from re1d_common import js, check, results
import nt1_common as N
import run_tests_nt1 as T
import run_tests_nt1b as B
from watch_restore import restore_watch

LONG = "Long title that used to be cut with dots next to the pill"


def part_today(pw, w, h):
    tag = "[%s]" % w
    b, page, pe = N.open_nt1(pw, w, h, my_docs=False, notes=False)
    page.evaluate("flags=>{flags.forEach(k=>v491Parking.set(k));todayRefresh(true)}", ['watch.inlineToolbar'])
    try:
        t0 = B.td(page); B.quiet_fixture_ai(page)
        B.seed_my(page, {
            "a": B.mkmy(1, ("stock", "AVGO"), LONG, B.add(t0, -1), B.add(t0, 6), next="Close above 190 on volume and then write the plan with the stop under the base, sized for the week", level=102, levelDir="up"),
            "b": B.mkmy(2, ("tag", "Free tag of twenty"), "Risk-off until CPI", B.add(t0, -2), B.add(t0, -2), next="Read CPI → still bear?")})
        B.seed_ai(page, "ai-x", "AI power: grid equipment and the long chain behind it", "need_evidence", recheck=t0)
        B.px(page, "AVGO", 100.0); B.to_today(page)
        card = js(page, B.TXT, "[data-nt1b-ideas]")
        check(f"{tag} 1 no `…` anywhere in the Ideas card text", "…" not in card and "..." not in card, card)
        bad = js(page, """()=>[...document.querySelectorAll('[data-nt1b-ideas] *')].filter(e=>{ const s = getComputedStyle(e); return e.getClientRects().length && (s.textOverflow === 'ellipsis' || (s.overflow === 'hidden' && e.scrollWidth > e.clientWidth + 1 && !e.matches('[data-nt1b-ideas]'))); }).map(e=>e.className || e.tagName)""")
        check(f"{tag} 1 nothing in the card is clipped or set to ellipsis", bad == [], bad)
        ov = js(page, "()=>{ const c = document.querySelector('[data-nt1b-ideas]'); return [c.scrollWidth <= c.clientWidth + 1, [...c.querySelectorAll('.nt1b-it')].every(r=>r.scrollWidth <= r.clientWidth + 1)]; }")
        check(f"{tag} 1 card and rows do not overflow sideways", all(ov), ov)
        r = js(page, """()=>{ const row = document.querySelector('[data-nt1b-it="my:a"]'), t = row.querySelector('.t'), p = row.querySelector('[data-nt1b-pill]'), btn = row.querySelector('[data-nt1b-btn]'), n = row.querySelector('.n');
          const rr = x=>x.getBoundingClientRect(); const lh = parseFloat(getComputedStyle(t).lineHeight) || 18;
          return {titleLines: Math.round(rr(t).height / lh), titleFull: t.innerText === arguments0, pill: p.innerText, btnRight: Math.round(rr(btn).right), rowRight: Math.round(rr(row).right), btnAfterTitle: rr(btn).left >= rr(t).right - 1, nextFull: n.innerText.length}; }""".replace("arguments0", repr(LONG)))
        check(f"{tag} 1 long title is shown in full (wraps, never cut) · pill short `2.0% to A`", r["titleFull"] and r["pill"] == "2.0% to A" and (r["titleLines"] <= 2 or w < 600), r)  # noqa, r)
        check(f"{tag} 1 the button stays on the right edge of the row", abs(r["btnRight"] - r["rowRight"]) <= 2 and r["btnAfterTitle"], r)
        nx = js(page, "()=>document.querySelector('[data-nt1b-it=\"my:b\"] .n').innerText")
        check(f"{tag} 1 the scenario line is shown in full (a Draft says `Draft · no scenario yet`)", nx.startswith("Draft · no scenario yet"), nx)   # NT1d v6: a level row shows `Alert …` + pill; the Next text is on the others
        pills = js(page, "()=>[...document.querySelectorAll('[data-nt1b-pill]')].map(p=>p.innerText)")
        check(f"{tag} 1 short pills: `2.0% to A` · `2 days late` · AI `evidence n/4`", "2.0% to A" in pills and "2 days late" in pills and any(x.startswith("evidence ") and x.endswith("/4") for x in pills), pills)
        check(f"{tag} 1 no page overflow · no page errors", js(page, B.OVER) and not pe, pe[:3])
    finally:
        b.close()


def part_watch(pw, w, h):
    tag = "[%s]" % w
    b, page, pe = N.open_nt1(pw, w, h)
    page.evaluate("flags=>{flags.forEach(k=>v491Parking.set(k));todayRefresh(true)}", ['watch.inlineToolbar'])
    try:
        T.extra_ai(page); N.goto_watch(page)
        restore_watch(page, "aiWorkbench", "ideaSearch")
        for seg in ("my", "ai"):
            (T.to_my if seg == "my" else T.to_ai)(page); page.wait_for_timeout(250)
            m = js(page, r"""()=>{
              const h = document.querySelector('[data-lr5-head]'), title = h.querySelector('h1'), scope = h.querySelector('.v491-page-title small');
              const tabs = h.querySelector('[data-wl1-segs]'), list = document.querySelector('[data-nt1-list]');
              const source = list.querySelector('[data-nt1-segs]'), filters = list.querySelector('[data-nt1-lt]');
              const tr = title.getBoundingClientRect(), sr = scope.getBoundingClientRect(), nav = tabs.getBoundingClientRect();
              const table = list.querySelector('.nt1-lb').getBoundingClientRect(), chips = filters.getBoundingClientRect();
              const onRow = (a, b) => Math.max(a.top, b.top) < Math.min(a.bottom, b.bottom);
              return {header: title.innerText === 'Watch' && scope.innerText === 'ใช้ร่วมกันทั้งสองบัญชี' && onRow(tr, sr) && tr.right <= sr.left + 1
                        && (innerWidth >= 1024 ? onRow(tr, nav) && sr.right <= nav.left : nav.top >= Math.max(tr.bottom, sr.bottom) - 1) && nav.bottom <= list.getBoundingClientRect().top + 1
                        && tabs.querySelectorAll('[role=tab]').length === 4 && tabs.scrollWidth <= tabs.clientWidth + 1,
                filters: !!filters.querySelector('[data-nt1-chips]') && !h.querySelector('[data-nt1-chips]')
                        && source.getBoundingClientRect().bottom <= chips.top + 1 && chips.bottom <= table.top + 1,
                headTxt:h.innerText.replace(/\s+/g,' '), ltTxt:filters.innerText.replace(/\s+/g,' ')};
            }""")
            check(f"{tag} 2 {seg}: title and shared-account label aligned with the four strategy tabs", m["header"], m)
            check(f"{tag} 2 {seg}: the list shows source tabs, then filter chips, then ideas", m["filters"], m)
            if seg == "my":
                check(f"{tag} 2 my: list top row = All · Due · Markets · Stocks · Lev · Plan + ⌕ (NT1d: + Idea is in the title row)", all(x in m["ltTxt"] for x in ("All", "Due", "Markets", "Stocks", "Lev", "Plan", "⌕")) and "+ Idea" not in m["ltTxt"] and "⌕" not in m["headTxt"], m)   # NT1d v6: + Idea moves to the title row
                ia = js(page, "()=>{ const b = document.querySelector('[data-nt1-new]'), h = document.querySelector('[data-lr5-head]'); const r = b.getBoundingClientRect(); return [h.contains(b), r.right <= innerWidth + 1, r.left >= 0, innerWidth >= 1024 ? r.left >= h.querySelector('[data-wl1-segs]').getBoundingClientRect().right && r.top < h.querySelector('h1').getBoundingClientRect().bottom : r.bottom <= h.querySelector('[data-wl1-segs]').getBoundingClientRect().top + 1]; }")
                check(f"{tag} 2 + Idea sits in the title row clear of the strategy tabs and inside the viewport", all(ia), ia)
                page.click("[data-nt1-find]"); page.wait_for_timeout(200)
                check(f"{tag} 2 ⌕ Find still opens the search field (in the card)", js(page, B.VIS, "[data-nt1-q]") and js(page, "()=>!!document.querySelector('[data-nt1-lt] [data-nt1-q]')"))
                js(page, "()=>{ myFindOpen = false; myQ = ''; renderWatchlist(); }")
            else:
                check(f"{tag} 2 ai: top row = chips (All · Themes · Trades · Needs evidence · Ready) + Import JSON; header has neither", all(x in m["ltTxt"] for x in ("All", "Themes", "Trades", "Needs evidence", "Ready")) and page.locator("[data-nt1-lt]").get_by_role("button", name="Import JSON").is_visible() and not page.locator("[data-lr5-head] [data-nt1-import]").count(), m)
        check(f"{tag} 2 no overflow · no page errors", js(page, B.OVER) and not pe, pe[:3])
    finally:
        b.close()


def part_phone(pw, w, h):
    tag = "[%s]" % w
    b, page, pe = N.open_nt1(pw, w, h)
    page.evaluate("flags=>{flags.forEach(k=>v491Parking.set(k));todayRefresh(true)}", ['watch.inlineToolbar'])
    try:
        N.goto_watch(page); T.to_my(page); page.wait_for_timeout(250)
        default_chips = page.locator("[data-nt1-lt] [data-nt1-f]").evaluate_all(
            "buttons => buttons.map(b => Math.round(b.getBoundingClientRect().height))"
        )
        check(f"{tag} 2 phone default shows compact rows, the title action and the original chip layout",
              page.locator(".v491-idea-row").first.is_visible()
              and page.locator("[data-lr5-head] [data-nt1-new]").is_visible()
              and not page.locator("[data-nt1-find]").is_visible()
              and default_chips == [31] * 6, default_chips)
        restore_watch(page, "ideaSearch")
        m = js(page, """()=>{
          const list = document.querySelector('[data-nt1-list] [data-nt1-lt]');
          const head = document.querySelector('[data-lr5-head]');
          const buttons = [...list.querySelectorAll('button')].filter(b=>b.getClientRects().length);
          return {lt:!!list, head:!!head.querySelector('[data-nt1-chips]'),
            sz:buttons.map(b=>Math.round(b.getBoundingClientRect().height))};
        }""")
        check(f"{tag} 2 phone: chips and restored Find in the list card · 44px targets · no overflow",
              m["lt"] and not m["head"] and m["sz"] and all(x >= 44 for x in m["sz"]) and js(page, B.OVER), m)
        check(f"{tag} no page errors", not pe, pe[:3])
    finally:
        b.close()


if __name__ == "__main__":
    with sync_playwright() as pw:
        for w, h in ((1440, 900), (1280, 800), (390, 844)):
            part_today(pw, w, h)
        for w, h in ((1440, 900), (1280, 800)):
            part_watch(pw, w, h)
        part_phone(pw, 390, 844)
    bad = [r for r in results if not r[1]]
    print(f"SUMMARY nt1c: {len(results) - len(bad)}/{len(results)}")
    for r in bad: print("FAIL", r[0])
    sys.exit(1 if bad else 0)
