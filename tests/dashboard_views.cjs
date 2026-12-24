'use strict';
// Offline production-function tests, no browser, login or external calls.
const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm');
const html=fs.readFileSync(__dirname+'/../index.html','utf8');
function section(start,end){
  const i=html.indexOf('function '+start+'('),j=html.indexOf('function '+end+'(',i);
  assert(i>=0&&j>i);
  return html.slice(i,j);
}
const cache=new Map();
const ctx={
  URL,uid:'one',localStorage:{getItem:k=>cache.get(k)||null},thaiToday:()=>'2026-12-23',
  td6cSort:(_,s,list)=>list,td6bItemHtml:x=>'['+x.key+']',
  rrgSeries:rows=>rows,RRG_MODEL:1,RRG_BENCH:'SPY',rrgToday:()=>'2026-12-23',
  rrgCompute:()=>({}),rrgToWeekly:(dates,closes)=>({dates,closes,highs:closes,lastObs:dates,partial:true}),
  wrData:it=>it
};
vm.runInNewContext(section('wrValidateReview','wrReviewOpen')+section('escHtml','todayISO')+
  section('wrPrice','wrData')+section('todayPhases','td6bCardHtml')+
  section('bdSetup','bdColHtml')+section('rrgBuildRows','rrgMergeRow'),ctx);
const strategy={headline:'H',analysis:'A',snapshot:Array(4).fill(['Label','<img src=x>','B'])};
const x={ticker:'ABC',asOf:'2026-12-22',period:'Q3',momentum:strategy,core:strategy,
  sections:Array(6).fill(['K','V']),sources:[['IR','https://example.org']]};
assert.equal(ctx.wrValidateReview(x,'ABC'),x);
for(const patch of [{asOf:'2026-12-24'},{asOf:'2026-02-30'},{core:null},{momentum:{}},{sections:[]},
  {sources:[['X','javascript:alert(1)']]},{ticker:'OTHER'}]){
  assert.throws(()=>ctx.wrValidateReview({...x,...patch},'ABC'));
}
assert(!ctx.wrReviewGrid(strategy).includes('<img'));
cache.set(ctx.wrReviewKey('ABC'),JSON.stringify(x));
assert.equal(ctx.wrReadReview('ABC').period,'Q3');
ctx.uid='two';assert.equal(ctx.wrReadReview('ABC'),null);
assert.equal(ctx.wrPrice({market:{closes:[1,null,3]}},true),'');
const chart=ctx.wrPrice({market:{closes:Array(63).fill(10)}},false,20);
assert(chart.includes('EMA 20')&&!chart.includes('NaN'));
const items=['plan','ord','hold','plan','ideas'].map((sec,i)=>({key:i,sec,it:i===4?null:{status:sec,sx1b:i===0}}));
const out=ctx.todayPhases(items,new Set());
assert.equal(out.counts,'Setup 1 · เตรียมเข้า 2 · Holding 1');
assert.deepEqual(out.html.match(/\[\d\]/g),['[0]','[1]','[3]','[2]']);
const prices=a=>new Map(a.map((c,i)=>['d'+i,{c,h:c}]));
const rows=ctx.rrgBuildRows({s:'ABC'},{ABC:prices([100,100,102,104,108,110,130])},prices([100,100,101,102,103,104,105]));
assert(Math.abs(rows.d.relative5-25)<1e-8);
assert(Math.abs(rows.w.relative5-6)<1e-8);
console.log('PASS dashboard views · review validation, user isolation, charts, Today stages and relative returns');

assert.doesNotMatch(out.html,/Watch|day-ideas|\[4\]/);
assert.equal(items[4].sec,'ideas');
Object.assign(ctx,{
  focusLegacy:()=>false,v491Parking:new Set(),tdFocusHtml:()=>'',td6bCardHtml:port=>port,
  td6bDoNowHtml:()=>'<div>Action</div>',mpHeaderHtml:id=>'Risk-'+id+' ',
  td6bMarketHtml:()=>{throw Error('Market leaked onto Today')},
  td6cTodoHtml:()=>{throw Error('To do leaked onto Today')}
});
vm.runInNewContext(section('td6bDailyHtml','td6bFit').split('window.addEventListener')[0],ctx);
for(const account of ['main','family',null]){
  ctx.v491DailyModel=()=>({account,accounts:account?[account]:['main','family'],items,actionKeys:new Set()});
  const daily=ctx.td6bDailyHtml({});
  assert.match(daily,/class="matrix"/);
  assert.deepEqual(daily.match(/Risk-\w+/g),account?['Risk-'+account]:['Risk-main','Risk-family']);
  assert.doesNotMatch(daily,/Market|To do|Watch/);
}
console.log('PASS Today portfolio only, Main / Family / Both risk source');

