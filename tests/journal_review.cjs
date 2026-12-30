'use strict';
const assert=require('node:assert/strict'),vm=require('node:vm');
const src=require('node:fs').readFileSync(__dirname+'/../index.html','utf8');
const section=(a,b)=>src.slice(src.indexOf(a),src.indexOf(b,src.indexOf(a)+1));
const main=[{id:'a',qty:1,entry:100,exitPrice:90,sl0:90,exitReason:'sl',cur:'USD',status:'closed'},
  {id:'b',qty:1,entry:100,exitPrice:130,review:{why:'disc'},cur:'USD',status:'closed'}];
const fam=[{id:'a',qty:1,entry:100,exitPrice:170,sl0:90,cur:'THB',exitFx:35,status:'closed',review:{why:'planned'}}];
const books={main:{trades:main,settings:{fx:33}},fam:{trades:fam,settings:{fx:34}}};
const env={uid:'user',thaiToday:()=> '2026-12-25',PORTS:{satB:{cur:'USD'},core:{cur:'USD'}},re1CostsOn:()=>false,
  re1Accts:()=>['main','fam'],LR5:{port:'all'},lrSwIds:()=>['main','fam'],acctList:[{id:'main'},{id:'fam'}],
  withAccount:(id,fn)=>{env.state=books[id];fn()},sl0Of:t=>t.sl0,jBucketOf:()=> 'winner',lr5InPeriod:()=>true,tradeOffPlan:t=>!!t.offPlan,
  getBook:id=>books[id],document:{querySelectorAll:()=>[]},render(){},lr5SheetClose(){},saveBook:id=>{env.saved=id}};
