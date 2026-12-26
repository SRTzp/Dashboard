// Exercise actual Screen renderers on the same fixtures as the weekly data job.
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const html=fs.readFileSync(__dirname+'/../index.html','utf8');
function block(a,b){
  const start=html.indexOf(a),end=html.indexOf(b,start);
  assert(start>=0&&end>start,a);
  return html.slice(start,end);
}
const env={
  escHtml:String,lr5Day:String,rs2Etf:r=>r.i==='Chips'?'SMH':'IGV',rs2Sec:()=>({etf:'SMH',quad:'imp'}),
  sectorSuggest:()=> 'SMH',rrgTf:()=> 'D',WL5_QUAD:{imp:['','','improving']},
  ux3Stale:()=>null,renderWatchlist(){},rs2Phone:()=>false,rs2Dat:()=>'',rs2Save(){},
  rs2Earn(){},rs2ShortName:()=>'',wlItemOf(){},rs2Has(){},rs2Px:String,wl2Pct:String,
  RS2_PAGE:40,rs2:{vol:10,preset:'leaders',rows:[],view:'ind',meta:{},asOf:'2026-12-21'},
  v491WatchMount(...args){env.screen=args.join(' ')},
  document:{querySelector:()=>({dataset:{key:'strong'}})}
};
vm.createContext(env);
vm.runInContext([
 block('let v491AiFilter =','function v491WatchDialog('),
 block('function wrPrice(', 'function wrData('),
 block('function screenPresets()', 'let v491WatchAddSymbol'),
 block('const RS2_PRESET_DEFAULTS =','let rs2 = {rows:'),
 block('function rs2PresetOk(', 'function rs2ScreenSort('),
 block('function rs2Groups(', 'function rs2IndRows('),
 block('function rs2IndSort(', 'function rs2IndFold('),
 block('function rs2Pick(', 'function rs2Reset('),
 block('function rs2StepPreset(', 'function rs2TkN('),
 block('function rs2Nf()', '\n')
].join('\n'),env);
const s=env.rs2;
for(const i of ['Chips','Software']){
 for(const [j,r] of [99,90,85,84,79,52].entries()){
   s.rows.push({i,t:i==='Chips'&&!j?'SLAB':i+j,r,m3:92,m1:j===2?59:91,o:j===1?-.3:-.15,c:52,cl20:[50,51,52]});
 }
}
s.meta.industryWeeks=['2026-12-14','2026-12-21'].map((week,i)=>({week,date:week,
  counts:JSON.stringify({Chips:i?[3,3,1,2]:[0,1,1,3],Software:[3,3,1,2]})}));
for(const [k,n,d] of [['leaders',3,3],['emerging',3,2],['pullback',1,0],['strong',2,-1]]){
 env.rs2Set('preset',k);
 const [x]=env.screenIndustryList();
 assert.equal(x.m,n);assert.equal(x.br,n/6);assert.equal(x.delta,d);
 env.screenIndustries({});
 assert.match(env.screen,/improving/);assert.match(env.screen,/breadthLine/);
 env.rs2IndOpen('Chips');
 assert.equal(s.rows.filter(env.rs2Match).length,n);
 env.screenMode('ind');
}
env.rs2StepPreset(-1);assert.equal(s.preset,'pullback');assert(!s.strong);
env.rs2Set('preset','leaders');env.rs2IndSort('delta');
assert.equal(env.screenIndustryList()[0].ind,'Chips');
env.rs2IndSort('delta');assert.equal(env.screenIndustryList()[0].ind,'Software');
env.screenIndustryJump('Chips','SLAB');
assert.equal(s.view,'stocks');assert.equal(s.sel,'SLAB');
const detail=env.v491WatchScreenCard(s.rows[0]);
assert.match(detail,/SLAB/);assert.match(detail,/TradingView/);assert.match(detail,/Breadth 3\/6/);
assert.doesNotMatch(detail,/Weekly matches/);
assert.match(detail,/Business snapshot.*Chips/);
const data={profile:{description:'Makes chips.'},financial:{quarters:[
  {epsYoY:999},{end:'2026-09-30',epsYoY:22.5,salesYoY:-3,margin:0}]}};
