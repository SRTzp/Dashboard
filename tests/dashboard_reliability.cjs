'use strict';
// Exercise the shipped functions with a fixed clock. No browser, network or account access.
const assert = require('node:assert/strict');
const html = require('node:fs').readFileSync(__dirname+'/../index.html','utf8');
function section(a,b){
  const start = html.indexOf(a), end = html.indexOf(b,start);
  assert(start >= 0 && end > start, a);
  return html.slice(start,end);
}
const api = new Function(`
  const Calc = {${section('  wiAddDays(ds, n){','  wiTiers:')}};
  const RealDate = globalThis.Date;
  class Date extends RealDate { static now(){ return new Date().getTime(); } constructor(...a){super(...(a.length ? a : ['2026-12-21T09:00:00Z']));} }
  const thaiToday=()=>'2026-12-21', coreMarketOf=()=>'US', coreTrackOfCard=()=>'winner';
  const coreNorm=String, wlSymKey=String, pxAuto={}, coreCardsRaw=[];
  let coreCancelledList=[], coreCardsList=[];
  ${section('function pxYSym(', 'function pxStart(')}
  ${section('function portStockQuote(', '/* every account (the view')}
  ${section('const UX3_CLOSE_MIN', 'function ux3DataAsOf(')}
  ${section('function mt1StaleDays(', 'function mt1Reached(')}
  ${section('function nt1bPx(', 'const nt1bFmt')}
  ${section('function nt1bLevelPx(', '/* ── NT2')}
  ${section('function escHtml(', 'function todayISO(')}
  let bdMacroWk=0;
  const mon='2026-12-21', doc={events:{}, assets:{}}, wiDocs={[mon]:doc};
  const wiCurDoc=()=>doc, wiCurMon=()=>mon, wiAssetActive=k=>k!=='OFF';
  const sat7dLabel=String, bdE=escHtml, newsEvents=()=>[];
  ${section('const LR4_TR =', 'function lr4CalRender(')}
  return {doc, select:n=>{bdMacroWk=n}, events:lr4Events, grid:lr4CalGridHtml, agenda:key=>{v491AgendaFilter=key;return v491AgendaHtml()},
    quote:(market,f,now)=>{const clock=Date.now;Date.now=()=>RealDate.parse(now);try{return dashboardQuote({ticker:"ABC",market},f)}finally{Date.now=clock}},price:portStockQuote, level:()=>nt1bLevelPx({subject:{type:'stock',key:'ABC'}}),
    apply(feed,cards=[]){pxAuto.ABC=feed;coreCardsRaw.splice(0,coreCardsRaw.length,...cards);coreApplyPx();return coreCardsList;}};
`)();
let count=0;
function eq(a,b){assert.deepEqual(a,b);count++;}
const feed={close:80,closeDate:'2026-12-18'};
const main={ticker:'ABC',acct:'main',px:77,pxDate:'2026-12-18'};
const fam={ticker:'ABC',acct:'fam',px:65,pxDate:'2026-12-16'};
const cards=api.apply(feed,[main,fam]);
eq(cards.map(c=>c.px),[77,80]);
eq(cards.map(c=>api.price('ABC',c).price),[77,80]);
eq(fam.px,65);
eq(api.level().old,false);
for(const bad of [{closeDate:'2026-12-22'},{closeDate:'2026-02-30'},{closeDate:null},
    {close:Infinity},{close:-1},{suspect:true},{daily:{date:feed.closeDate,suspect:true}}]){
  eq(api.apply({...feed,...bad},[fam])[0].px,65);
  eq(api.price('ABC',fam).price,65);
  api.apply({...feed,...bad});eq(api.level(),null);
}
api.apply({...feed,closeDate:'2026-12-14'});
eq(api.level().old,true);
api.apply({...feed,daily:{date:'2026-12-21',close:88,suspect:false}});
eq(api.price('ABC',fam).price,88);
// A close remains current until the next completed session in that instrument's market.
const last=(market,date,now)=>api.quote(market,{daily:{date,close:110,suspect:false}},now);
eq(last('TH','2026-04-10','2026-04-15T12:00Z').stale,false);
eq(last('TH','2026-04-10','2026-04-16T09:40Z').stale,true);
eq(last('TH','2026-04-15','2026-04-16T09:40Z'),null);
eq(last('US','2026-11-25','2026-11-27T18:14Z').stale,false);
eq(last('US','2026-11-25','2026-11-27T18:15Z').stale,true);
eq(last('US','2026-11-27','2026-11-27T18:14Z'),null);
eq(last('US','2026-11-27','2026-11-29T18:00Z').label,'Last Close · 2026-11-27');
eq(api.quote('US',{rs:{last:92,lastDate:'2026-11-27'}},'2026-11-29T18:00Z').value,92);
eq(api.quote('US',{daily:{date:'2026-11-27',suspect:true,close:110},rs:{last:92,lastDate:'2026-11-27'}},'2026-11-29T18:00Z'),null);
const {events,assets}=api.doc;
events.mpc={title:'MPC',date_local:'2026-12-23',time_status:'unknown'};
events.eia={title:'Oil report',scheduled_at:'2026-12-24T14:00:00Z',time_status:'confirmed'};
events.btc={title:'Expiry',scheduled_at:'2026-12-25T17:30:00Z',time_status:'confirmed'};
events.out={...events.btc,scheduled_at:'2026-12-27T17:00:00Z'};
events.cancel={...events.eia,status:'cancelled'};
assets.BRENT={impact:'HIGH',event_refs:['eia']};
assets.GO={impact:'LOW',event_refs:[]};
assets.BTCUSD={impact:'HIGH',event_refs:['btc']};
assets.S50={impact:'MED',event_refs:['mpc']};
assets.OFF={impact:'HIGH',event_refs:['mpc']};
assets.USDJPY={impact:'LOW',event_refs:['mpc']};
eq(api.events().map(x=>x.id),['mpc','eia','btc']);
eq(api.events()[0].tier,'MED');
eq(api.events()[2].hm,'00:30');
eq(api.grid(true).includes('Sat 26'),true);
eq(api.agenda('BRENT').includes('Oil report'),true);
const week=api.agenda('');
eq((week.match(/agenda-row upcoming/g)||[]).length,1);
events.same={...events.eia,title:'Simultaneous release'};
assets.BRENT.event_refs.push('same');
eq((api.agenda('BRENT').match(/agenda-row upcoming/g)||[]).length,2);
assets.BRENT.event_refs.pop();
delete events.same;
eq((week.match(/class="agendaDate"/g)||[]).length,3);
eq(week.includes('ส. 26 ธ.ค.'),true);
eq(week.includes('class="agendaTime">รอเวลา<'),true);
eq(week.includes('class="agendaTime">21:00<'),true);
eq(week.includes('class="agendaTime">00:30<'),true);
eq(api.agenda('BRENT').includes('data-level="HIGH"'),true);
eq(api.agenda('BRENT').includes('Expiry'),false);
eq(api.agenda('GO').includes('No linked events'),true);
eq(api.agenda('XAUUSD').includes('No imported data'),true);
eq(api.agenda('USDJPY').includes('MPC'),true);
eq(api.agenda('').includes('data-asset="OFF"'),false);
delete assets.USDJPY;
eq(api.agenda('USDJPY').includes('Oil report'),true);
api.select(1);
eq(api.events(),[]);
eq(api.agenda('BRENT').includes('No imported data'),true);
eq(api.agenda('').includes('Oil report'),false);
// Exercise Today's capture listener. A rerender may remove or change the original action.
const route = new Function('options', `
  let acctActive='main', clicked=0, stopped=false, listen;
  const owner='fam', id='same-symbol-different-book';
  const action={dataset:{},getAttribute:()=> 'openFamily()'};
  const row={dataset:{todayOwner:owner,todayId:id},contains:()=>true,hasAttribute:()=>true};
  const button={...action,getAttribute:()=>options.changed?'different()':'openFamily()',
    getClientRects:()=>options.hidden?[]:[{}], click(){clicked++;}};
  const document={addEventListener:(type,handler)=>{listen=handler;},
    querySelector:()=>({querySelectorAll:()=>[button]})};
  const CSS={escape:String}, todayRefresh=()=>{}, re1Toast=()=>{};
  const bdById=()=>({acct:options.mismatch?'main':owner}), lr2AcctOf=x=>x.acct;
  const acctSwitch=account=>{if(!options.unsynced) acctActive=account;};
  ${section('// Switch through the normal sync guard', 'function todayRoute(')}
  listen({target:{closest:s=>{
    if(s==='[data-full-pick]')return options.pick?row:null;
    if(s==='#tabToday [data-today-owner]')return row;
    if(s==='[onclick]')return action;
    if(s==='details,[data-lev-key]')return options.details||options.lev?row:null;
    throw Error('Unexpected selector '+s);
  }},
    preventDefault(){stopped=true},stopImmediatePropagation(){}});
  return [acctActive,stopped,clicked];
`);
eq(route({pick:true}),['main',false,0]);
eq(route({details:true}),['main',false,0]);
eq(route({lev:true}),['main',false,0]);
eq(route({}),['fam',true,1]);
eq(route({mismatch:true}),['main',true,0]);
eq(route({unsynced:true}),['main',true,0]);
eq(route({hidden:true}),['fam',true,0]);
eq(route({changed:true}),['fam',true,0]);
const flow = new Function('rows','rs2',`
  const v491Parking=new Set();
  const ln4HotSectors=()=>rows, bdRrgRows=()=>rows, bdE=String, rrgTf=()=>'D';
  const LR4_QF={flat:'white'}, LR4_QC={flat:'grey'}, tw1NameAttr=()=>'';
  const rs2Etf=r=>r.etf, rs2MatchBase=r=>r.ok;
  ${section('function flowFocusLimit(', 'function flowLayout(')}
  ${section('function v491IndustryHtml(', 'function bdFlowTopRender(')}
  ${section('function lr4Pts(', 'function lr4SpeedHtml(')}
  ${section('function rs2Match(', 'function rs2MatchBase(')}
  return {flowFocusLimit,v491IndustryHtml,lr4ChartHtml,rs2Match};
`);
const sectors=[], filter={flowEtf:'SMH'}, view=flow(sectors,filter);
eq([720,768,800,900,1080].map(view.flowFocusLimit),[1,2,2,3,3]);
eq(view.v491IndustryHtml().includes('ยังไม่มีกลุ่มเด่น'),true);
for(const sym of ['SMH','XLK','XLY','XLF']){
  sectors.push({sym,etf:sym,name:sym,quad:'imp',ratio:99,mom:101});
  const markup=view.v491IndustryHtml();
  eq((markup.match(/data-etf=/g)||[]).length,Math.min(3,sectors.length));
  eq(markup.includes('data-etf="XLF"'),false);
}
for(const [w,h] of [[660,252],[950,363],[1240,543]]){
  // All four fixture groups are improving. Quick Scan selects three, expanded shows all four.
  const quick=view.lr4ChartHtml(sectors,false,{w,h});
  eq((quick.match(/data-lr4-sec=/g)||[]).length,3);
  const chart=view.lr4ChartHtml(sectors,false,{w,h},true);
  eq(chart.includes('viewBox="0 0 '+w+' '+h+'"'),true);
  eq(chart.includes('NaN'),false);
  for(const row of sectors) eq(chart.includes('data-lr4-sec="'+row.sym+'"'),true);
}
eq(view.rs2Match({etf:'SMH',ok:true}),true);
eq(view.rs2Match({etf:'SMH',ok:false}),false);
eq(view.rs2Match({etf:'XLK',ok:true}),false);
filter.flowEtf='';
eq(view.rs2Match({etf:'XLK',ok:true}),true);
console.log(count+' offline dashboard checks passed');

require('./book_sync.js');
