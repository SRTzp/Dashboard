'use strict';
const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm');
const html=fs.readFileSync(__dirname+'/../index.html','utf8');
const s={RiskEngine:require('../risk-engine.js'),Number,console};
const code=html.slice(html.indexOf('function entryAllocation('),html.indexOf('function td6bItemHtml('));
vm.runInNewContext(code,s);
let count=0;
function eq(x,y){assert.deepEqual(JSON.parse(JSON.stringify(x)),y);count++}
const stock={status:'hold',kind:'core',ref:{acct:'main',lots:[{qty:100,px:90}]},levels:[{px:90},{px:96},{px:98}],placed:new Set([1])};
const st=(item,account='main',port='comp',trade)=>s.entryStages(item,account,port,trade).map(x=>x.state);
eq(st(stock),['filled','pending','empty']);
eq(st(stock,'family'),[]);
eq(st({...stock,status:'ord'}),['empty','pending','empty']);
eq(st({...stock,status:'plan',levels:[{}]}),[]);
eq(st({...stock,placed:new Set()}),['filled','empty','empty']);
stock.ref.ln4={stockPartial:{1:{qty:20,px:96}}};
eq(st(stock),['filled','partial','empty']);
const lev={kind:'sat',status:'hold',ref:{accts:{main:{trade_id:'t'}}}};
const trade={status:'open',id:'t',entry:100,qty:.1,entry2Plan:{px:104,lot:.1},orderSnap:{acct:'main',orders:[{},{}]}};
eq(st(lev,'main','sat',trade),['filled','pending']);
eq(st(lev,'main','sat',{...trade,orderSnap:null}),['filled','empty']);
eq(st(lev,'main','sat',{...trade,status:'closed'}),[]);
eq(st(lev,'main','sat',{...trade,id:'x'}),[]);
eq(st(lev,'family','sat',trade),[]);
eq(st(lev,'main','sat',{...trade,orderSnap:{acct:'family'}}),[]);
eq(st(lev,'main','sat',{...trade,entry2Plan:null}),['filled']);
const q={port:'comp',locked:48000,spent:0,openRisk:0,room:48000,price:100,stop:90,unit:1,step:100,min:100,allowed:100000,stages:[]};
const quote=p=>s.entryQuote({...q,...p}),one=[{state:'filled'}],two=one.concat(one);
eq(quote({}).qty,1200);
eq(quote({stages:one,price:105,spent:12000,openRisk:12000}).qty,1600);
eq(quote({stages:two,price:110,spent:36000,openRisk:36000}).after,48000);
eq(quote({stages:two.concat(one)}).ok,false);
eq(quote({stages:two,port:'mom'}).ok,false);
eq(quote({stages:one,port:'mom',spent:46000,openRisk:0}).qty,200);
eq(quote({stages:one,port:'sat',short:true,stop:110,unit:100,step:.01,min:.01}).qty,24);
eq(quote({port:'sat',short:true}).ok,false);
eq(quote({room:2401}).qty,200);
eq(quote({allowed:799}).qty,700);
eq(quote({minDistance:20}).qty,600);
for(const p of [{locked:NaN},{room:null},{step:0},{min:0},{allowed:undefined},{spent:48000},{openRisk:48000},{unit:Infinity},{room:999},{stages:[{state:'partial'}]},{stages:[{state:'pending'}]}])eq(quote(p).ok,false);
trade.entry2Plan.split=true;
trade.entry2Plan.step=.01;
eq(s.entryLevFill(trade,105,.015,'2026-12-21'),false);
eq(s.entryLevFill(trade,105,.2,'2026-12-21'),false);
eq(s.entryLevFill(trade,105,.04,'2026-12-21'),true);
eq(st(lev,'main','sat',trade),['filled','partial']);
eq(trade.orderSnap.orders[1].qty,.06);
eq(s.entryLevFill(trade,110,.06,'2026-12-21'),true);
eq(st(lev,'main','sat',trade),['filled','filled']);
eq(trade.qty,.2);
eq(Math.round(trade.entry*100),10400);
eq(s.entryLevFill(trade,110,.06,'2026-12-21'),false);
const lock={account:'main',port:'mom',budget:1000,price:100,stop:90,qty:50};
function first(changes={},fx=1){
 const m={qty:100,money:1000,moneyPct:.4};
 s.entryFirstLimit(m,{...lock,...changes},'main','mom',100,90,fx,1,1);
 return m;
}
eq(first().qty,50);eq(first().money,500);
for(const changes of [{account:'fam'},{port:'comp'},{price:99},{stop:91},{budget:990},{qty:51},{qty:0}])eq(first(changes).blocked,true);
eq(first({},1.02).blocked,true);

