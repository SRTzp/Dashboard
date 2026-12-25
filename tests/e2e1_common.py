"""E2E1 shared harness: real clicks + the 'no dead button' guard (every click must change the DOM / open-close a sheet / show a message within 1.5 s, and raise no console.error / pageerror / console.warn)."""
import os, json
from re1d_common import js, launch, check, results
import hf5_common as H

HERE = os.path.dirname(os.path.abspath(__file__))
SHOTS = os.path.join(HERE, "..", "docs", "screenshots")
SHOTS_ON = bool(os.environ.get("E2E1_SHOTS"))
JOURNEYS = []        # (journey, step, width, ok)
DEAD = []            # (where, label)

INSTALL = """()=>{ if(window.__e2){ return; } window.__e2 = {mut:0, warns:[]};
  new MutationObserver(()=>{ window.__e2.mut++; }).observe(document.documentElement, {subtree:true, childList:true, attributes:true, characterData:true});
  const ow = console.warn; console.warn = function(){ try{ window.__e2.warns.push([].map.call(arguments, x=>String(x && x.message || x)).join(' ').slice(0,200)); }catch(e){} return ow.apply(console, arguments); };
  const oe = console.error; console.error = function(){ try{ window.__e2.warns.push('ERROR ' + [].map.call(arguments, x=>String(x && x.message || x)).join(' ').slice(0,200)); }catch(e){} return oe.apply(console, arguments); };
  window.addEventListener('error', e=>{ window.__e2.warns.push('UNCAUGHT ' + e.message); });
  window.addEventListener('unhandledrejection', e=>{ window.__e2.warns.push('REJECT ' + String(e.reason && e.reason.message || e.reason)); }); }"""
STATE = "()=>({mut:window.__e2.mut, warns:window.__e2.warns.length, ov:document.querySelectorAll('#bdPop,.core-sheet,#closePosOverlay.show,.ui-sheet-backdrop').length, toast:(document.getElementById('sdToast')||{}).innerText||''})"