vm.createContext(env);
vm.runInContext([
  section('const PRODUCTS =','function productCustomMap'),section('function lr5cIsFut','function portLeg'),
  section('let weekendBook=', 'function weekendSelect('),
  section('function wk2Data','function wk2Rtxt'),section('function ps1Positions','/* principal risk already'),
  section('function computePortHoldingsBySymbol','function computePortHoldingsByIndustry'),
  section('function tradeCur(','function portCapTHB'),section('function realizedROf','function holdingDaysOf'),
  section('function riskOf(','function riskTHBOf'),section('function posOpenRisk','/* วันนี้เวลาไทย'),
  section('let closePosId =','/* ── 7E-2b-2'),section('function productFor(','function sat7dBrokerOpts'),
  section('function productCustomMap','function productCustomClean'),
  section('function re1CloseCostsRead','function re1Toast'),

  section('function realizedPnlOf','function re1CostsRecorded'),
  section('const LR5_WHY =','const LR5_EXIT_EN'),section('const LR5_EXMAP','function lr5Day'),
  section('function lr5WhyOf','function lr5NotTaken'),section('function lr5Stats','function lr5Scope'),
  section('function lr5Find','function lr5Pick'),section('function lr5Save','function lr5SheetClose')
].join('\n'),env);
const t={exitDate:'2026-12-25'};
env.lr5CaptureFx(t,{fx:35});env.lr5CaptureFx(t,{fx:99});assert.equal(t.exitFx,35);
const back={exitDate:'2026-12-01'};env.lr5CaptureFx(back,{fx:32});assert.equal(back.exitFx,undefined);
const legs=[{...main[0],exitFx:30},{...main[1],exitFx:32}];
assert.equal(env.lr5Cash(legs,40).thb,660);
assert.equal(env.lr5Cash(legs,40).estimateThb,false);
assert.equal(env.lr5Cash(main,0).thb,null);
assert.equal(env.lr5Cash(main,0).usd,20);
assert.equal(env.lr5Cash(main,33).estimateThb,true);
assert.equal(env.lr5Cash(fam,33).usd,2);
const rows=env.LR5.rows=env.lr5Collect(),stats=env.lr5Stats(rows,[]);
assert.deepEqual([stats.followed,stats.confirmed,stats.toReview,stats.nR,stats.rSum,stats.thb],[1,2,1,2,6,730]);
const x=env.lr5Find('main:a'),y=env.lr5Find('fam:a');
assert.equal(x.plan.k,'pending');
main[0].offPlan=true;
const flagged=env.lr5Collect();
assert.equal(flagged.find(row=>row.key==='main:a').plan.tx,'× Off plan');
const pending=env.lr5Stats(flagged,[]);
assert.deepEqual([pending.confirmed,pending.disc,pending.toReview],[2,1,1]);
delete main[0].offPlan;
env.LR5.sel=x.key;env.LR5.draft={why:'',lesson:'draft'};
env.lr5DraftChanged();env.lr5Save();assert.equal(env.saved,undefined);
assert.equal(env.lr5DraftFor(x).lesson,'draft');assert.equal(env.lr5DraftFor(y).lesson,'');
env.LR5.draft={why:'stop',lesson:''};env.lr5Save();
assert.equal(env.saved,'main');assert.equal(main[0].review.why,'stop');assert.equal(fam[0].review.why,'planned');
assert.equal(env.lr5DraftFor(x).lesson,'');
assert.equal(env.lr5Stats(env.lr5Collect(),[]).confirmed,3);
console.log('PASS Journal FX per exit, review status, missing stops, draft and account isolation');
const future={id:'f',status:'closed',port:'satB',entry:900,exitPrice:930,qty:4,cur:'THB',sl0:880};
for(const [sym,point] of [['S50Z26',200],['GO',300]]){
  for(const mult of [1,point]){
    const trade={...future,sym,mult};
    main.push(trade);
    const get=()=>env.lr5Collect().find(x=>x.key==='main:f');
    assert.deepEqual([get().pnl,get().r,get().mult],[120*point,1.5,point]);
    assert.equal(trade.mult,mult);
    trade.bias='Short';assert.equal(get().pnl,-120*point);
    trade.port='core';trade.mult=1;assert.equal(get().pnl,-120);
    main.pop();
  }
}
console.log('PASS Journal futures point values, R and stock isolation');
env.re1CostsOn=()=>true;
const position={id:'scale',port:'core',qty:10,entry:100,entryFee:5,cur:'USD',sl0:90,status:'open'};
main.push(position);
// Keep two exits in the same millisecond distinct in the fixture.
vm.runInContext('let seq=0; Math.random=()=>++seq/10',env);
const close=costs=>env.cpPartialLeg(position,'main',3,110,'2026-12-25',costs);
const first=close({fees:2,swap:1});
first.review={why:'planned',lesson:'Keep the stop'};
const group=()=>env.lr5Collect().find(x=>x.ids.includes(first.id));
assert(group().reviewed);
const second=close({fees:1});
assert.equal(group().reviewed,false);
assert.equal(group().why,'');
assert.equal(group().lesson,'Keep the stop');
assert.equal(group().plan.k,'pending');
Object.assign(position,{status:'closed',exitPrice:110,exitDate:first.exitDate});
assert.deepEqual([first.entryFee,second.entryFee,position.entryFee],[5,0,0]);
assert.equal(group().pnl,91);
assert.equal(group().r,.91);
env.re1CostsOn=()=>false;assert.equal(group().pnl,100);
console.log('PASS partial exits charge entry once, preserve separate fees and swap');
env.LR5.rows=env.lr5Collect();
assert.equal(env.lr5Stats(env.LR5.rows,[]).toReview,1);
env.LR5.sel=group().key;env.LR5.draft={why:'stop',lesson:group().lesson};
env.lr5Save();
assert(group().reviewed);assert.equal(group().lesson,'Keep the stop');
assert.equal(env.lr5Stats(env.lr5Collect(),[]).toReview,0);
assert.equal(fam[0].review.why,'planned');
console.log('PASS new exit reopens a same-day group until reviewed');
// Render the same close preview used by the phone sheet and desktop dialog.
Object.assign(env,{tdMonday:()=> '2026-12-21',posAddDaysISO:()=> '2026-12-27',getBookSafe:env.getBook,
  coreTradeIdsOfTrack:()=>new Set(),coreCardsList:[],portCapTHB:()=>0,portCapEst:()=>false});
const fields={};
env.document.getElementById=id=>fields[id]??={value:'',style:{},setAttribute(){}};
Object.assign(env,{fmt2:String,fmtPnl0:String,pnlCls:()=>'',tdSettings:()=>({}),satAssetCfg:()=>({}),
  coreCardsList:[],symDisp:String,re1CloseCostsMount(){},todayPanels:()=>false,bdTradeSnap(){}});
