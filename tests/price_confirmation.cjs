'use strict';
// Offline regression for the price sheet. Keep the clock and both sides of the confirmation local.
const assert = require('node:assert/strict');
const html = require('node:fs').readFileSync(__dirname+'/../index.html','utf8');
function section(a,b){
  const start=html.indexOf(a), end=html.indexOf(b,start);
  assert(start>=0 && end>start,a);
  return html.slice(start,end);
}
const api = new Function(`
  const Calc = {${section('  wiAddDays(ds, n){','  wiTiers:')}};
  class Date extends globalThis.Date { constructor(...a){super(...(a.length?a:['2026-12-21T13:00:00Z']))} }
  const pxAuto={}, coreCardsRaw=[], writes=[], coreTrackOfCard=()=>'winner';
  let coreCardsList=[], coreCancelledList=[], coreDlg=null, pxMeta=null, pxErr=null, sheet='';
  const coreSheet=(_,s)=>sheet=s, coreSheetClose=()=>{sheet='';coreDlg=null};
  const coreWrite=(id,patch)=>writes.push([id,patch]), corePxIn=()=>{}, sdToast=()=>{};
  const fmt2=String, pxDateTxt=String, coreLastFriday=()=>'2026-12-18';
  ${section('function escHtml(', 'function todayISO(')}
  ${section('function pxYSym(', 'function pxStart(')}
  ${section('function pxFailedSymbols(', 'function corePxIn(')}
  return {
    writes, status:pxStatusHtml, sheet:()=>sheet,
    update(feed,meta,err,manual=90){
      pxAuto['AAA.BK']=feed; pxMeta=meta; pxErr=err;
      coreCardsRaw[0]={id:'card',ticker:'AAA',market:'TH',px:manual,pxDate:'2026-12-18'};
      coreApplyPx();
    },
    open:()=>corePxOpen('card'), ask:()=>corePxAutoAsk('card'), go:()=>corePxAutoGo('card')
  };
`)();
const closeDate='2026-12-18', feed={closeDate,close:85,ema10w:91};
for(const args of [
  [null],[{...feed,close:Infinity}],[{...feed,close:'85'}],[{...feed,close:0}],
  [{...feed,closeDate:'2026-02-30'}],[{...feed,closeDate:'2026-12-25'}],
  [{...feed,suspect:true}],[{...feed,daily:{date:closeDate,suspect:true}}],
  [feed,{failed:[{ySym:'AAA.BK'}]}],[feed,null,'offline']
]){
  api.update(...args); api.open();
  assert.doesNotMatch(api.sheet(),/data-c-useauto|data-px-autoline/);
  api.ask(); assert.doesNotMatch(api.sheet(),/data-pxauto-ok/);
  api.go();
  api.update(feed); api.open(); api.ask(); assert.match(api.sheet(),/data-pxauto-ok/);
  api.update(...args); api.go(); assert.equal(api.writes.length,0);
}
for(const args of [[{...feed,close:84}],[{...feed,ema10w:92}],[feed,null,null,95]]){
  api.update(feed); api.open(); api.ask(); api.update(...args); api.go();
  assert.equal(api.writes.length,0);
}
api.update(feed,null,'offline'); assert.match(api.status(),/unavailable/);
api.update(feed,{failed:[{ySym:'<b>'},{ySym:'BBB'}]});
assert.match(api.status(),/&lt;b&gt;, BBB/);
api.open(); assert.match(api.sheet(),/data-c-useauto/);
api.ask(); api.go(); api.go();
assert.deepEqual(api.writes,[['card',{px:null,pxDate:null,emaW:null}]]);
api.update({...feed,closeDate:'2026-12-11'}); api.open(); api.ask();
assert.match(api.sheet(),/older than your manual price/);
assert.equal(api.status(),'');
console.log('PASS automatic price confirmation, changed feed, partial refresh and manual price protection');