# CL2 owner decision, 19 Dec 2026: use the exact approved Trading-V4.9.html labels,
# including its Thai and English mix. Keep scanning every visited screen and sheet.
THAI = r"""()=>{ const approved = [
    [/^· ตัวคูณ$/, '#tabFlow button[onclick="flowMarketReview()"] small .deMac'],
    [/^(?:(?:Search \/ Sort · )?(?:RS|3M|1M|High|Cap|\$vol) [↑↓]|กลับรายการ) · \d+ ตัว$/, '#tabWatch button.screenModeToggle[onclick="screenTableToggle()"]'],
    [/^\d+ ตัว$/, '#tabWatch small.watchTotal, #tabWatch small.watchHeadingCount'],
    [/^(?:เปิดแผน|สร้างแผน) · (?:Main|Family)$/, '#tabWatch button[onclick*="deWatchPlan"]'],
    [/^เตรียมเข้า · \d+$/, '#tabToday .day-stage > strong'],
    [/^ส่งแล้ว · รอ Fill$/, '#tabToday .day-stage > .td6b-sec[data-td6b-sec="ord"] > small'],
    [/^Setup \d+ · เตรียมเข้า \d+ · Holding \d+$/, '#tabToday .td6d-ph .day-count'],
    [/^ยังไม่มีข้อมูล RRG$/, '#tabFlow #v491Industry .rank-scroll > small'],
    [/^รอข้อมูลราคา 5 ช่วงจากการอัปเดต RRG$/, '#tabFlow #v491Industry > small'],
    [/^ปิด ×$/, 'dialog.br-modal > .br-head > button'],
    [/^ไฟล์เดียวสำหรับ Momentum และ Core · เก็บในเบราว์เซอร์นี้เท่านั้น$/, 'dialog.br-modal > div > p'],
    [/^คัดลอก AI Prompt$/, 'dialog.br-modal #brCopy'],
    [/^นำเข้า$/, 'dialog.br-modal #brSave'],
    [/^แบ่งไม้$/, '#tabToday button.entryDots[data-entry-id]'],
    [/^ยังไม่มีกลุ่มเด่น$/, '#tabFlow .v491-industry > small'],
    [/^วันนี้$/, '#tabFlow .agendaDate > .todayMark'],
    [/^รอเวลา$/, '#tabFlow .agendaTime'],
    [/^(?:อา|จ|อ|พ|พฤ|ศ|ส)\. (?:[1-9]|[12]\d|3[01]) (?:ม\.ค|ก\.พ|มี\.ค|เม\.ย|พ\.ค|มิ\.ย|ก\.ค|ส\.ค|ก\.ย|ต\.ค|พ\.ย|ธ\.ค)\.$/, '#tabFlow .agendaList > .agendaDate'],
    [/^Placed · รอ Fill · waiting [1-9]\d* d$/, '#tabToday [data-td6b-di] .v491-action-text :is(.td6d-f,.td6d-s)'],
    [/^ยังไม่มีแผน ·$/, '#tabToday .td6b-empty'],
    [/^เพิ่ม ›$/, '#tabToday .td6b-empty button[onclick="goPlanTop()"]'],
    [/^RS-Ratio · แข็งกว่า SPY →$/, '#tabFlow [data-lr4-rrg] figcaption'],
    [/^แตะชื่อกลุ่มเพื่อดูทิศทาง$/, '#tabFlow .v491-rrg-foot b'],
    [/^จุดเก่า → ลูกศรล่าสุด · 5 (?:วัน|สัปดาห์)$/, '#tabFlow .v491-rrg-foot small'],
    // Focus review: fixed copy must match both the label and its control.
    [/^Placed · รอ Fill$/, '#tabToday [data-focus-do] :is(.td6d-f,.td6d-s), #bdDr .review .rRow .subtitle'],
    [/^ตรวจ SL$/, '#bdDr [data-review-status="hold"] .uTitle'],
    [/^จัดการคำสั่ง$/, '#bdDr [data-review-status="ord"] .uTitle'],
    [/^P&L ที่ SL$/, '#bdDr .review > .rRow'],
    [/^(?:ห่าง|เลย) SL \d+\.\dR$/, '#bdDr .review > .rRow strong'],
    [/^รายละเอียด · Risk, Entries, Homework$/, '#bdDr .review > details > summary'],
    [/^เลื่อน SL$/, '[data-core-sheet="stop"] .uTitle'],
    [/^บันทึก Fill$/, '[data-core-sheet="buy1"] .uTitle'],
    [/^ตรวจคำสั่งกับโบรกเกอร์$/, '.ex2-sheet .uTitle'],
    [/^ทบทวนคำสั่ง$/, '#bdPop [data-pb2-step="place"] .uTitle'],
    [/^ปิดสถานะ$/, '#closePosOverlay .uTitle'],
    [/^เลือกจำนวนที่ขายจริง$/, '#closePosOverlay .uMeta'],
    [/^บัญชี$/, '#td4RiskSheet [data-td-nums] th:first-child'],
    [/^(?:ไม้ใหม่ Sat|ชั้น 2 Core)$/, '#td4RiskSheet [data-td-nums] th .full'],
    [/^(?:ไม้ใหม่|ชั้น 2)$/, '#td4RiskSheet [data-td-nums] th .short'],
    [/^fundflow อัปเดต 2 Oct$/, '#td4RiskSheet [data-td-detfoot]'],
    [/^ทบทวน Stop ทุกกลยุทธ์$/, '.v491-stop-review summary > span:first-child'],
    [/^(?:เปิด ›|✓ เสร็จ)$/, '.v491-stop-review summary > .v491-stop-link'],
    [/^(?:อ่านข่าวหุ้น|คัดหุ้นทำ Homework|ทบทวน Ideas|ทบทวน Stop ทุกกลยุทธ์|เช็กเงื่อนไขเปลี่ยน Thesis)$/, '.v491-week-list [data-td3-wk] > .nm'],
    [/^✓ เสร็จ$/, '.v491-week-list .v491-week-done'],
    [/^(?:พร้อมส่ง|ส่งแล้ว|ถืออยู่)$/, '#bdBoard [data-bd-segbtn], #bdBoard [data-pc2-ready], #bdBoard [data-bd-col="hold"] .bd-ch > b'],
    [/^(?:Main|Family) · แผนและสถานะ$/, '#bdBoard .v49-plan-account'],
    [/^(?:Main|Family|Both) · ผลการเทรด$/, '#tabJournal .v491-page-title small'],
    [/^(?:Main|Family|Both) · ต้นสัปดาห์$/, '#tabMix .v491-page-title small'],
    [/^แก้ ›$/, '#bdBoard [data-pc2-next] [data-bd-pill="edit"]'],
    [/^ดูเหตุผล ›$/, '#bdBoard [data-v491-place-reason]'],
    [/^ค้นหา ›$/, '#tabWatch .v491-watch-reference button[onclick^="v491WatchFind("]'],
    [/^ค้นหา$/, '#tabWatch .v491-watch-dialog[aria-label="ค้นหา"] h2'],
    [/^ไม่มีรายการ$/, '#tabWatch .v491-watch-dialog[aria-label^="Archive · "] > small'],
    [/^เปิด ›$/, '#tabWatch .v491-watch-dialog[aria-label="ค้นหา"] .row .right > b'],
    [/^เพิ่มเหตุผล หลักฐาน และสิ่งที่ทำให้เปลี่ยนใจ$/, '#tabWatch .v491-watch-reference .row small'],
    [/^สร้างแผน · (?:Main|Family)$/, '#tabWatch .v491-watch-reference button[onclick^="wlOpenCorePlan("]'],
    [/^เปิดแผน · (?:Main|Family)$/, '#tabWatch .v491-watch-reference button[onclick^="wl5OpenPlan("]'],
    [/^ไม่มีรายการในตัวกรองนี้$/, '#tabWatch .v491-watch-reference .grid > .card > small, #tabWatch #wlListBody > small'],
    [/^USD · [0-9]+ หุ้น$/, '#tabWatch .v491-watch-reference .grid > .card > small'],
    [/^(?:ของปกติ|ข้อมูลเก่า)$/, '#tabFlow .v491-flow-size b small'],
    [/^(?:ขยาย|ย่อ)$/, '#tabFlow [data-lr4-rrg] .v491-expand span'],
    [/^ทุกกลุ่ม ›$/, '#tabFlow [data-lr4-allsec]'],
    [/^มูลค่าสถานะ · ไม่รวมเงินสด$/, '#tabMix .v491-holding-alloc > small'],
    [/^(?:฿[0-9]{1,3}(?:,[0-9]{3})*|—) เหลือ$/, '#tabMix [data-lr5c-week] .v491-port-right'],
    [/^Stock และ Lev ใช้เพดานร่วมกันภายในบัญชีเดียว$/, '#tabMix .v491-risk-info'],
    [/^วงเงินที่เหลือ · คำนวณจากความเสี่ยงสัปดาห์นี้$/, '#tabMix [data-lr5c-card="risk"] .lr5c-fine'],
    [/^ใช้ร่วมกันทั้งสองบัญชี$/, '#tabWatch [data-lr5-head] .heading small, #tabWatch .heading[data-lr5-head] small'],
    [/^ช่วงเวลา · (?:สัปดาห์นี้|เดือนนี้|ไตรมาสนี้|ทั้งหมด) ›$/, '#tabJournal [data-lr5-plabel]'],
    [/^รอทบทวน$/, '#tabJournal .v491-journal-trade small'],
    [/^ผลสะสม · เรียงตามไม้ที่ปิด$/, '#tabJournal .v49-journal-curve figcaption span'],
    [/^(?:ทำตามแผน|จากการทบทวน)$/, '#tabJournal .v491-journal-execution div > span, #tabJournal .v491-journal-execution div > span > small'],
    [/^บันทึกบทเรียนแล้ว$/, '#tabJournal .v491-journal-execution > div'],
    [/^สถานะเปิด$|^ต้นทุน \/ notional$/, '#tabMix .v49-port-figure > small'],
    [/^ต้นทุน · % ของฐาน · P&L หากถึง Stop$/, '#tabMix .v491-port-list > small'],
    [/^เงินสด$/, '#tabMix [data-lr5c-cashrow] small'],
    [/^(?:Core|Stock|Lev) · Placed · รอ Fill(?: · waiting \d+ d)?$/, '[data-focus-do] .m > span'],
    [/^เข้า Zone แล้ว ›$/, '[data-focus-zone], [data-sx2-hit]'],
    [/^รอเข้า Zone$/, '[data-sx2-phase]'],
    [/^รอ Zone · (?:[0-9,.]+(?:–[0-9,.]+)?|—)(?: · (?:Main|Family))?$/, '[data-focus-setup] .name41 small, [data-focus-setup].tradeRow .vals'],
    [/^ตรวจสอบ ›$/, '[data-td6c-doact="ex2:broker"]'],
    [/^(?:ดูคำสั่ง|ดูเหตุผล|ตรวจ SL|ขาย ⅓) ›$/, '#tabToday [data-td6b-act], #tabToday [data-td6d-sact], #tabToday [data-td6c-doact]'],
    [/^(?:BTCUSD|XAUUSD|BTCUSD · XAUUSD|XAUUSD · BTCUSD) · ราคาไม่พร้อม · พักเตือน$/, '#tabToday [data-lev-live] > span'],
    [/^ตรวจราคาเบื้องหลังล่าช้า$/, '#tabToday [data-lev-live] > span'],
    [/^ไม่มีงานเร่งด่วน$/, '[data-td6b-do] .m'],
    [/^วางแผนสัปดาห์$/, '.v491-week-hero .key'],
    [/^ทำแล้ว [0-9]+ จาก [0-9]+ งาน$/, '.v491-week [data-td3-wkcnt]'],
    [/^(?:เตรียมแผน|ทบทวน)$/, '.v491-week-list > h2'],
    [/^(?:อ่านข่าวหุ้น|คัดหุ้นทำ Homework|ทบทวน Ideas|ทบทวน Stop ทุกกลยุทธ์|เช็กเงื่อนไขเปลี่ยน Thesis)(?: ·(?: [0-9]+\/[0-9]+ ports)?)?$/, '.v491-week-list .td3-wtx, .v491-stop-review summary'],
    [/^(?:เปิด ›|✓ เสร็จ)$/, '.v491-week-list [data-td3-wgo]'],
    [/^ทั้งหมด$/, '#bdBoard [data-bd-chip="all"]'],
    [/^· แผนและสถานะ$/, '#bdBoard .v49-plan-account'],
    [/^(?:คำสั่ง|ถืออยู่)$/, '#bdBoard .bd-ch'],
    [/^ไม่มีรายการ$/, '#bdBoard .bd-none'],
    [/^(?:ดูคำสั่ง|ตรวจ Fill)$/, '#bdBoard [data-pc2-next] button'],
    [/^ขนาดไม้ใหม่$/, '#tabFlow [data-lr4-glance] *'],
    [/^Core · ตัวคูณ$/, '#tabFlow [data-lr4-glance] *'],
    [/^ทุกกลุ่ม ›$/, '#tabFlow .v491-industry-links button'],
    [/^ใช้ร่วมกันทั้งสองบัญชี$/, '#tabWatch .v491-page-title small'],
    [/^· ผลการเทรด$/, '#tabJournal .v491-page-title small'],
    [/^· ต้นสัปดาห์$/, '#tabMix .v491-page-title small']
  ];
  const dataLabels = [];
  try{
    dataLabels.push(['#tabFlow .lr4-wkg', lr4WeekRange(Calc.wiAddDays(wiCurMon(), 7 * bdMacroWk)) + ' · เหตุการณ์สัปดาห์นี้']);
    const asOf = rm1Eff().asOf;
    if(asOf) dataLabels.push(['#tabFlow .v491-flow-why > small', 'SMA 20/50 · ' + lr4ThaiDay(asOf)]);
  }catch(e){}
  try{
    wlItems.forEach(item=>{
      const exit = wl5Why(item).exit;
      if(exit) dataLabels.push(['#tabWatch .v491-watch-reference .inside > b + p + small', 'ติดตาม · ' + exit]);
    });
  }catch(e){}
  const TH=/[\u0E00-\u0E3E\u0E40-\u0E7F]/; const user=[]; try{ (acctList||[]).forEach(a=>{ if(a && a.name && a.name!=='บัญชีหลัก'){ const n=String(a.name); user.push(n); user.push(n.trim().charAt(0).toUpperCase()); } }); }catch(e){}
  try{ const f=ffState(); [].concat(f.l1||[], f.l2||[]).forEach(x=>{ if(x && x.f) user.push(String(x.f)); }); if(f.ctx && f.ctx.f) user.push(String(f.ctx.f)); }catch(e){}   /* fund-flow flip dates the user typed */
  const strip=t=>{ user.forEach(u=>{ if(u) t=t.split(u).join(''); }); return t; };
  const vis=e=>{ if(!e||!e.getClientRects().length) return false; const cs=getComputedStyle(e); return cs.visibility!=='hidden'&&cs.display!=='none'&&+cs.opacity>0; };
  const out=[]; const w=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT); let n;
  while(n=w.nextNode()){ const p=n.parentElement; if(!p||/^(SCRIPT|STYLE|NOSCRIPT|TEMPLATE)$/.test(p.tagName)) continue; const t=n.nodeValue.replace(/\s+/g,' ').trim(); if(t && TH.test(strip(t)) && vis(p) && !approved.some(([pattern, selector])=>p.matches(selector) && (pattern.test(t) || pattern.test(strip(t).trim()))) && !dataLabels.some(([selector, label])=>p.matches(selector) && t === label)) out.push(t); }
  const approvedAria = [
    [/^เรียงหุ้น ค้นหา และส่งออก$/, '#tabWatch button.screenModeToggle[onclick="screenTableToggle()"]'],
    [/^Watch · เครื่องมือ$/, '#tabWatch .dePageMenu > summary'],
    [/^ปิด$/, 'dialog.br-modal > .br-head > button'],
    [/^เลื่อนไปดู Momentum Stock และ Momentum Lev$/, '#tabToday button.today-momentum-jump'],
    [/^ปิด$/, '.uHead button.uX'],
    [/^ตรวจ SL [A-Z0-9.:-]+ · (?:Main|Family) · (?:SAT|COMP|Stock) · Holding$/, '#bdDrawer, #bdDr'],
    [/^จัดการคำสั่ง [A-Z0-9.:-]+ · (?:Main|Family) · (?:SAT|COMP|Stock) · Placed$/, '#bdDrawer, #bdDr'],
    [/^เลื่อน SL [A-Z0-9.:-]+ · (?:Main|Family)$/, '.core-sheet, .core-sheet .uPanel'],
    [/^บันทึก Fill [A-Z0-9.:-]+ · (?:Main|Family) · Record buy #1$/, '.core-sheet, .core-sheet .uPanel'],
    [/^ทบทวนคำสั่ง [A-Z0-9.:-]+ · Place order$/, '#bdPop, #bdPop .uPanel'],
    [/^ตรวจคำสั่งกับโบรกเกอร์ Check broker$/, '.ex2-sheet, .ex2-sheet .uPanel, .ui-sheet-backdrop:has(.ex2-sheet)'],
    [/^ปิดสถานะ เลือกจำนวนที่ขายจริง$/, '#closePosOverlay, #closePosOverlay .modal'],
    [/^(?:ขยาย|ย่อ)$/, '#tabFlow [data-lr4-rrg] .v491-expand'],
    [/^ค้นหา$/, '#tabWatch .v491-watch-dialog']
  ];
  document.querySelectorAll('[placeholder],[title],[aria-label]').forEach(e=>{
    if(!vis(e)) return;
    for(const name of ['placeholder', 'title', 'aria-label']){
      const value = e.getAttribute(name);
      if(!value || !TH.test(strip(value))) continue;
      if((name==='title'||name==='aria-label') && e.matches('#tabToday button.entryDots[data-entry-id]')){
        const symbol=e.closest('[data-td6b-it],[data-td6d-sr]')?.querySelector('.sym')?.textContent.trim();
        const dots=e.querySelectorAll('i'), count=state=>e.querySelectorAll('i.'+state).length;
        const label=dots.length ? [count('filled')+' / '+dots.length+' ไม้',count('pending')?'รอ Fill '+count('pending')+' ไม้':'',count('partial')?'Fill บางส่วน':''].filter(Boolean).join(' · ') : 'แบ่งไม้';
        if(symbol && value===symbol+' · '+label) continue;
      }
      if(name === 'aria-label' && approvedAria.some(([pattern, selector])=>e.matches(selector) && pattern.test(value))) continue;
      out.push(name + ': ' + value);
    }
  });
  return out; }"""