env.wlItemOf=()=>({market:'US',ticker:'SLAB'});env.wl5Why=()=>null;env.wrData=()=>data;
const card=()=>env.v491WatchScreenCard(s.rows[0]);
assert.match(card(),/Business snapshot.*2026-09-30.*Makes chips.*EPS YoY.*\+22.5%.*Sales YoY.*-3%.*Gross margin.*>0%/s);
assert.doesNotMatch(card(),/999%/);
data.financial.quarters[1].margin=null;assert.match(card(),/Gross margin<b>—/);
for(const item of [{market:'TH'},{market:'US',archived:true}]){
  env.wlItemOf=()=>({...item,ticker:'SLAB'});env.wl1TrkOf=()=>'';assert.doesNotMatch(card(),/Makes chips|EPS YoY/);
}
env.wlItemOf=()=>null;
console.log('PASS Screen snapshot, latest period, missing data, archived and Thai isolation');
env.screenMode('ind','Chips');
assert.equal(s.ind,'');assert.equal(s.isel,'Chips');
s.flowEtf='SMH';assert.equal(env.screenIndustryList().length,1);assert.equal(env.screenWeeks().length,0);
s.flowEtf='';s.meta.industryWeeks[0].week='2026-12-07';assert.equal(env.screenIndustryList()[0].delta,null);
s.meta.industryWeeks[0].week='2026-12-14';env.tdSettings=()=>({rs2Presets:{leaders:{rs12Min:99}}});
assert.equal(env.screenWeeks().length,0);
assert.doesNotMatch(env.screenClose({t:'X'}),/svg|NaN/);
console.log('PASS Screen groups, four presets, drilldown, SLAB, gaps, filters and custom rules');
// Never mix a stale Watch chart or a Thai namesake with the current US screen.
const priceRow={t:'SLAB',c:12,cl20:[10,11,12]};
assert.match(env.screenQuick(priceRow),/3D/);
assert.equal(env.screenQuick({...priceRow,c:13}),'—');
const researchItem={ticker:'SLAB',market:'US',marketData:{asOf:s.asOf,closes:Array(65).fill(12)}};
env.wlItemOf=()=>researchItem;
env.wrData=item=>({market:item.marketData});
env.wrPrice=(item,mini,n)=>mini?'sessions '+n:'full';
assert.equal(env.screenQuick(priceRow),'sessions 65');
assert.match(env.screenClose(priceRow),/screenChart/);
const alias={...priceRow,t:'BRK.B'};
researchItem.ticker='BRK-B';
env.wrData=item=>({...data,market:item.marketData});
assert.match(env.v491WatchScreenCard(alias),/Makes chips/);
assert.equal(env.screenQuick(alias),'sessions 65');
const collision={...alias,t:'BRKB'};
assert.doesNotMatch(env.v491WatchScreenCard(collision),/Makes chips|EPS YoY|nt1OpenStock|wlRestore/);
assert.match(env.screenQuick(collision),/3D/);
assert.doesNotMatch(env.screenClose(collision),/screenChart/);
researchItem.ticker='SLAB';
researchItem.market='TH';
assert.match(env.screenQuick(priceRow),/3D/);
researchItem.market='US';
researchItem.marketData.asOf='2025-01-01';
assert.doesNotMatch(env.screenClose(priceRow),/screenChart/);

