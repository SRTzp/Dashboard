'use strict';
const R=require('../risk-engine.js'), A=require('../re1-adapter.js');
const fs=require('node:fs'), assert=require('node:assert/strict'), vm=require('node:vm');
const read=f=>fs.readFileSync(__dirname+'/../'+f,'utf8');
let count=0;
function eq(a,b){assert.deepEqual(a,b);count++}
function near(a,b){assert.ok(Math.abs(a-b)<1e-7,a+' vs '+b);count++}
const h=read('index.html');
for(const f of ['risk-engine.js','re1-adapter.js'])eq(h.split(read(f).trim()).length,2);
for(const s of h.matchAll(/<script\b([^>]*)>([\s\S]*?)<\/script>/gi))
  if(!/src=|json/i.test(s[1]))new vm.Script(s[2]);
const cut=(start,end)=>h.slice(h.indexOf(start),h.indexOf(end,h.indexOf(start)));
const ids=['main','fam'], states={}, old={byAcct:{main:{risk:.55},fam:{risk:.30}},perWeek:5,weekPct:2,tp:{stock:[2,3],lev:[2,3]}};
const host={style:{setProperty(){}}}, fields={}, doc={querySelector:s=>s.startsWith('[data-mp1-grid]')?host:null,getElementById:id=>fields[id]??=( {value:''} )};
const shared={mp1:old};
const ctx={re1Fx:String,localStorage:{getItem:()=>null},MP3_TP_MIN:1.5,RiskEngine:R,re1Accts:()=>ids,re1L:a=>states[a],td6bAccts:()=>ids,escHtml:String,re1Name:String,acctList:ids.map(id=>({id})),document:doc,tdHome:()=>ids[0],getBook:()=>({settings:{shared}}),rk1Sync(){},lrAcctPill:String,rk2Nm:String,mpCapsOf:()=>({core:60,mom:40}),mp3Tp:k=>old.tp[k],rk2Base:()=>1e6,rk2Mon:String,sh:()=>shared, re1Cache:{}};
const ui=new Function(...Object.keys(ctx),cut('const MP1_DEF','/* ═══ PS1b — Sat min')+cut('function re2Room(acct)','function re2State(')+cut('function re1Pct(v, d)','/* stock spec for Core')+cut('function re1PortBlock(id)','function re1Unlock(')+cut('function bdNew(acct)','function bdPopOpen(')+';return {mpWeekLocked,bdNew,re1PortBlock,hf9Budget,mp1Cfg,mpRules,mpHeaderHtml,mp1FormFill,mp1FormRead,mp1Save,re2Room}')(...Object.values(ctx));
R.setMpConfig(ui.mp1Cfg(old));
ui.mp1FormFill();
eq(ui.mp1FormRead().shared,{maxOpen:3,maxLev:2,perDay:2,perWeek:6});
for(const id of ids){
 eq(ui.mp1FormRead().byAcct[id],{risk:.4,levRisk:.25,weekPct:1.2});
 eq(host.innerHTML.includes('id="mp1_'+id+'_levRisk"'),true);
}
eq(shared.mp1,old);
fields.mp1_tpS2.value='4'; ui.mp1Save();
eq(shared.mp1.version,2);eq(shared.mp1.tp.stock,[2,4]);eq(shared.mp1.tp.lev,[2,3]);
eq(ui.mp1Cfg(shared.mp1).byAcct.fam.levRisk,.25);
const now=Date.parse('2026-11-18T10:00:00+07:00'),day=86400000;
const trade=(i,port='core',status='closed',qty=1,exitPrice=90)=>({
 id:'t'+i,sym:'S'+i,port,status,bias:'Long',cur:'THB',entry:100,sl:90,sl0:90,qty,mult:1,exitPrice,
 date:'2026-11-16',openedAt:'2026-11-16',exitDate:'2026-11-17',closedAt:new Date(now-day+i*1000).toISOString()});