THAI_SEEN = []       # (where, text)


def thai_scan(page, where):
    items = js(page, THAI)
    for t in items:
        if (where, t) not in THAI_SEEN: THAI_SEEN.append((where, t))
    return items


def start(pw, w, h=None):
    h = h or (900 if w >= 900 else 844)
    b, page, ce, pe = launch(pw, w, h, c={})
    page.evaluate("flags=>{flags.forEach(k=>v491Parking.set(k));todayRefresh(true)}", ['orders.legacy', 'nav.planTab', 'flow.sharedCaption', 'watch.inlineToolbar'])
    js(page, "()=>{ switchTab('today'); todayRefresh(true); }")
    js(page, "()=>satWeekPickWrite(wpWeekKey(), ['XAUUSD','BTCUSD','S50','BRENT'])")
    js(page, "()=>{ const s = tdSettings(); s.products = Object.assign({}, s.products || {}, {BRENT:{sys:'lot', perPoint:100, lotStep:0.01, minLot:0.01, cur:'USD'}}); }")
    js(page, "()=>{ window.prompt = (m, d)=>String(d); ['main','fam'].forEach(a=>{ const st = ps1Settings(a); st.psRisk = Object.assign({}, st.psRisk || {}, {minStop:{XAUUSD:0.3, BTCUSD:0.5, S50:0.3, BRENT:0.3}}); }); re1Cache = {}; }")   # seed: min stop set in Settings (a prerequisite, not a journey step)
    js(page, INSTALL)
    page.wait_for_timeout(200)
    return b, page, ce, pe