// Run the shipped sizing and order functions against an actual offline risk ledger.
const A=require('../re1-adapter.js');
const signal={sma:[20,50],adj:true,state:'green',inputs_asof:{a:'2026-12-15'}};
const main={trades:[],settings:{fx:35,capital:{core:1e6},equitySnapshots:[
  {bkkDate:'2026-12-01',equity:1e6,confirmed:true,fx:35},
  {bkkDate:'2026-12-14',equity:1e6,confirmed:true,fx:35}]}};
const src={now:Date.parse('2026-12-16T12:00:00+07:00'),accounts:[{id:'main'}],books:{main},cards:[],ideas:[],
  costsOn:false,ff:{ratios:{ACWI_BIL:signal,HYG_IEI:signal}},specs:{GOLD:{cur:'THB',contract:1}},portCur:{core:'THB',satB:'THB'}};
Object.assign(s,{acctActive:'main',Re1Adapter:A,tdCanWrite:()=>true,lr2AcctOf:i=>i.acct,
  re1L:()=>A.live(src,'main'),getBookSafe:()=>main,ftHwDone:()=>true,ps1StockMin:()=>({}),
  coreCtxC:()=>({}),coreView:c=>({qty:c.lots.reduce((sum,x)=>sum+x.qty,0),stop:c.stop,div:1,mk:c.market,trk:c.track}),
  coreErr:null,wl1Check:()=>({ok:true}),wl1FullQty:c=>c.plan.ps1.qtyFull,wl1LevelQty:(c,i)=>c.plan.ps1.rows[i].qty,
  pc2RowPlanned:()=>false,pc2PlanRisk:()=>1,focusLegacy:()=>false,td6bE:String});
Object.assign(s,{SAT_RR_MIN:1.5,satE2On:()=>false,satV3SideOf:i=>i.bias,window:s});
Object.assign(s,{wlSymCmp:String,wl1Bare:String,wlItemOf:()=>({}),wl1HwDone:()=>true,
  coreEff:c=>({kind:c.status}),coreMarketOf:()=> 'TH',bdMissed:()=>false,coreCardsList:[]});
