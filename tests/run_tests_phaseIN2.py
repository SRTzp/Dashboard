#!/usr/bin/env python3
"""IN2 — the Equity snapshot split stays editable after the week's snapshot is confirmed (Total read-only) · Save split writes ONLY snapshot.split.
Run: python3 tests/run_tests_phaseIN2.py"""
import lib_phase39 as _P39
import sys, os, json
from playwright.sync_api import sync_playwright
from re1d_common import js, launch, check, results
import run_tests_lrf as LF
import re1c_common as K

OPEN = "()=>{ serverConfirmed = true; stateFromServer = true; re1Cache={}; openSettings(); const s=document.getElementById('ps1Sec'); if(s) s.open=true; }"
SNAP = "()=>({n:getBook('fam').settings.equitySnapshots.length, s:JSON.stringify(in1Snap(getBook('fam').settings)), ev:(getBook('fam').settings.riskEvents||[]).length, eq:in1Snap(getBook('fam').settings).equity})"


NUMS = "()=>{ const R = re2Room('fam') || {}; return JSON.stringify([hf9Budget('fam'), R.comp, R.mom, R.sat, re1L('fam').basis.equity]); }"   # the risk / room numbers themselves (the raw engine blob also embeds settings, i.e. the split)


def setv(page, id, v): js(page, "([id,v])=>{ const e=document.getElementById(id); e.value=v; e.dispatchEvent(new Event('input',{bubbles:true})); }", [id, v])