const signal={sma:[20,50],adj:true,state:'green',inputs_asof:{a:'2026-11-17'}};
function live(acct,trades=[]){
 const src={now,costsOn:false,accounts:ctx.acctList,books:{},cards:[],ideas:[],ff:{ratios:{ACWI_BIL:signal,HYG_IEI:signal}},specs:{},portCur:{core:'THB',satB:'THB'},homework:{}};
 for(const id of ids)src.books[id]={settings:{fx:1,capital:{core:1e6},equitySnapshots:[{id:'s',bkkDate:'2026-11-16',equity:1e6,confirmed:true}]},trades:id===acct?trades:[]};
 return states[acct]=A.live(src,acct);
}
const order={entry:100,stop:93,tp:121,side:'long',homeworkDone:true,cond:{ema50:true,structure:true},product:'GOLD',mult:1,fx:1,lotStep:3,minLot:3,ideaId:'new'};
const losses=[trade(1),trade(2,'satB')];
for(const id of ids){
 for(const half of [false,true]){
  const L=live(id,half?losses:[]);
  eq(L.mp.half,half);
  for(const [kind,fn,rate] of [['stock',A.sizeMomentum,.4],['lev',A.sizeSat,.25]]){
   const m=fn(L,order), pct=rate*(half?.5:1), budget=10000*pct;
   eq(m.reasons,[]);near(m.effPct,pct);near(ui.mpRules(id,kind).riskPct,pct);
   near(m.mp.riskPct,pct);eq(m.qty,Math.floor(budget/21)*3);eq(m.money,m.qty*7);
   eq(m.formula.startsWith(pct+'%'),true);
   eq(m.money<=budget && m.money+21>budget,true);
  }
  near(ui.re2Room(id).sat.rpt,half?.125:.25);
  eq(L.P.comp.totalCapPct,1);
  eq(ui.hf9Budget(id).sat.money,half?1250:2500);
  eq(ui.hf9Budget(id).mom.money,half?2000:4000);
  eq(ui.bdNew(id)[2][3].includes(half?'0.125%':'0.25%'),true);
  eq(ui.re1PortBlock(id).includes(half?'0.125%':'0.25%'),true);
 }
 const paused=live(id,[...losses,trade(3)]);
 for(const fn of [A.sizeSat,A.sizeMomentum])eq(fn(paused,order).mpReason,'pause');
 const open=live(id,[trade(4,'core','open',400)]);
 eq(ui.re1PortBlock(id).split('room 0.2%').length,3);
 const lev=A.sizeSat(open,order);
 eq(lev.mpReason,'room');eq(lev.allowedQty,285);eq(lev.blocked,true);
 near(ui.re2Room(id).mom.room,.2);near(ui.re2Room(id).sat.room,.2);
 eq(ui.mpRules(id,'lev',{riskMoney:2000}).block,null);
 eq(ui.mpRules(id,'lev',{riskMoney:2001}).block.roomMoney,2000);
 const reverse=live(id,[trade(4,'satB','open',250)]);
 eq(A.sizeMomentum(reverse,order).allowedQty,498);
 const active=live(id,[]);
 active.sat.step.locked=true;
 eq(ui.mpWeekLocked(id,'lev'),true);
 eq(ui.mpWeekLocked(id,'stock'),false);
 eq(ui.mpHeaderHtml().includes('Lev locked · Step 4 loss · resets Mon'),id==='main');
 active.sat.step.locked=false;
 eq(ui.mpHeaderHtml().includes('data-mp-lev-lock'),false);
 const two=live(id,[trade(1,'core','open'),trade(2,'core','open')]);
 eq(ui.mpRules(id,'stock').block.code,'stock');eq(ui.mpRules(id,'lev').block,null);
 eq(A.sizeMomentum(two,order).allowedQty,0);
 if(id==='main')eq(ui.mpHeaderHtml().includes('S 2/2 · L 0/2'),true);
 live(id,[trade(1,'satB','open'),trade(2,'satB','open')]);
 eq(ui.mpRules(id,'lev').block.code,'lev');eq(ui.mpRules(id,'stock').block,null);
 live(id,[trade(1,'core','open'),trade(2,'satB','open'),trade(3,'core','open')]);
 for(const kind of ['stock','lev'])eq(ui.mpRules(id,kind).block.code,'open');
}
const state=ideas=>R.mpState({ideas,account:'main',basis:{ok:true,weekEquity:1e6,monthEquity:2e6},now});
const events=Array.from({length:6},(_,i)=>({id:i,account:'main',strategy:i%2?'sat':'winner',status:'closed',entryAt:now-Math.floor(i/2)*day,closedAt:now,reentry:i===5,tranches:[],exits:[]}));
eq(R.mpCheck(state(events),{}).reason,'entriesWeek');
eq(R.mpCheck(state(events.slice(0,2)),{}).reason,'entriesDay');
eq(R.mpCheck(state(events.slice(1)),{}),null);
eq(state([...events,{...events[0],account:'fam'},{...events[0],strategy:'ladder'},{...events[0],status:'planned'}]).counters.entriesWeek,6);
for(const [at,qty,reason] of [[now,600,'day'],[now-day,1200,'week'],[now-8*day,4800,'month']]){
 const idea={...events[0],closedAt:at,tranches:[{entry:100,stop:90,initialStop:90,qty,mult:1,fx:1}],exits:[{time:at,qty,price:90,fees:0,swap:0}]};
 const st=state([idea]);eq(R.mpCheck(st,{kind:'lev'}).reason,reason);
 eq(R.mpCheck(st,{kind:'stock'}).reason,reason);
}