SPA_CONFIRM = {
    "[data-rx-save]",  # Exit 50% saves and redraws the sheet in place.
    "[data-pb2-yes]",
    "[data-cl2-fillsave]",
    "[data-re4-go]",
    "[onclick*=coreBuy1Save]",
}


def click(page, loc, label, where="", wait=1500, *, spa=False):
    """Click and require a visible state change without new browser errors."""
    if isinstance(loc, str):
        spa = spa or loc in SPA_CONFIRM
        loc = page.locator(loc).first
    s0 = js(page, STATE)
    try:
        # Known in-app actions have no browser navigation to wait for.
        loc.click(timeout=4000, no_wait_after=spa)
    except Exception as e:
        DEAD.append((where, label + " · not clickable: " + " ".join(str(e).split())[-420:])); return False, "not clickable"
    ok = False; st = s0
    for _ in range(int(wait / 100)):
        page.wait_for_timeout(100)
        st = js(page, STATE)
        if st["mut"] != s0["mut"] or st["ov"] != s0["ov"] or (st["toast"] and st["toast"] != s0["toast"]): ok = True; break
    bad = js(page, "(n)=>window.__e2.warns.slice(n)", s0["warns"]) if st["warns"] != s0["warns"] else []
    if not ok: DEAD.append((where, label))
    if bad: DEAD.append((where, label + " · console: " + "; ".join(bad)[:120]))
    return ok and not bad, "dead" if not ok else ("console: " + "; ".join(bad)[:120] if bad else "")