// Old Watch entries without closes use only a matching US pack for this account.
vm.runInContext(block('function wrPrice(', 'function wrData('),env);
env.uid='fixture';env.wl1TrkOf=it=>it.track||'winner';env.wl1Status=()=>({k:'hold'});
const day=s.asOf, dates=Array.from({length:260},(_,i)=>new Date(Date.parse(day)-(259-i)*86400000).toISOString().slice(0,10));
const series={dates,closes:dates.map((_,i)=>100+i),volumes:dates.map(()=>1000)};
const row={t:'ZETA',chartPart:0,c:359,cl20:series.closes.slice(-20)};
const old={ticker:'ZETA',market:'US',marketData:{asOf:day}};
s.rows=[row];env.wlItemOf=()=>old;env.pack={ZETA:series};
vm.runInContext("screenPacks.set(JSON.stringify([uid,rs2.asOf,rs2.at,0]),pack)",env);
const price=env.wrPrice(old,false);
assert.match(price,/aria-valuemax="129"/);assert.match(price,/POC /);
assert.match(env.wrPrice({...old,track:'ladder'},false),/aria-valuemax="259"/);
assert.match(env.screenClose(row),/POC /);
assert.match(env.screenClose(row),/data-price-style="close"/);
series.opens=series.closes.map(v=>v-1);
series.highs=series.closes.map(v=>v+1);
series.lows=series.closes.map(v=>v-2);
// EMA can extend the axis far outside the visible price range. It must never move POC.
for(const w of [1440,390,430]){
  env.innerWidth=w;
  const centers=[10,500].map(seed=>{
    const closes=Array(130).fill(seed).concat(Array.from({length:130},(_,j)=>100+j%2));
    const item={ticker:'TEST',market:'US',screenLineOnly:true,screenMarket:{asOf:day,dates,closes,volumes:series.volumes}};
    const chart=env.wrPrice(item,false,130,true);
    const center=Number(chart.match(/POC \$([0-9.]+)/)[1]);
    assert(center>=100&&center<=101);
    item.screenMarket.closes=Array(130).fill(seed).concat(Array(130).fill(100));
    assert.doesNotMatch(env.wrPrice(item,false,130,true),/POC /);
    return center;
  });
  assert.equal(centers[0],centers[1]);
  console.log('PASS',w,'POC independent of EMA above and below visible closes');
}
const screenLineDetail=env.screenClose(row);
assert.match(screenLineDetail,/data-price-style="close"/);
assert.doesNotMatch(screenLineDetail,/priceBars|ohlcReadout/);
assert.match(screenLineDetail,/value="130" aria-pressed="true"[^>]*>6M/);
assert.match(screenLineDetail,/EMA 50/);
assert.match(screenLineDetail,/Vol \+0% vs 50D/);
assert.match(env.wrPrice(old,false),/data-price-style="ohlc"/);
assert.equal(env.screenQuick(row),env.wrPrice(old,true));
for(const n of [60,130,260]){
  const line=env.wrPrice(env.screenChartItem(row),false,n,true);
  assert.match(line,/data-price-style="close"/);
  assert.ok(line.includes('aria-valuemax="'+(n-1)+'"'));
  assert.match(line,/POC /);
}
assert.match(screenLineDetail,/POC /);
assert.match(screenLineDetail,/data-readonly="1"/);
assert.doesNotMatch(screenLineDetail,/wrFocus|NaN|Infinity/);
assert.match(env.screenQuick(row),/data-sessions="130"/);
assert.match(env.wrPrice(old,false,60),/aria-valuemax="59"/);
assert.equal(env.wrPrice({...old,market:'TH'},false),'');
assert.equal(env.screenMarket({...row,c:361},false),null);
env.uid='second';assert.doesNotMatch(env.screenClose(row),/POC /);
assert.match(env.screenClose(row),/20 sessions · Volume Profile unavailable/);
console.log('PASS Watch and Screen history, ranges, price checks and account isolation');

// Pre-chart closes seed the MA, while OHLC and volume cover only visible sessions.
env.uid='fixture';
series.closes=Array(200).fill(95).concat(series.closes);
for(const [chart,period] of [[env.wrPrice(env.screenChartItem(row),false,260,true),50],
                             [env.wrPrice({...old,track:'ladder'},false,260),200]]){
  assert.match(chart,new RegExp('EMA '+period+' '));
  assert.equal(chart.match(/<polyline points="([^"]+)" stroke="#8aa6c8"/)[1].trim().split(/\s+/).length,260);
  assert.match(chart,period===50?/data-price-style="close"/:/data-price-style="ohlc"/);
  assert.doesNotMatch(chart,/NaN|Infinity/);
}
assert.equal(env.wrChartMarket({ticker:'ZETA',market:'US'}).closes.length,460);
vm.runInContext(block('function rs2Earn(', 'function rs2PresetOk('),env);
env.rs2Item=()=>({next_check_date:'2027-02-04'});
env.wl5NextOf=it=>it.next_check_date;
env.lr5Utc=Date.parse;
env.thaiToday=()=>'2027-02-01';
assert.equal(env.rs2Earn(row),null);
assert.equal(env.rs2Earn({...row,nx:'2027-02-30'}),null);
assert.equal(env.rs2Earn({...row,nx:'2027-02-04'}).d,3);
console.log('PASS full 260-point Screen and Core EMA, earnings date isolation');