// Daily and weekly rankings must keep each ETF's figures and quadrant paired.
{
  const a={sym:'AAA',name:'A & B',relative5:1.25,quad:'imp'};
  const b={sym:'BBB',name:'B',relative5:-0.75,quad:'lag'};
  const flow={flowRankBy:'D',bdE:ctx.escHtml,rrgWaiting:()=>false,
    ffState:()=>({rrg:{rowsD:[b,a],rowsW:[{...b,relative5:3,quad:'lead'}]}})};
  vm.runInNewContext(section('flowRanking','v491IndustryHtml'),flow);
  const daily=flow.flowRanking();
  assert(daily.indexOf('AAA')<daily.indexOf('BBB'));
  assert(daily.includes('A &amp; B') && daily.includes('+1.25<small>Improving'));
  assert(daily.includes('-0.75<small>Lagging') && daily.includes('+3.00<small>Leading'));
  flow.flowRankBy='W';
  assert(flow.flowRanking().indexOf('BBB')<flow.flowRanking().indexOf('AAA'));
}
// Render a complete long list, including a missing history and a Thai stock.
{
  const noop=()=>'',w={...ctx,wl1Trk:'winner',wl5Filter:'all',v491WatchSearch:'',v491WatchArchive:false,
    wlMobOpen:false,wl5Q:'',wl5RsOf:noop,wl5Status:()=>({label:'Holding'}),wl5Why:()=>({}),
    wl1HwDone:()=>false,wl1HwReq:()=>[1,2,3],wl1HwMissing:()=>[1],wc3Earn:noop,wrView:()=>({}),
    wrDisplayRs:()=>95,wl1Bare:x=>x,v491WatchKey:noop,v491WatchTitle:noop,v491WatchFocus:noop,
    v491WatchBtn:x=>x,v491WatchRow:x=>x,v491WatchNav:noop,v491WatchTag:noop,v491WatchSeg:noop,
    v491WatchBetween:noop,v491WatchFindDialog:noop,v491WatchMount:(host,mode,list)=>{host.list=list}};
  vm.runInNewContext(section('wrPrice','wrData')+section('v491WatchStocks','v491WatchAiData'),w);
  const rows=Array.from({length:25},(_,i)=>({sym:'TEST'+i,item:{market:i?'US':'TH',industry:'<test>'}}));
  w.wrData=it=>({market:{closes:it===rows[24].item?[]:[100,101]}});
  const host={};
  w.v491WatchStocks(host,rows,null,[],'');
  assert.equal((host.list.match(/data-v491-watch-stock/g)||[]).length,25);
  assert(host.list.includes('฿101.00') && host.list.includes('$101.00'));
  assert(host.list.includes('งาน 2/3') && host.list.includes('+1.00%'));
  assert(!host.list.includes('<test>') && !host.list.includes('NaN'));
}
console.log('PASS Flow rankings and Watch long list');