for(const fn of ['pc2FirstFill','pc2RowPlanned','wl1Lot','wl1PlanRows','wl1PlacedSet','wl1HeldQty',
  'wl1WorkingQty','wl1Agg','wl1Check','wl1LevelQty','re1PlanGate','wl1PlaceFailure','satRrCheck','satRrFmt','satE2Avg','wrongSideOf','pc2Rows','re1StockSpec','re1CardModel','coreTrackOfCard','td6bPortOf','ps1AddCalc','mpStockTerms','mpStockPlacement','mpStockWorking','mpStockFill']){
  const start=html.indexOf('function '+fn+'(');
  assert.ok(start>0);
  let fnBody='';
  for(const line of html.slice(start).split('\n')){
    fnBody+=line+'\n';
    if(!line.includes('}'))continue;
    try{new vm.Script(fnBody).runInContext(s);break;}catch(err){if(err.name!=='SyntaxError')throw err}
  }
  assert.equal(typeof s[fn],'function');
}
for(const port of ['comp','mom']){
 const c={id:'ABC',acct:'main',ticker:'ABC.BK',track:port==='comp'?'ladder':'winner',market:'TH',strategy:'W',status:'plan',lots:[],
   plan:{entry:100,stop:90,ps1:{rows:[{px:100,qty:400}],qtyFull:400}}};
 src.cards=[c];main.trades=[];
 const it={kind:'core',ref:c,acct:'main',id:'ABC',sym:c.ticker,status:'plan',entry:100,sl:90,nl:1};
 const first=s.entrySizing(it,100);
 assert.ok(first.ok,JSON.stringify(first));
 eq(first.qty,port==='comp'?100:200);
 c.entrySplit=s.entryLock(first);c.plan=s.entryStockPlan(c,first);
 eq(s.re1CardModel(c,null,100,90,0).m.qty,first.qty);
 c.ln4={placedAt:'2026-12-16T02:00:00Z',...s.mpStockPlacement(c,0)};
 const lot={date:'2026-12-16',n:1,px:100,qty:first.qty,stop:90};
 const fill=s.mpStockFill(c,0,lot);
 c.lots=fill.lots;c.ln4={};c.status='open';c.stop=90;c.trade_id='abc';
 main.trades=[{id:'abc',sym:c.ticker,port:'core',status:'open',entry:100,qty:first.qty,sl:90,sl0:90,mult:1,bias:'Long',cur:'THB',date:lot.date}];
 it.status='hold';it.levels=[{px:100}];
 eq(s.todaySteps(it).length,port==='comp'?3:2);
 const fam={...c,id:'other',acct:'fam',lots:[{qty:400}],ln4:{}};
 s.coreCardsList=[c,fam];
 s.bdById=()=>it;
 eq(s.wl1Check(c.ticker,c.track,100,{account:'fam'}).ok,false);
 eq(s.wl1Check(c.ticker,c.track,100,{account:'main'}).ok,true);
 eq(s.wl1Check(c.ticker,c.track,100,{account:'main'}).held,first.qty);
 eq(s.pc2RowPlanned(c,1),false);
 const next=s.entrySizing(it,105);
 assert.ok(next.ok,JSON.stringify(next));eq(next.qty,100);
 eq(s.entrySizing({...it,acct:'fam'},105).ok,false);
 eq(s.entrySizing({...it,lvOrdered:true},105).ok,false);
 const prospective={...c,plan:s.entryStockPlan(c,next)};
 eq(s.wl1PlaceFailure(prospective,1,true),'');
 c.plan=prospective.plan;
 c.ln4={placedLv:{1:'2026-12-16T04:00:00Z'},...s.mpStockPlacement(c,1)};
 eq(s.mpStockWorking(c,1).qty,100);
 const staged={...c,entrySplit:{...c.entrySplit,units:[1,1]}};
 const cancel=s.entryCancelStock(staged,1,null);
 eq(cancel.plan.ps1.avgEntry,100);
 eq(cancel.plan.ps1.qty,first.qty);
 eq(cancel.plan.ps1.riskMoney,first.qty*10);
 eq(cancel.entrySplit.units,[1]);
 eq(cancel.entrySplit.budget,first.locked);
 const part=s.entryCancelStock(staged,1,{px:104,qty:50,date:lot.date});
 eq(part.plan.ps1.qty,first.qty+50);
 eq(part.plan.ps1.avgEntry,(first.qty*100+5200)/(first.qty+50));
 eq(part.plan.ps1.rows[1].qty,50);
 eq(s.entryCancelStock(staged,2,null),null);
 eq(s.entryAction(it,{k:'manage',blocked:true,label:'blocked'}).label,'blocked');
 eq(s.entrySizing(it,105).ok,false);
 const second=s.mpStockFill(c,1,{date:lot.date,n:2,px:105,qty:100,stop:90});
 c.lots=second.lots;c.ln4={};
 const t=main.trades[0];t.entry=next.avg;t.qty+=100;
 eq(s.entrySizing(it,100).ok,port==='comp');
 if(port==='comp'){
   const third=s.entrySizing(it,100);
   eq(third.qty,100);
   eq(s.wl1PlaceFailure({...c,plan:s.entryStockPlan(c,third)},2,true),'');
 }
}
const idea={id:'gold',asset:'GOLD',bias:'Long',entry:100,sl:90,tp:140,v2:true,pb_acct:'main',accts:{},status:'plan'};
const sat={id:idea.id,ref:idea,kind:'sat',acct:'main',status:'plan',entry:100,sl:90,sym:'GOLD'};
src.cards=[];src.ideas=[idea];main.trades=[];
s.satV2PlanCalc=(i,id,_,isAddition)=>{
 const m=A.sizeSat(s.re1L(),{entry:i.entry,stop:i.sl,tp:i.tp,side:'long',cond:{ema50:true,structure:true},product:'GOLD',mult:1,fx:1,lotStep:1,minLot:1,ideaId:'s:gold',isAddition});
 return {re1:m,chosen:{cfg:{contract:1,cur:'THB',lotStep:1,minLot:1}},lot:m.qty};
};
const startLev=s.entrySizing(sat,100);
assert.ok(startLev.ok,JSON.stringify(startLev));eq(startLev.qty,125);
idea.entrySplit=s.entryLock(startLev);
const order={entry:100,stop:90,qty:startLev.qty,mult:1};
const open={id:'goldT',sym:'GOLD',port:'satB',bias:'Long',status:'open',cur:'THB',qty:125,entry:100,sl:90,sl0:90,date:'2026-12-16',mult:1,satIdea:'gold',orderSnap:{acct:'main',t:'2026-12-16T01:00:00Z',orders:[order]}};
idea.accts.main={trade_id:open.id};main.trades=[open];sat.status='hold';
const secondLev=s.entrySizing(sat,105);
assert.ok(secondLev.ok,JSON.stringify(secondLev));eq(secondLev.qty,83);
eq(s.entrySizing(sat,118).ok,false);
eq(s.entrySizing({...sat,acct:'fam'},105).ok,false);
open.entry2Plan={px:105,lot:83,step:1,split:true,unit:1,cap:1250,stop:90,budget:2500};
const placedAt='2026-12-16T04:00:00Z';
open.orderSnap.orders.push({...order,entry:105,qty:83,at:placedAt});
const snapshot=()=>JSON.parse(JSON.stringify(open));
const pending=()=>s.re1L().ideas.find(x=>x.id==='s:gold').workingOrders;
eq(pending()[0].at,Date.parse(placedAt));
const empty=snapshot();
eq(s.entryCancelLev(empty),true);
eq(empty.orderSnap.orders.length,1);
eq(s.entryCancelLev(empty),false);
eq(st(sat,'main','sat',empty),['filled','empty']);
const partial=snapshot();
eq(s.entryLevFill(partial,105,40,'2026-12-16'),true);
eq(s.entryCancelLev(partial),true);
eq(st(sat,'main','sat',partial),['filled','filled']);
eq(partial.qty,165);
eq(partial.entryFills[1].qty,40);
eq(s.entryLevFill(partial,105,43,'2026-12-16'),false);
const over=snapshot();
eq(s.entryLevFill(over,107,83,'2026-12-16'),true);
eq(over.re1Flags,['FILL_OVER_LIMIT']);
eq(s.entrySizing(sat,105).ok,false);
eq(s.entryLevFill(open,105,83,'2026-12-16'),true);
eq(s.entrySizing(sat,105).ok,false);
eq(pending().length,0);
eq(open.re1Flags||[],[]);
eq(s.entryCancelLev(open),false);
// A split holding must expose exactly one entry target without opening parked details.
{
 const empty=()=>'', no=()=>false;
 const ctx={...s,acctList:[],focusLegacy:no,focusTodayStage1:no,focusTodayReady:no,
  vs2Price:String,td6bE:String,td6cQ:String,td6cAct:()=>({k:'manage',label:'Manage ›'}),
  vs2Direction:empty,vs2Row:()=>null,td6bAttr:empty,todayOwner:empty,todayTag:empty,
  td6cBtn:empty,v491TodayActionLabel:empty,lr2AcctOf:it=>it.acct,td6bPortOf:()=> 'comp',v491Parking:{has:no}};
 const extract=name=>{const a=html.indexOf('function '+name+'(');assert(a>=0);return html.slice(a,html.indexOf('\n}',a)+2)};
 vm.runInNewContext(code+'\n'+extract('v491RowDisclosure')+'\n'+extract('todayTask')+'\n'+extract('td6bItemHtml'),ctx);
 const it={id:'held',sym:'NVDA',kind:'core',status:'hold',acct:'main',
  ref:{acct:'main',lots:[{qty:10,px:100}],entrySplit:{account:'main',port:'comp'}}};
 const render=()=>ctx.td6bItemHtml({it,key:'b:held',sec:'hold',sym:it.sym,port:'comp'},false);
 const row=render(), visible=row.split('<details')[0];
 eq((row.match(/data-entry-id="held"/g)||[]).length,1);
 eq(visible.includes('class="entryDots"'),true);
 eq([...visible.matchAll(/<i aria-hidden="true" class="(\w+)"/g)].map(m=>m[1]),['filled','empty','empty']);
 it.ref.entrySplit.account='fam';
 eq(render().includes('data-entry-id="held"'),false);
 delete it.ref.entrySplit;
 eq(render().split('<details')[0].includes('data-entry-id="held"'),false);
}
console.log(count+' entry checks passed');