def run(pw, w, h, tag):
    d = K.doc_c(equity=5000000, fam_equity=15000000)   # both snapshots dated this week → confirmed, NOT due
    b, page, ce, pe = launch(pw, w, h, d=d, c=LF.cards_today())
    js(page, "()=>{ window.prompt=(m,dd)=>String(dd); }")
    js(page, "()=>{ const S=sh(); S.riskPerIdea={compTotal:1,compFirst:0.5,mom:0.4,sat:0.4}; rk1Sync(S); re1Cache={}; }")
    js(page, OPEN); page.wait_for_timeout(500)
    js(page, "()=>aw1SnapOpen()"); page.wait_for_timeout(400)
    row = js(page, "()=>{ const r=document.querySelector('[data-aw1-snap-row=\"fam\"]'); const i=id=>document.getElementById(id); return {due:r.dataset.due, totalRO:i('aw1SnA_fam').readOnly, splitRO:['aw1SnC_fam','aw1SnS_fam','aw1SnH_fam'].map(x=>i(x).readOnly), btn:!!r.querySelector('[data-in2-savesplit]'), btnDis:(r.querySelector('[data-in2-savesplit]')||{}).disabled, confirm:!!r.querySelector('[data-aw1-confirm]')}; }")
    check(f"{tag} confirmed snapshot: Total read-only, the 3 split inputs editable, 'Save split' button (disabled until a valid edit), no Confirm", row["due"] == "0" and row["totalRO"] is True and row["splitRO"] == [False, False, False] and row["btn"] and row["btnDis"] is True and not row["confirm"], row)
    js(page, "()=>{ document.querySelectorAll('[data-in1-split-det]').forEach(x=>x.open=true); }")
    before = js(page, SNAP); risk0 = js(page, NUMS)
    est0 = js(page, "()=>in1PortTHB('fam','core')")
    check(f"{tag} before: no split → port money is an estimate (≈)", est0["est"] is True, est0)
    # bad sum → warning + disabled
    setv(page, "aw1SnC_fam", "10,000,000"); setv(page, "aw1SnS_fam", "2,000,000"); setv(page, "aw1SnH_fam", "2,000,000")
    bad = js(page, "()=>{ const w=document.getElementById('aw1SnW_fam'); const b=document.querySelector('[data-in2-savesplit=\"fam\"]'); return {t:w.textContent, vis:w.style.display!=='none', dis:b.disabled}; }")
    check(f"{tag} split != Total → amber 'Split = ฿14,000,000, Total = ฿15,000,000' and Save split disabled", bad["vis"] and "Split = ฿14,000,000, Total = ฿15,000,000" in bad["t"] and bad["dis"] is True, bad)
    js(page, "()=>in2SplitSave('fam')"); page.wait_for_timeout(300)
    check(f"{tag} a forced save with a bad sum writes nothing", js(page, SNAP)["s"] == before["s"])
    setv(page, "aw1SnH_fam", "3,000,000")
    okk = js(page, "()=>{ const w=document.getElementById('aw1SnW_fam'); const b=document.querySelector('[data-in2-savesplit=\"fam\"]'); return {vis:w.style.display!=='none', dis:b.disabled}; }")
    check(f"{tag} split = Total (±฿1) → no warning, Save split enabled", not okk["vis"] and okk["dis"] is False, okk)
    setv(page, "aw1SnH_fam", "3,000,001")
    check(f"{tag} ±฿1 tolerance accepted (sum = Total + 1)", js(page, "()=>document.querySelector('[data-in2-savesplit=\"fam\"]').disabled") is False)
    setv(page, "aw1SnH_fam", "3,000,000")
    js(page, "()=>document.querySelector('[data-in2-savesplit=\"fam\"]').click()"); page.wait_for_timeout(500)
    after = js(page, SNAP)
    snap = json.loads(after["s"]); sb = json.loads(before["s"])
    check(f"{tag} saved mid-week on the SAME snapshot: split = Core 10M · Sat 2M · Cash 3M", snap["split"] == {"core": 10000000, "sat": 2000000, "cash": 3000000} and snap["id"] == sb["id"], snap)
    same = {k: v for k, v in snap.items() if k != "split"} == {k: v for k, v in sb.items() if k != "split"}
    check(f"{tag} nothing else changed: no new snapshot, same Total / date / fx / confirmed, no new risk event", same and after["n"] == before["n"] and after["eq"] == before["eq"] and after["ev"] == before["ev"], [after, before])
    check(f"{tag} risk budget and room numbers unchanged (same Total)", js(page, NUMS) == risk0, [js(page, NUMS)[:200], risk0[:200]])
    msg = js(page, "()=>(document.querySelector('[data-in2-ok=\"fam\"]')||{}).innerText||''")
    check(f"{tag} '✓ Split saved' shown, button disabled again", msg == "✓ Split saved" and js(page, "()=>document.querySelector('[data-in2-savesplit=\"fam\"]').disabled") is True, msg)
    est1 = js(page, "()=>in1PortTHB('fam','core')")
    check(f"{tag} ≈ disappears for that account (port money exact 10M, est false); the other account stays ≈", est1["thb"] == 10000000 and est1["est"] is False and js(page, "()=>in1PortTHB('main','core').est") is True, est1)
    js(page, "()=>coreSheetClose()"); page.wait_for_timeout(300)
    line = js(page, "()=>(document.querySelector('[data-in1-splitline=\"fam\"]')||{}).innerText||''")
    check(f"{tag} Settings › Equity shows the split line right away: 'F: Stocks (IBKR) ฿10.0M · Lev brokers ฿2.0M · Cash ฿3.0M' (MP1 labels)", "Stocks (IBKR) ฿10.0M" in line and "Lev brokers ฿2.0M" in line and "Cash ฿3.0M" in line, line)
    # replace the split again
    js(page, "()=>aw1SnapOpen()"); page.wait_for_timeout(300)
    js(page, "()=>{ document.querySelectorAll('[data-in1-split-det]').forEach(x=>x.open=true); }")
    prefilled = js(page, "()=>['aw1SnC_fam','aw1SnS_fam','aw1SnH_fam'].map(i=>document.getElementById(i).value)")
    check(f"{tag} reopening shows the saved split", prefilled == ["10,000,000", "2,000,000", "3,000,000"], prefilled)
    setv(page, "aw1SnC_fam", "9,000,000"); setv(page, "aw1SnH_fam", "4,000,000")
    js(page, "()=>document.querySelector('[data-in2-savesplit=\"fam\"]').click()"); page.wait_for_timeout(400)
    check(f"{tag} the split can be changed again (still one snapshot)", js(page, "()=>in1Snap(getBook('fam').settings).split").get("core") == 9000000 and js(page, SNAP)["n"] == before["n"])
    # layout
    ov = js(page, "()=>{ const m=document.querySelector('.core-sheet')||document.getElementById('coreSheet')||document.body; const bt=document.querySelector('[data-in2-savesplit=\"fam\"]').getBoundingClientRect(); return {doc:document.documentElement.scrollWidth - innerWidth, sheet:m.scrollWidth - m.clientWidth, h:Math.round(bt.height), w:Math.round(bt.width), r:Math.round(bt.right)}; }")
    check(f"{tag} no horizontal overflow, Save split >= 44 px tall and inside the screen", ov["doc"] <= 0 and ov["sheet"] <= 1 and ov["h"] >= 44 and ov["r"] <= w, ov)
    check(f"{tag} no console / page errors", not [x for x in ce if "Failed to load" not in x] and not pe, [ce[:2], pe[:2]])
    b.close()


if __name__ == "__main__":
    with sync_playwright() as pw:
        run(pw, 1440, 900, "[1440]")
        run(pw, 390, 844, "[390]")
    bad = [r for r in results if not r[1]]
    print(f"SUMMARY IN2: {len(results) - len(bad)}/{len(results)}")
    sys.exit(1 if bad else 0)
