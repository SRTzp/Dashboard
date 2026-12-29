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
  const flow={flowRankBy:'D',bdE:ctx.escHtml,rrgWaiting:x=>!!x.old,uid:'test',rrgLastGood:{},
    ffState:()=>({rrg:{rowsD:[b,a],rowsW:[{...b,relative5:3,quad:'lead'}]}})};
  vm.runInNewContext(section('flowRanking','v491IndustryHtml'),flow);
  const daily=flow.flowRanking();
  assert(daily.indexOf('AAA')<daily.indexOf('BBB'));
  assert(daily.includes('A &amp; B') && daily.includes('+1.25<small>Improving'));
  assert(daily.includes('-0.75<small>Lagging') && daily.includes('+3.00<small>Leading'));
  flow.flowRankBy='W';
  assert(flow.flowRanking().indexOf('BBB')<flow.flowRanking().indexOf('AAA'));
  assert.match(flow.flowRanking(),/rankPosition">—<\/span><b>AAA/);
  flow.ffState=()=>({rrg:{rowsD:[],rowsW:[]}});
  const cached=flow.flowRanking();
  assert.match(cached,/Cached · 5D \/ 5W/);
  assert.match(cached,/\+3.00<small>Leading/);
  assert.match(cached,/\+1.25<small>Improving/);
  assert.doesNotMatch(cached,/ยังไม่มีข้อมูล/);
  flow.uid='another';
  assert.doesNotMatch(flow.flowRanking(),/BBB|AAA|Cached/);
  flow.ffState=()=>({rrg:{rowsD:[a],rowsW:[b]}});
  flow.flowRanking();
  flow.ffState=()=>({rrg:{rowsD:[{...a,old:true}],rowsW:[{...b,err:'bad dates'}]}});
  assert.doesNotMatch(flow.flowRanking(),/BBB|AAA|Cached/);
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
  const host={hasAttribute:()=>false};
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
  assert.match(tape,/class="lr4-dot r" aria-hidden="true"><\/i>Risk-off/);
  assert.match(html,/--v491-flow-size: #fff;/);
  assert.match(html,/\[data-lr4-mood\] \.lr4-dot\.r \{background:#ff5757;display:inline-block/);
  for(const [label,color] of [['Risk-on','g'],['Mixed','a'],['Unknown','n']]){
    ui.lr2Mood=()=>({label});
    assert(ui.v491FlowTape().includes('class="lr4-dot '+color+' deMac"'));
  }
  ui.lr2Mood=()=>({old:true,label:'Risk-off'});
  state.em=true;
  assert(ui.v491FlowTape().includes('Brake'));
}
console.log('PASS Plan account filters, partial exits and Flow results');

// Quick Scan changes only the rendered trails. Check the production SVG for both sizes.
{
  const ctx={bdE:String,tw1NameAttr:()=>'',v491Parking:new Set(),rrgTf:()=>'D',innerWidth:390,innerHeight:844};
  vm.runInNewContext(html.slice(html.indexOf('const LR4_QC ='),html.indexOf('function lr4SpeedHtml(')),ctx);
  const rows=Array.from({length:23},(_,i)=>{
    const quad=['lead','imp','weak','lag','flat'][Math.min(4,Math.floor(i/5))];
    const ratio=100+(['lead','weak'].includes(quad)?1:-1)*(1+i%5);
    const mom=100+(['lead','imp'].includes(quad)?1:-1)*(5-i%5);
    return {sym:'T'+i,quad,ratio,mom,tailF:[100,100,101,101,102,102,103,103,ratio,mom]};
  });
  const snapshot=JSON.stringify(rows);
  assert.equal(ctx.scanPick(rows).map(x=>x.sym).join(','),'T5,T6,T7,T4,T3,T2,T19,T18,T10,T11');
  for(const tf of ['D','W'])for(const ph of [true,false]){
    ctx.rrgTf=()=>tf;
    const fit=ph?null:{w:650,h:260};
    const quick=ctx.lr4ChartHtml(rows,ph,fit);
    const full=ctx.lr4ChartHtml(rows,ph,fit,true);
    const dense=rows.map(r=>({...r,sym:'Q'+r.sym,tailF:r.tailF.map(v=>100+(v-100)*.015)}));
    const chart=ctx.lr4ChartHtml(dense,ph,fit);
    const labels=[...chart.matchAll(/<text class="pt" x="([^"]+)" y="([^"]+)"/g)];
    assert.equal(labels.length,10);
    for(const [,x,y] of labels){
      for(const [,xx,yy] of labels){
        if(x===xx && y===yy)continue;
        assert(Math.abs(x-xx)>55 || Math.abs(y-yy)>18);
      }
    }
    assert.equal(new Set(labels.map(m=>m[1]+','+m[2])).size,10);
    assert.equal(quick.match(/data-lr4-n="5"/g).length,10);
    assert(quick.includes(tf==='W'?'5-week':'5-day'));
    assert.equal(quick.match(/stroke-opacity="0.38"/g).length,10);
    assert.equal(quick.match(/<ellipse /g).length,40);
    assert.equal(chart.match(/data-lr4-n="5"/g).length,10);
    const partial=ctx.lr4ChartHtml(rows.map(r=>({...r,tailF:r.tailF.slice(-4)})),ph,fit);
    assert.equal(partial.match(/data-lr4-n="2"/g).length,10);
    assert(!partial.includes('stroke-opacity="0.38"'));
    assert.equal(full.match(/data-lr4-n="5"/g).length,23);
    assert.equal(new Set(full.match(/data-lr4-sec="T\d+"/g)).size,23);
  }
  assert.equal(JSON.stringify(rows),snapshot);
  console.log('PASS RRG selection, daily and weekly phone and desktop 10×5 / 23×5 and original data');
}

// My Ideas: keep each draft local to its owner and preserve the All order.
{
  const items=[{id:'recent',rank:4,late:1},{id:'old',rank:4,late:9},{id:'hit',rank:1},{id:'wrong',rank:0},{id:'rated',review:{result:'right'}}];
  const c={uid:'owner',myQ:'',myFilter:'all',myBuilt:'',nt1All:()=>items,
    nt1bIsDueMy:m=>!m.review,nt1bDueMy:m=>m,thaiToday:()=>'2026-12-25',NT1_RES:{right:'Right'}};
  vm.runInNewContext(html.slice(html.indexOf('const myReviewDrafts='),html.indexOf('function nt1HdIdea('))+
    section('nt1MyRows','nt1MySelect')+';this.drafts=myReviewDrafts;',c);
  assert.equal(c.nt1MyRows('due').map(x=>x.id).join(','),'wrong,hit,old,recent');
  assert.equal(c.nt1MyRows().length,5);
  assert.equal(c.myRowStatus(items[4]),'Reviewed · Right');
  assert.equal(c.myShortDate('2026-12-25'),'25 Dec');
  assert.equal(c.myShortDate('2027-01-03'),'3 Jan 2027');
  const field={dataset:{ideaId:'hit'},value:'draft',defaultValue:''};
  c.myReviewInput(field);
  assert.equal(c.drafts.get(c.myReviewKey('hit')).text,'draft');
  assert(!c.drafts.has(c.myReviewKey('old')));
  c.uid='other';assert(!c.drafts.has(c.myReviewKey('hit')));
  c.uid='owner';field.value='';c.myReviewInput(field);
  assert.equal(c.drafts.size,0);
  console.log('PASS My Ideas priority, counts, dates, reviewed state and draft isolation');
}

// Compact AI research list: search belongs to the dialog, never to the underlying list.
{
  const theme={name:'Chips',inner:{},I:{recheck:{date:'2026-12-20'}},kill:[],cands:[{sym:'APP',state:'study'},{sym:'NVDA'},{sym:'OLD',state:'park'}],key:'need'};
  const other={...theme,name:'Energy',key:'ready',cands:[]};
  const expired={kind:'trade',key:'expired',title:'Gold',me:{},ai:{asset_hint:'XAU'},u:{snoozeTo:'2027-01-01'},exp:'2026-12-10'};
  const c={ideaList:[],ideaRowsView:()=>[expired,theme,other],nt1AiState:v=>v,wlItemOf:s=>s==='NVDA'?{focus:true}:null,
    wl5Match:it=>it.focus,v491AiFilter:'all',thaiToday:()=>'2026-12-25',myShortDate:d=>d,trdArr:()=>[]};
  vm.runInNewContext(section('v491WatchAiData','aiBack'),c);
  assert(c.aiMatches(theme,' nvda '));
  assert(!c.aiMatches(theme,'OLD'));
  assert(c.aiMatches(expired,'XAU'));
  assert(c.aiMatches(other,'energy'));
  assert.equal(c.aiDate(expired,c.v491WatchAiData(expired),expired),'Expired 2026-12-10');
  assert.equal(c.aiDate(theme,c.v491WatchAiData(theme),theme),'Overdue · 2026-12-20');
  c.v491WatchAiQuery='missing';
  assert.equal(c.v491WatchAiRows().length,3);
  assert.equal(c.v491WatchAiRows().at(-1),expired);
  for(const [filter,want] of [['focus',theme],['need',theme],['ready',other]]){
    c.v491AiFilter=filter;
    assert.deepEqual(c.v491WatchAiRows(),[want]);
  }
  console.log('PASS AI Generated search, secondary ticker focus, filters, deadline and expiry');
}

{
  const dates=Array.from({length:51},(_,i)=>new Date(Date.UTC(2026,0,i+1)).toISOString().slice(0,10));
  const m={dates,asOf:dates.at(-1),volumes:[...Array(50).fill(100),175]};
  assert.equal(ctx.wrVolumeRatio(m),1.75);
  assert.equal(ctx.wrVolumeRatio({...m,relativeVolume:1.2}),1.2);
  assert.equal(ctx.wrVolumeRatio({...m,volumes:[...Array(50).fill(10),0]}),0);
  for(const changes of [{asOf:'2026-01-02'},{dates:dates.slice(1),volumes:m.volumes.slice(1)},
    {volumes:Array(51).fill(0)},{volumes:[null,...m.volumes.slice(1)]},{dates:[dates[1],...dates.slice(1)]}]){
    assert.equal(ctx.wrVolumeRatio({...m,...changes}),null);
  }
  console.log('PASS Momentum relative volume · provider, prior 50, zero, missing and mismatched data');
}
{
  const rrg={rowsD:[{sym:'IGV',quad:'lead'}],rowsW:[{sym:'IGV',quad:'imp'}]};
  let tf='D';
  const w={uid:'demo',rrgLastGood:{},wl5Sec:it=>it,ffState:()=>({rrg}),rrgTf:()=>tf,
    rrgWaiting:x=>x.old,WL5_QUAD:{lead:['','','leading'],imp:['','','improving']}};
  vm.runInNewContext(section('flowRrgView','v491IndustryHtml')+section('wrRotation','wrCard'),w);
  const read=()=>w.wrRotation({etf:'IGV'});
  assert.equal(read(),'leading');
  assert.equal(w.wrRotation({etf:'SMH'}),'—');
  tf='W';assert.equal(read(),'improving');
  rrg.rowsW=[];assert.equal(read(),'Cached · improving');
  w.uid='other';assert.equal(read(),'—');
  rrg.rowsW=[{sym:'IGV',quad:'lead',old:true}];assert.equal(read(),'—');
  console.log('PASS Momentum sector RRG · daily, weekly, missing, cache, user isolation and model mismatch');
}

// The Core overlay must never affect chart scaling, other strategies or plan data.
{
  const c={...ctx,wl1TrkOf:()=> 'ladder',td3Num:String,wrData:item=>item};
  vm.runInNewContext(section('cp1Zone','cp1HwTxt')+section('wrPrice','wrData')+
    section('wrPeriods','wrAnnual')+section('wrCoreResearch','wrPeriod'),c);
  const market={closes:[90,100,110]}, buyZone={lo:94,hi:97};
  const render=z=>c.wrPrice({market,buyZone:z},false);
  const chart=render(buyZone);
  assert.match(chart,/Buy zone <b>94–97/);
  assert.match(chart,/fill-opacity=".12"/);
  assert.equal(chart.match(/data-points="[^"]+"/)[0],render(null).match(/data-points="[^"]+"/)[0]);
  assert.doesNotMatch(render({lo:120,hi:130}),/fill-opacity=".12"/);
  assert.doesNotMatch(render({lo:97,hi:94}),/Buy zone/);
  c.wl1TrkOf=()=> 'winner';
  assert.doesNotMatch(render(buyZone),/Buy zone/);
  const ys=Array.from({length:5},(_,i)=>({end:(2021+i)+'-12-31',fyLabel:2021+i,sales:(i+1)*1e6}));
  const qs=Array.from({length:8},(_,i)=>({end:new Date(Date.UTC(2025,3*i+3,0)).toISOString().slice(0,10),salesYoY:i}));
  const research=(y,q)=>c.wrCoreResearch({}, {analysis:{core:{thesis:'<draft>'}}},y,q,()=> 'today');
  const card=research(ys,qs);
  assert.match(card,/5Y<\/button>.*8Q<\/button>/);
  assert.match(card,/FY2021 – FY2025/);
  assert.match(card,/Q1 FY25 – Q4 FY26/);
  assert.match(card,/&lt;draft&gt;/);
  assert.doesNotMatch(research([],[]),/data-period=/);
  assert.match(research([],qs.slice(-3)),/data-period="1" aria-pressed="true"[^>]*>3Q/);
  console.log('PASS Core zone isolation, financial ranges and partial history');
}
require('./business_review_sync.js');
{
  const png=fs.readFileSync(__dirname+'/../apple-touch-icon.png');
  assert.match(html,/<link rel="apple-touch-icon" sizes="180x180" href="\.\/apple-touch-icon\.png">/);
  assert.equal(png.subarray(1,4).toString(),'PNG');
  assert.deepEqual([png.readUInt32BE(16),png.readUInt32BE(20),png[25]],[180,180,2]);
  const r={thaiToday:()=>'2026-12-27',tdMonday:()=>'2026-12-28',posAddDaysISO:()=>'2026-12-21',
    wiManifest:()=>({assets:[{id:'XAUUSD'}]}),stkManifest:()=>({stocks:[{ticker:'COST'}]}),
    wl1Status:it=>({k:it.k}),wl1Bare:String,escHtml:String,v491WatchBtn:(label,fn,cls,attr)=>[label,fn,attr].join(' '),v491WatchKey:String};
  vm.runInNewContext(section('researchPrompt','td3WeekPrompt')+section('wl5Match','wl5RsOf')+
    html.slice(html.indexOf('function v491WatchFocus('),html.indexOf('// Watch research is advisory')),r);
  for(const k of ['hold','plan','addon','none']){
    const it={ticker:'COST',k,focus:true};
    assert.equal(r.wl5Match(it,'focus'),true);
    assert.match(r.v491WatchFocus(it),/★ wlFocusToggle.*aria-pressed="true"/);
    it.focus=false;
    assert.equal(r.wl5Match(it,'focus'),false);
    assert.match(r.v491WatchFocus(it),/☆ wlFocusToggle.*aria-pressed="false"/);
  }
  for(const [kind,schema] of Object.entries({idea:'idea@1',trade:'trade@1',facts:'living-thesis@1',thesis:'living-thesis@1',wi:'weeklyImpact/v2',stk:'stockNews/v1',pb:'macroPlaybook/v2'})){
    assert.ok(html.includes('data-ai-copy="'+kind+'"'));
    const t=r.researchPrompt(kind,'COST','compounder');
    const data=JSON.parse(t.split('\n').slice(2).join('\n'));
    assert.equal(data.schema,schema);
    if(kind==='facts'||kind==='thesis')assert.equal(data.sym,'COST');
    if(kind==='idea')assert.ok(data.kill[0].signal&&data.evidence.find(e=>e.dir==='against').found);
    if(kind==='pb')assert.equal(data.status,'draft');
  }
  console.log('PASS Watch stars, filters, home icon and AI prompt formats');
}