def step(j, w, name, ok, detail=""):
    JOURNEYS.append((j, name, w, bool(ok)))
    check(f"[{j} {w}] {name}", ok, detail)


def sel_text(page, sel):
    return js(page, "(s)=>{ const e=document.querySelector(s); return e ? e.innerText.replace(/\\s+/g,' ').trim() : null; }", sel)


PENDING = {}


def new_sat_plan(page, w, j, asset_idx, buy, acct, entry, sl, tp, ema=True, st=True):
    """＋ New plan → Satellite → asset → fill → Save plan, all real clicks. Returns steps ok."""
    ok = True
    ok &= click(page, "#hdrPlanBtn", "＋ New plan", j)[0]
    ok &= click(page, "#bdPop [onclick=\"bdNewPick('F')\"]", "pick Satellite", j)[0]
    ok &= click(page, f"#bdPop [onclick=\"pb2Pick({asset_idx})\"]", "pick asset", j)[0]
    ok &= click(page, f"[data-pb2-dir=\"{'Buy' if buy else 'Sell'}\"]", "Buy/Sell", j)[0]
    ok &= click(page, f"[data-pb2-acct=\"{acct}\"]", "acct", j)[0]
    # SX1: a new Sat plan is a bias plan (no prices) — the journeys continue from a PRICED plan, so the prices (what the Stage 2 sheet would store) are written after Save
    PENDING.clear(); PENDING.update(asset=js(page, "()=>pb2.a"), entry=float(entry), sl=float(sl), tp=float(tp))
    page.wait_for_timeout(150)
    ok &= click(page, f"[data-pb2-tg=\"ema\"][data-v=\"{1 if ema else 0}\"]", "EMA50", j)[0]
    page.fill("[data-sx1-zone]", str(entry))
    if st: ok &= click(page, "[data-mp3-act=\"range\"]", "Structure action", j)[0]   # MP3: Stage 1 = Trend ✓ + a structure action (Save stays off without one)
    return ok