// ── MP2-R3 interaction (adapter): at N=3 attempt 3 passes the attempt rule, but every other limit still blocks it · and with room it is allowed
{
 const good={confirmed:true,setupValid:true,sameDirectionZone:true,trendUnchanged:true,candleClosedSince:true};
 const st=(i,hh,loss,over={})=>({id:'s'+i,sym:'GOLD',port:'satB',status:'closed',bias:'Long',cur:'THB',entry:100,sl:99,sl0:99,qty:loss,mult:1,exitPrice:99,exitReason:'stop',product:'GOLD',
  date:'2026-11-18',openedAt:'2026-11-18T0'+hh+':00:00+07:00',exitDate:'2026-11-18',closedAt:new Date(now-(10-hh)*3600000).toISOString(),...over});
 const cfg=(o={})=>R.setMpConfig(ui.mp1Cfg({version:2,levAttempts:3,...o}));
 const third=(id,trades,o={})=>{ const L=live(id,trades); if(o.lock)L.sat.step.locked=true; return {L,m:A.sizeSat(L,{...order,reentry:good})}; };
 const attemptRule=m=>m.reasons.some(r=>r==='SAT_REENTRY_USED'||r==='SAT_REENTRY_COND'||r==='SAT_DAILY_LIMIT');
 for(const id of ids){
  cfg({perDay:5,perWeek:20,weekPct:5,maxOpen:10,maxLev:10});   // roomy limits → attempt 3 is allowed, tagged as a re-entry
  let r=third(id,[st(1,1,100),st(2,2,100)]);
  eq(attemptRule(r.m),false);eq(r.m.reentry,true);eq(r.m.flags.includes('SAT_REENTRY_TAG'),true);eq(r.m.mpReason??null,null);
  r=third(id,[st(1,1,100),st(2,2,100),st(3,3,100)]);   // a 4th attempt is refused by the attempt rule
  eq(r.m.reasons.includes('SAT_REENTRY_USED'),true);
  cfg({perDay:5,perWeek:20,weekPct:5,maxOpen:10,maxLev:10,levAttempts:2});   // N=2: the same 3rd attempt is refused
  eq(third(id,[st(1,1,100),st(2,2,100)]).m.reasons.includes('SAT_REENTRY_USED'),true);
  cfg({levAttempts:1});   // N=1: the 2nd attempt is DAILY_LIMIT
  eq(third(id,[st(1,1,100)]).m.reasons.includes('SAT_DAILY_LIMIT'),true);
  cfg();   // N=3 with the default limits (2 entries / day) → the shared Entries / Day cap blocks attempt 3
  r=third(id,[st(1,1,100),st(2,2,100)]);eq(attemptRule(r.m),false);eq(r.m.mpReason,'entriesDay');eq(r.m.blocked,true);
  cfg({perDay:5,perWeek:20,maxOpen:10,maxLev:10});   // the daily loss limit (default week 1.2% → day 0.6% = 6,000): two full losses of 3,500
  r=third(id,[st(1,1,3500),st(2,2,3500)]);eq(attemptRule(r.m),false);eq(r.m.mpReason,'day');eq(r.m.blocked,true);
  // the losing-streak pause: two stop-outs today + a loss before them = 3 in a row → pause
  r=third(id,[trade(1,'satB'),st(1,1,100),st(2,2,100)]);eq(attemptRule(r.m),false);eq(r.m.mpReason,'pause');eq(r.m.blocked,true);
  cfg({perDay:5,perWeek:20,weekPct:5,maxOpen:10,maxLev:10});   // the Lev weekly lock
  r=third(id,[st(1,1,100),st(2,2,100)],{lock:true});eq(attemptRule(r.m),false);eq(r.m.reasons.includes('SAT_LOCKED'),true);
 }
 // account isolation: MAIN's two stop-outs do not touch FAM's count
 cfg({perDay:5,perWeek:20,weekPct:5,maxOpen:10,maxLev:10,levAttempts:2});
 const bk={now,costsOn:false,accounts:ctx.acctList,books:{},cards:[],ideas:[],ff:{ratios:{ACWI_BIL:signal,HYG_IEI:signal}},specs:{},portCur:{core:'THB',satB:'THB'},homework:{}};
 for(const id of ids)bk.books[id]={settings:{fx:1,capital:{core:1e6},equitySnapshots:[{id:'s',bkkDate:'2026-11-16',equity:1e6,confirmed:true}]},trades:id==='main'?[st(1,1,100),st(2,2,100)]:[]};
 const Lm=A.live(bk,'main'),Lf=A.live(bk,'fam');
 eq(Lm.sat.dayAtt.length,2);eq(Lf.sat.dayAtt.length,0);
 eq(A.sizeSat(Lm,{...order,reentry:good}).reasons.includes('SAT_REENTRY_USED'),true);eq(attemptRule(A.sizeSat(Lf,{...order,reentry:good})),false);
 R.setMpConfig(ui.mp1Cfg(old));   // restore
}
// ── MP2-R3 settings: shared.mp1.levAttempts · default 2 · saved with the form · invalid → 2
eq(ui.mp1Cfg({version:2}).levAttempts,2);eq(ui.mp1Cfg({version:2,levAttempts:3}).levAttempts,3);eq(ui.mp1Cfg({version:2,levAttempts:7}).levAttempts,2);eq(ui.mp1Cfg(null).levAttempts,2);
ui.mp1FormFill();eq(ui.mp1FormRead().levAttempts,2);
fields.mp1_levAttempts.value='3';ui.mp1Save();eq(shared.mp1.levAttempts,3);eq(shared.mp1.version,2);eq(ui.mp1Cfg(shared.mp1).levAttempts,3);
fields.mp1_levAttempts.value='1';ui.mp1Save();eq(shared.mp1.levAttempts,1);
fields.mp1_levAttempts.value='2';ui.mp1Save();eq(shared.mp1.levAttempts,2);
console.log('MP2:',count,'checks passed');