const field=env.document.getElementById,overlay=field('closePosOverlay');
Object.assign(overlay,{dataset:{},classList:{add(){},remove(){}}});
const openForm=(trade,acct='main')=>{
  env.openClosePos(trade.id,acct);
  field('cpExitPrice').value='930';env.cpRefresh();
};
for(const [sym,point] of [['S50Z26',200],['GOZ26',300]]){
  for(const mult of [1,point]){
    const raw={...future,sym,cur:undefined,exitFx:33,mult,sl:880,exitDate:'2026-12-25'};
    main.push(raw);
    const journal=env.lr5Collect().find(x=>x.key==='main:f');
    assert.deepEqual([journal.thb,journal.cs,journal.r],[120*point,'฿',1.5]);
    assert.equal(env.realizedROf(raw),1.5);
    assert.equal(env.posOpenRisk(raw,33).thb,80*point);
    assert.equal(env.riskOf(raw),80*point);
    assert.equal(env.wk2Data().sat.r,1.5);
    const open={...raw,status:'open'};
    main.push(open);
    env.withAccount('main',()=>{
      const ps=env.ps1Positions('main').find(p=>p.id===open.id);
      assert.deepEqual([ps.fx,ps.mult],[1,point]);
      assert.equal(env.computePortHoldingsBySymbol('satB')[0].value,900*4*point);
    });
    main.pop();
    main.push(open);open.id='open';openForm(open);
    const input=(id,v)=>env.document.getElementById(id).value=String(v);
    input('cpExitPrice',930);input('cpQty',4);
    env.re1CostsOn=()=>false;
    env.cpRefresh();
    assert(fields.cpPreview.innerHTML.includes('฿'+journal.thb+'<'));
    open.bias='Short';openForm(open);input('cpQty',2);env.cpRefresh();
    assert(fields.cpPreview.innerHTML.includes('฿'+(-60*point)+'<'));
    env.re1CostsOn=()=>true;input('cpFees',3);input('cpSwap',1);env.cpRefresh();
    assert(fields.cpPreview.innerHTML.includes('฿'+(-60*point-4)+'<'));
    input('cpQty',5);env.cpRefresh();assert(fields.cpConfirmBtn.disabled);
    assert.equal(raw.cur,undefined);assert.equal(raw.mult,mult);
    main.pop();
    main.pop();
  }
}
assert.equal(env.tradeCur({port:'satB',sym:'BTC'}),'USD');
assert.equal(env.tradeCur({port:'core',sym:'GO'}),'USD');
console.log('PASS close preview, costs, missing currency, dated GO, P&L, risk and R');
env.re1CostsOn=()=>false;
let saves=0;
env.saveBook=acct=>{assert.equal(acct,'main');saves++};
const current={...future,status:'open',sym:'GOZ26',mult:1,id:'base',qty:3,openedAt:'2026-12-20'};
const base={...current,port:'core',sym:'XYZ',entry:900,cur:'USD'};
const extra={...base,id:'extra',qty:7,entry:910,openedAt:'2026-12-22'};
const reset=(...rows)=>{
  saves=0;main.splice(0,main.length,...rows.map(t=>({...t})));
  field('cpFees').value=field('cpSwap').value='';
  openForm(main[0]);
};
const set=(id,v)=>{field(id).value=String(v);env.cpRefresh()};
const reject=()=>{
  assert(field('cpConfirmBtn').disabled);env.confirmClosePos();
  assert.equal(saves,0);assert.equal(main[0].status,'open');
};
for(const width of [1440,390,430]){
  env.innerWidth=width;
  for(const sym of ['GOZ26','S50','S50Z26']){
    reset({...current,sym});
    env.cpSetFraction(.5);assert.equal(+field('cpQty').value,1);
    set('cpQty',1.5);reject();
    set('cpQty',1);env.confirmClosePos();env.confirmClosePos();
    assert.equal(saves,1);assert.equal(main.length,2);assert.equal(main[0].qty,2);
  }
  reset(current);
  for(const d of ['','2026-02-30','2026-12-19','2026-12-26']){set('cpExitDate',d);reject()}
  set('cpExitDate','2026-12-20');env.confirmClosePos();env.confirmClosePos();
  assert.equal(saves,1);assert.equal(main[0].exitDate,'2026-12-20');
  reset(current);main[0].status='closed';main[0].exitPrice=901;env.confirmClosePos();
  assert.equal(saves,0);assert.equal(main[0].exitPrice,901);
  reset({...base,sym:'BBB.BK',qty:3125});set('cpQty',125);env.confirmClosePos();
  assert.equal(main[0].qty,3000);
  for(const [qty,sold,left] of [[.35,.17,.18],[.36,.18,.18]]){
    reset({...current,sym:'XAUUSD',qty,entry:2641.5,sl:2650,bias:'Short',cur:'USD',mult:100});
    set('cpExitPrice',2621.5);env.cpSetFraction(.5);
    assert.equal(+field('cpQty').value,sold);
    env.confirmClosePos();
    assert.equal(saves,1);assert.equal(main.length,2);
    assert.equal(main[0].sl,2650);assert.equal(main[0].status,'open');
    assert.equal(main[1].qty,sold);assert.equal(main[1].exitPrice,2621.5);
    assert(Math.abs(main[0].qty-left)<1e-12);
    assert(Math.abs(main[0].qty+main[1].qty-qty)<1e-12);
  }
  reset({...current,sym:'XAUUSD',qty:.4});set('cpQty',.05);env.confirmClosePos();assert.equal(saves,1);
  env.coreCardsList=[{acct:'main',trade_id:'base',acc_trade_id:'extra'}];
  reset(base,extra);
  assert.match(field('cpPreview').innerHTML,/3 base.*7 linked.*10 total.*\$230/);
  set('cpExitDate','2026-12-21');reject();
  set('cpQty',1);assert.doesNotMatch(field('cpPreview').innerHTML,/linked/);
  env.confirmClosePos();assert.equal(main[1].status,'open');
  reset(base,extra);main[1].qty=8;env.confirmClosePos();assert.equal(saves,0);
  reset(base,extra);env.confirmClosePos();assert.equal(saves,1);
  assert(main.every(t=>t.status==='closed'&&t.exitPrice===930));
  env.coreCardsList=[];
  console.log('PASS',width,'duplicate and stale close guards, linked total, dates, lots');
}