def shot(page, name):
    if not SHOTS_ON: return
    os.makedirs(SHOTS, exist_ok=True)
    js(page, "()=>{ const s=document.createElement('style'); s.id='e2shot'; s.textContent='@media (max-width:600px){#tabsMain{display:none!important}}'; document.head.appendChild(s); }")
    page.wait_for_timeout(300)
    page.screenshot(path=os.path.join(SHOTS, "e2e1-%s.png" % name), full_page=False)
    js(page, "()=>{ const s=document.getElementById('e2shot'); if(s) s.remove(); }")


# ---------- Sat real-click steps ----------
def enter_btn(page, sym, grp="enter"):
    return page.locator(f'[data-re2-row="{sym}"][data-re2-grp="{grp}"] button').first


def place_from_today(page, sym, j):
    """Today Enter row → Place › → Confirm. Returns (ok, blockline)."""
    ok = click(page, enter_btn(page, sym), f"{sym} Enter row · Place", j)[0]
    page.wait_for_timeout(250)
    blk = sel_text(page, "[data-hf3-block]")
    dis = js(page, "()=>{ const y=document.querySelector('[data-pb2-yes]'); return y ? y.disabled : null; }")
    if blk or dis:
        return False, blk or "Confirm disabled"
    ok &= click(page, "[data-pb2-yes]", f"{sym} Confirm", j)[0]
    page.wait_for_timeout(300)
    return ok, None