// Same aligned series drives the list preview, 6M / 1Y chart and volume profile.
{
  const dates=Array.from({length:260},(_,i)=>new Date(Date.UTC(2025,0,i+1)).toISOString().slice(0,10));
  const market={dates,asOf:dates.at(-1),closes:Array.from({length:460},(_,i)=>i+1),volumes:Array(260).fill(1000000)};
  const render=n=>ctx.wrPrice({market},false,n);
  assert(!render(130).includes('High 52W'));
  market.high52=market.closes.at(-1)*1.25;
  assert(render(130).includes('-20% จาก High 52W'));
  delete market.high52;
  const half=render(130),year=render(260);
  assert(half.includes('aria-valuemax="129"') && year.includes('aria-valuemax="259"'));
  assert.equal((year.match(/<rect /g)||[]).length,20);
  assert(half.includes('EMA 50')&&half.includes('435.50')&&half.includes('Vol 1.0M'));
  assert(render(0).includes('aria-valuemax="129"'));
  ctx.wl1TrkOf=()=>'ladder';
  assert(render(0).includes('aria-valuemax="259"'));
  const weekdays=dates.map((_,i)=>new Date(Date.UTC(2025,0,6+i+2*Math.floor(i/5))).toISOString().slice(0,10));
  const flat={...market,dates:weekdays,asOf:weekdays.at(-1),closes:Array(460).fill(100),relativeVolume:1};
  assert(ctx.wrPrice({market:flat},false).includes('40W 0.0% · 10W 0.0%'));
  flat.closes[459]=110;
  assert(ctx.wrPrice({market:flat},false).includes('40W +9.7% · 10W +8.9%'));
  assert(render(260).includes('EMA 200')&&render(260).includes('360.50'));
  delete ctx.wl1TrkOf;
  // Genuine daily OHLC only. An incomplete session falls back to the close series.
  const values=market.closes.slice(-260);
  market.opens=values.map((v,i)=>v+(i%2?1:-1));
  market.highs=values.map(v=>v+2);
  market.lows=values.map(v=>v-2);
  for(const [track,n] of [['winner',130],['ladder',260]]){
    ctx.wl1TrkOf=()=>track;
    const html=render(0);
    assert.match(html,/data-price-style="ohlc"/);
    assert.equal((html.split('class="priceBars"')[1].split('</g>')[0].match(/<path /g)||[]).length,n);
    assert(html.includes('O 461.00  H 462.00  L 458.00  C 460.00'));
    assert(html.includes('pocLevel')&&html.includes('at POC'));
  }
  delete ctx.wl1TrkOf;
  market.highs[0]=null;
  assert.match(render(260),/data-price-style="close"/);
  assert.match(render(130),/data-price-style="ohlc"/);
  market.volumes[259]=1000000000;
  // Final band contains closes 459 and 460 (1M + 1000M of 1059M).
  assert(render(60).includes('≈'+(100*1001/1059).toFixed(1)+'% at POC'));
  market.volumes[259]=1000000;
  delete market.highs;
  market.volumes[0]=null;
  assert(!render(260).includes('POC ')&&render(130).includes('POC '));
  market.volumes.fill(0);
  assert(!render(130).includes('NaN')&&!render(130).includes('POC '));
  market.closes.fill(101);
  assert(!render(260).includes('NaN'));
  assert(!ctx.wrPrice({market:{closes:[2,3]}},false).includes('POC '));
}
console.log('PASS Watch time ranges, EMA seeds, volume alignment and missing data');
{
  const state={pc:60,r:{},em:false}, account={id:'main',ports:['core']};
  const ui={acctList:[account,{id:'fam',ports:['core']}],sat7dAccts:()=>[account],
    lrBdNew:id=>id==='main'?[['S'],['F'],['D']]:[['F'],['D']],
    bdE:String,lr4Tab:'calendar',Calc:{pbQuarterOf:()=>'2026Q4'},
    rm1Eff:()=>({...state,sma:'SMA 20/50'}),lr2Mood:()=>({old:true,label:'Risk-off'}),RiskEngine:{compFactor:()=>.75}};
  vm.runInNewContext(section('dePortion','openClosePos')+section('dePlanOptions','dePlanForm')+
    section('v491FlowTape','bdMacroHtml'),ui);
  assert.equal(ui.dePlanOptions('main').map(x=>x[0]).join(''),'SFD');
  assert.equal(ui.dePlanOptions('fam').map(x=>x[0]).join(''),'D');
  for(const [total,step,qty] of [[11,1,5],[.07,.01,.03],[1500,100,700],[1,1,0]]){
    assert.equal(ui.dePortion(total,.5,step),qty);
    assert.equal(ui.deInvalidPartial(qty,total,step),qty===0);
    for(const v of [0,total,total+step,step/2,NaN])assert(ui.deInvalidPartial(v,total,step));
  }
  const tape=ui.v491FlowTape();
  for(const text of ['60%','75%','×0.60','×0.75','ข้อมูลเก่า'])assert(tape.includes(text));
  for(const label of ['Market','Mood','Risk-off','SMA 20/50','Equity','Credit','Playbook'])assert(tape.includes(label));
  state.em=true;
  assert(ui.v491FlowTape().includes('Brake'));
}
console.log('PASS Plan account filters, partial exits and Flow results');