// Use real snapshot code. Reading today's Watch at close would rewrite the entry thesis.
const writes=[];
Object.assign(env,{satIdeasList:[],bdLogMem:{},td3Num:String,bdMk:(k,txt)=>({k,txt}),
  coreWrite:(id,patch)=>writes.push({id,patch}),sat7dWrite:()=>assert.fail('unexpected Lev write'),
  wlItemOf:()=>({}),wlMyThesis:()=>({why:'later view',exit:'later stop'})});
vm.runInContext(section('function bdTradeSnap(', '/* ── drawer'),env);
const original={why:'initial view',exit:'initial invalidation'};
for(const width of [390,1440]){
  env.innerWidth=width;
  writes.length=0;
  env.coreCardsList=[{id:'wrong',acct:'fam',trade_id:'base'}, {id:'card',acct:'main',trade_id:'base',acc_trade_id:'extra',log:[{k:'create'}]}];
  env.bdLogMem={};
  reset({...base,planOrigin:{thesis:original}}, {...extra,planOrigin:{thesis:{why:'added later'}}});
  set('cpQty',1);env.confirmClosePos();
  const part=main[2];
  assert.equal(part.thesis.why,original.why);
  assert.equal(part.log.at(-1).k,'partial');
  assert.equal(writes.length,0);
  assert.equal(main[0].status,'open');
  assert.equal(env.lr5Collect().find(r=>r.key==='main:'+part.id).thesis.exit,original.exit);
  openForm(main[0]);env.confirmClosePos();
  assert.equal(main[0].thesis.why,original.why);
  assert.equal(main[1].thesis.why,'added later');
  assert.equal(main[1].log.at(-1).k,'close');
  assert.deepEqual(writes.map(w=>w.id),['card']);
  assert.equal(env.lr5Collect().find(r=>r.ids.includes(part.id)).thesis.why,original.why);
  // Older partial-first groups can have a snapshot on the final exit only.
  delete part.thesis;delete part.planOrigin;part.exitDate='2026-12-23';
  delete main[0].planOrigin;
  main[0].orderSnap={acct:'main',entry:891};
  const old=env.lr5Collect().find(r=>r.ids.includes(part.id));
  assert.equal(old.thesis.why,original.why);assert.equal(old.snap.entry,891);
  assert.equal(part.thesis,undefined);
  reset({...base,planOrigin:{thesis:null}});
  env.confirmClosePos();assert(!main[0].thesis);
  env.coreCardsList=[];
  env.satIdeasList=[{id:'sat',accts:{main:{trade_id:'base'}},ln4:{snap:{0:{acct:'fam',entry:11}}}}];
  reset(current);set('cpQty',1);env.confirmClosePos();
  assert.equal(main[1].orderSnap,undefined);
  env.satIdeasList[0].ln4.snap[0].acct='main';
  const sold=env.cpPartialLeg(main[0],'main',1,930,'2026-12-25',{});
  assert.equal(sold.orderSnap.entry,11);
  env.satIdeasList=[];
  console.log('PASS',width,'entry thesis, partial and linked exits, legacy Journal and account-scoped Lev snapshots');
}
require('./position_changes.js');