def filled_from_today(page, sym, j):
    ok = click(page, enter_btn(page, sym, "check"), f"{sym} Check row · Filled", j)[0]
    page.wait_for_timeout(300)
    if page.locator("#cl2FillPx").count():   # CL2: Filled opens the entry-price sheet (prefilled with the planned entry) — Save keeps it
        ok &= click(page, "[data-cl2-fillsave]", f"{sym} Filled · Save price", j)[0]; page.wait_for_timeout(300)
    return ok


def manage_row(page, sym):
    return page.locator(f'[data-hf5-row="{sym}"]').first


def set_price(page, sym, px, j):
    ok = click(page, manage_row(page, sym).locator('[data-hf5-btn="price"]'), f"{sym} Price ›", j)[0]
    page.locator("#hf5Px").fill(str(px)); page.wait_for_timeout(150)
    ok &= click(page, "#csSave", f"{sym} Price Save", j, spa=True)[0]
    return ok


def move_stop_ui(page, sym, v, j):
    ok = click(page, manage_row(page, sym).locator('[data-hf5-btn="stop"]'), f"{sym} Move stop ›", j)[0]
    page.locator("#csStop").fill(str(v)); page.wait_for_timeout(200)
    err = js(page, "()=>{ const e=document.getElementById('csErr'); return e && e.style.display!=='none' ? e.textContent : ''; }")
    dis = js(page, "()=>{ const b=document.getElementById('csSave'); return b ? b.disabled : null; }")
    if err or dis:
        click(page, ".core-sheet button:has-text('Cancel')", "stop Cancel", j); return False, err
    ok &= click(page, "#csSave", f"{sym} Stop Save", j)[0]
    page.wait_for_timeout(300)
    return ok, ""


def close_ui(page, sym, exit_px, j, frac=None):
    # The middle of .l1 can hit an unrelated action. Click the symbol that
    # bubbles to the row and require each panel to open before continuing.
    symbol = manage_row(page, sym).locator(".l1 > b").first
    symbol.wait_for(state="visible")
    ok, reason = click(page, symbol, f"{sym} Manage row", j)
    assert ok, (sym, reason, DEAD[-1:])
    close_button = page.locator("#bdDr [data-bd-close]")
    close_button.wait_for(state="visible")
    ok, reason = click(page, close_button, f"{sym} Close trade", j)
    assert ok, (sym, reason, DEAD[-1:])
    page.locator("#closePosOverlay.show #cpExitPrice").wait_for(state="visible")
    if frac: ok &= click(page, f'#closePosOverlay [onclick="cpSetFraction({frac})"]', f"close {frac}", j)[0]
    page.locator("#cpExitPrice").fill(str(exit_px)); page.wait_for_timeout(150)
    ok &= click(page, "#cpConfirmBtn", f"{sym} Confirm close", j)[0]
    page.wait_for_timeout(500)
    # drawer may still be open after a close: close it
    if js(page, "()=>!!document.querySelector('[data-bd-close]')"):
        js(page, "()=>{ try{ bdDrawerClose(); }catch(e){} }")
    return ok


def goto(page, tab, j):
    return click(page, f'#tabsMain [onclick="switchTab(\'{tab}\')"], [onclick="switchTab(\'{tab}\')"]', f"tab {tab}", j, spa=True)[0]