// The visible list and an already-open detail sheet upgrade together after a delayed read.
(async()=>{
  Object.assign(env,{setTimeout,clearTimeout});
  env.uid='delayed';
  env.activeTab='watch';env.wlView='screen';
  const quick={closest:()=>({dataset:{sym:row.t}})};
  const card=()=>({dataset:{key:row.t},querySelector:()=>null,classList:{replace(){}}});
  const phone=card(),desktop=card(),other=card();
  other.dataset.key='OTHER';
  env.document.querySelectorAll=selector=>selector.includes('.screenQuick')?[quick]:[phone,desktop,other];
  let reads=0,reply=null;
  const db=env.db={collection:()=>db,doc:()=>db,get:async()=>{reads++;return reply}};
  const flush=()=>new Promise(resolve=>setImmediate(resolve));
  assert.match(env.screenQuick(row),/Loading 6M/);
  assert.match(env.screenClose(row),/Loading 6M/);
  assert.doesNotMatch(env.screenClose(row),/20D|20 sessions/);
  await flush();
  assert.match(phone.innerHTML,/20 sessions/);
  assert.match(quick.innerHTML,/20D/);
  assert.doesNotMatch(desktop.innerHTML,/Loading/);
  reply={exists:true,data:()=>({asOf:day,series:JSON.stringify({ZETA:series})})};
  env.screenMarket(row,'quick');
  env.screenClose(row);
  await flush();
  assert.equal(reads,2);
  assert.equal(quick.innerHTML,env.screenQuick(row));
  assert.match(quick.innerHTML,/data-period="50" data-sessions="130"/);
  assert.equal(phone.innerHTML,desktop.innerHTML);
  assert.match(phone.innerHTML,/data-price-style="close"/);
  assert.match(phone.innerHTML,/aria-valuemax="129"/);
  assert.match(phone.innerHTML,/POC /);
  assert.equal(other.innerHTML,undefined);
  const gap={...series,volumes:series.volumes.slice()};
  gap.volumes[156]=null;
  env.uid='one-gap';
  reply={exists:true,data:()=>({asOf:day,series:JSON.stringify({ZETA:gap})})};
  env.screenClose(row);
  await flush();
  for(const el of [phone,desktop]){
    assert.match(el.innerHTML,/Estimated · 129\/130 sessions/);
    assert.match(el.innerHTML,/≈ POC /);
    assert.match(el.innerHTML,/aria-valuemax="129"/);
    assert.doesNotMatch(el.innerHTML,/NaN|Infinity|unavailable/);
  }
  assert.doesNotMatch(env.wrPrice(old,false),/POC /);
  gap.volumes[157]=null;
  env.uid='two-gaps';
  env.screenClose(row);
  await flush();
  assert.match(phone.innerHTML,/Volume Profile unavailable/);
  assert.doesNotMatch(phone.innerHTML,/POC /);
  env.uid='timeout';
  let expire;
  env.setTimeout=fn=>{expire=fn;return 1};
  db.get=()=>new Promise(()=>{});
  assert.match(env.screenClose(row),/Loading 6M/);
  expire();await flush();
  assert.match(phone.innerHTML,/20 sessions/);
  assert.match(quick.innerHTML,/20D/);
  assert.doesNotMatch(phone.innerHTML,/Loading/);
  console.log('PASS Screen delayed history, missing pack retry, shared read and selected stock isolation');
})().catch(e=>{console.error(e);process.exitCode=1});
