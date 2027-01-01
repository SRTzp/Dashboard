// Exercise production functions offline with simulated account and broker records.
const vm = require('node:vm'), assert = require('node:assert/strict');
const html = require('node:fs').readFileSync(__dirname+'/../index.html','utf8');
let today='2026-12-15', cfg={}, items=[], writes=0, sheet='', action, allow=true, count=0;
const eq=(a,b)=>{assert.deepEqual(a,b); count++};
const s=vm.createContext({
  window:{v491Parking:{has:key=>key==='orders.legacy'}},
  console, EX2:{}, EX2_AGE:{stock:3,sat:2}, TD6B_DO:3, pb2:null, bdWatch:{},
  thaiToday:()=>today, ln4Cfg:()=>cfg, ln4Write:f=>{if(!allow)return false;f(cfg);writes++;return true},
  bdItems:()=>items,bdById:id=>items.find(x=>x.id===id),posView:x=>x.pv||{},
  lr2ActAccts:()=>['M','F'],acctList:[{id:'M'},{id:'F'}],lrAcctTag:a=>a.id,lrAcctPill:a=>a.id,
  td6bE:String,td3E:String,td6cQ:String,td3Num:String,pvQtyTxt:String,td6cAct:x=>x._a,
  ex2Sheet:h=>sheet=h,ex2Close:()=>{},ln4Toast:t=>action=t,todayRefresh:()=>{},
  posAddDaysISO:(d,n)=>new Date(Date.parse(d)+n*86400000).toISOString().slice(0,10),
  tdMonday:()=> '2026-12-14',au2Sync:()=>{},au2Answer:()=>null,au2Goal:()=>80,
  coreCardsList:[],satIdeasList:[],bdOpen:id=>action=['review',id],
  ln4RecordFill:id=>action=['fill',id],coreBuyAddOpen:(...args)=>action=['add',...args],
  re4Open:(...a)=>action=a,ex2bQuick:id=>action=['mark',id],
  RiskEngine:{mpFor:id=>({weekPct:id==='X'?1.5:1.2})}
});
s.Date=class extends Date {static now(){return Date.parse(today+'T22:00:00Z')}};
vm.runInContext(html.slice(html.indexOf('const UX3_CLOSE_MIN'),html.indexOf('function ux3DataAsOf(')),s);
for(const name of `todayTask todayEntryLabel vs2Price mt1StaleDays focusLegacy focusTodayReady focusTodayStage1 ex2Cfg ex2Base ex2Day ex2Hm ex2Log ex2Biz ex2NextBiz tdDow ex2PlanDays ex2Timed ex2Due ex2Decision ex2Reached ex2Wrap ex2Skip ex2bFoot ex2Later ex2Drop sx1Bias mp3S1 ex2BcConflict ex2BcReview ex2BcBulk ex2BcSelectable ex2BcRange ex2BcEvidence ex2BcLatch ex2BcGet ex2BcRows ex2BcTodo ex2BrokerItem ex2BrokerRender ex2Head ex2Ticket ex2BcCurrent ex2BcWrite ex2MatchRest ex2Tick ex2OrderAction bdFill bdCancelLv td6bDoNow au2Outcome au2Exec au2WeekExec au2ChipHtml ex2NotPlacedOpen ex2MarkPlaced re1Pct mpWeekCap mpWeekText`.split(' ')){
  const start=html.indexOf('function '+name+'(');assert.ok(start>=0,name);
  let script='',ok=false;
  for(const line of html.slice(start,start+14000).split('\n')){
    script+=line+'\n';if(!line.includes('}'))continue;
    try{new vm.Script(script).runInContext(s);ok=true;break}catch(e){if(!(e instanceof SyntaxError))throw e}
  }
  assert.ok(ok,name);
}
const order={id:'o',sym:'ABC',acct:'M',kind:'core',status:'ord',placed:new Set([0]),levels:[{px:32,qty:4}],ref:{},k:0};
const holding={id:'h',sym:'DEF',acct:'F',kind:'core',status:'hold',placed:new Set([1]),levels:[{}, {px:21,qty:2}],ref:{},pv:{heldQty:3,stop:16},k:1};
items=[order,holding];
const tasks=[3,2,1].map(dn=>({key:String(dn),_a:{dn},sym:String(dn)}));
eq(s.td6bDoNow(tasks).map(x=>x.sym).join(','),'Check broker,1,2');
s.window.v491Parking.has=()=>false;
const fill={key:'f',sym:'NVDA',_a:{dn:null,k:'fill'}};
eq(s.td6bDoNow([...tasks,fill,fill]).map(x=>x.sym).join(','),'1,2,3,NVDA,Check broker');
s.window.v491Parking.has=key=>key==='orders.legacy';

s.ex2BrokerRender();eq(sheet.includes('#2 @ 21'),true);eq(s.ex2BcTodo().n,3);
s.ex2Tick('M','o');eq(s.ex2BcTodo().n,2);s.ex2Tick('M','o');eq(s.ex2BcTodo().n,3);
s.ex2MatchRest();eq(writes,3);eq(s.ex2BcTodo().n,1);
eq(cfg.brokerEvidence,undefined);
s.ex2Tick('F','h');eq(s.ex2BcTodo().n,0);eq(!!s.ex2BcTodo().at,true);eq(s.ex2BrokerItem(),null);
order.px=43;eq(s.ex2BcTodo().n,0);
holding.pv.stop=17;eq(s.ex2BcTodo().n,2);s.ex2MatchRest();eq(writes,4);
s.ex2MatchRest();eq(writes,5);eq(s.ex2BcTodo().n,1);
s.ex2Tick('F','h');eq(s.ex2BcTodo().n,0);
s.ex2OrderAction('F','h#1',true);eq(action,['add','h',1]);
s.ex2OrderAction('F','h#1',false);eq(action,['h','order',1]);
s.ex2OrderAction('M','o',true);eq(action,['fill','o']);
order.status='hold';order.placed.clear();eq(s.ex2BcTodo().n,1);
s.ex2OrderAction('M','o',false);eq(action.includes('changed'),true);
today='2026-12-16';s.ex2MatchRest();eq(writes,6);eq(s.ex2BcTodo().n,3);
allow=false;s.ex2MatchRest();eq(writes,6);allow=true;
cfg.brokerCheck.M[today]={rowIds:['o']};eq(s.ex2BcTodo().n,3);
order.status='ord';order.placed.add(1);s.bdFill('o',1);eq(action,['review','o']);
today='2026-12-14';
const p={id:'p',sym:'PLAN',status:'plan',kind:'core',acct:'M',ref:{created_at:'2026-12-12T02:00:00Z'}};
const row=()=>s.ex2Wrap({it:p},{k:'place',dn:40});
eq(s.ex2PlanDays(p),0);eq(row().st.tone,'g');
today='2026-12-15';eq(row().st.txt,'Day 2');eq(row().st.tone,'a');
today='2026-12-16';eq(row().k,'decide');eq(s.ex2Due(p),true);
s.pb2={dec:{due:true}};const ft=s.ex2bFoot('p',true,'yes()');
for(const a of ['disabled','Tomorrow','In 3 days','Next week','Mark placed','Skip · not a valid setup','Later ▾'])eq(ft.includes(a),true);
eq(ft.includes("ex2Skip('p')"),true);s.ex2Later('p',1);eq(row().dn,null);eq(s.ex2Due(p),false);
today='2026-12-17';eq(row().k,'decide');eq(s.ex2NextBiz('2026-12-18',1),'2026-12-21');
eq(s.ex2Wrap({it:p},{k:'fix'}).k,'fix');s.ex2Drop('p');eq(action,['p','plan',null,'missed']);
p.ref.s1=true;eq(s.ex2Decision(p),null);p.kind='sat';p.ref.sx1=true;eq(s.ex2Decision(p),null);
p.ref.sx1=false;eq(s.ex2Decision(p).k,'age');
items=[order,holding,p];cfg.rdy=Object.fromEntries(items.map(x=>[x.id,{acct:x.acct,wk:'2026-12-14'}]));
eq(s.au2ChipHtml(['M','F']).includes('Placed 2/3'),true);
s.ex2NotPlacedOpen();eq(sheet.includes('Not placed · 1 of 3'),true);eq(sheet.indexOf('PLAN')<sheet.indexOf('<details>'),true);
eq((sheet.match(/data-ex2-mark/g)||[]).length,1);s.ex2MarkPlaced('p');eq(action,['mark','p']);
const text=ids=>s.mpWeekText(ids.map(id=>({id,v:.125})),ids,String);
eq(text(['M','F']).includes('0.125%'),true);eq(text(['M','F']).split('1.2%').length,2);
eq(text(['M','X']).includes('1.5%'),true);eq(html.includes('RiskEngine.POLICY.active.weeklyPct'),false);
// A single-account sheet must constrain counts, refreshes and bulk writes.
cfg={};items=[holding];holding.placed=new Set();
items.push({...holding,acct:'M',id:'second',sym:'XYZ'});
s.ex2BrokerRender('F');
eq(sheet.includes('XYZ'),false);
eq(s.ex2BcTodo('F').t,1);
s.ex2MatchRest();
eq(s.ex2BcTodo("F").n,1);s.ex2Tick("F","h");
eq(s.ex2BcTodo('F').n,0);
eq(s.ex2BcTodo('M').n,1);
eq(s.ex2BcTodo().n,1);
eq(sheet.includes('XYZ'),false);
s.window.v491Parking.has=()=>false;
const plan={key:'wait',it:{status:'plan',kind:'core',ref:{}},_a:{k:'place',dn:32}};
eq(s.td6bDoNow([plan], 'F').length,0);
eq(s.td6bDoNow([{...plan,it:{...plan.it,ref:{sx1_method:'Pivot'}}}], 'F').length,1);
const quote={price:54,priceAt:today,stop:55,dir:'long'};
const task=(a,pv=quote)=>s.todayTask({it:{status:'hold'},_vs2Pv:pv},a);
const breach={k:'stop-near',sortD:-.2};
eq(task(breach).event,'Below SL');
eq(task(breach).detail,'54 / SL 55 · −0.2R');
eq(task(breach,{...quote,price:56,dir:'short'}).event,'Above SL');
eq(task({...breach,sortD:0}).event,'At SL');
eq(task({...breach,sortD:.2}).event,'Near SL');
const move={k:'stop',detail:'new stop 60'};
eq(task(move).verify,'');
eq(task(move,{...quote,priceAt:'2026-10-01'}).label,'Verify ›');
eq(task(move,{...quote,priceAt:null}).verify,'Price unverified');
eq(task({...move,stopRule:'Breakeven'}).event,'Breakeven');
const lock={k:'mt1',attr:'data-mt1-btn="stop"',stopTarget:75,detail:'5R hit'};
eq(task(lock,{...quote,avgEntry:60}).event,'Trailing SL');
eq(task(lock,{...quote,avgEntry:60}).detail,'SL 55 → 75');
eq(task({...lock,stopTarget:60},{...quote,avgEntry:60}).event,'Breakeven');
eq(task(move,{...quote,priceAt:'2026-10-01'}).verify,'Outdate · 2026-10-01');
eq(s.todayEntryLabel('entry hit 59 d'),'Entry hit');
eq(s.todayEntryLabel('Day 3'),'Day 3');
eq(s.todayTask({it:{entry:120}},{k:'fill',detail:'waiting 84 d'}).event,'Awaiting fill');
// Signatures survive midnight, but a daily check is always required.
today='2026-12-18';s.ex2BrokerRender('F');
eq(sheet.includes('ตรวจล่าสุด 2026-12-17'),true);
eq(s.ex2BcTodo('F').n,1);
s.ex2MatchRest();eq(s.ex2BcTodo('F').n,0);
eq(cfg.brokerCheck.F['2026-12-17'].marks.length,1);
holding.pv.heldQty=4;eq(s.ex2BcTodo('F').n,1);
s.ex2BrokerRender('F');s.ex2BcWrite('F','h',{price:17,qty:3});
eq(s.ex2BcTodo('F').n,1);eq(cfg.brokerEvidence.F.h.proof.qty,3);
s.ex2MatchRest();eq(s.ex2BcTodo('F').n,1);
s.ex2Tick('F','h');eq(s.ex2BcTodo('F').n,0);
s.ex2Tick('F','h');s.ex2MatchRest();eq(s.ex2BcTodo('F').n,1);
Object.assign(s,{pxYSym:c=>c.ticker,pxAuto:{},validSessionDate:d=>!!d,marketAge:()=>0,
  setClosures:()=>new Set(),ux3IsSession:()=>true});
for(const ticker of ['ABC.BK','XYZ']){
  const d='2026-12-15',f=s.pxAuto[ticker]={daily:{date:d,close:20,suspect:false},
    brokerBars:[{date:d,low:17,high:23}]};
  const x={kind:'core',ref:{ticker}};
  const touch=(short=false,since='2026-12-14',ack='')=>s.ex2BcRange(x,short?23:17,short,since,ack).hit;
  eq(touch().date,d);eq(touch(true).date,d);
  eq(touch(false,d).uncertain,true);eq(touch(false,'2026-12-16'),null);
  eq(touch(false,d,d),null);
  f.daily.suspect=true;eq(touch(),undefined);f.daily.suspect=false;
  s.marketAge=()=>1;eq(touch(),undefined);s.marketAge=()=>0;
  f.brokerBars[0].high=16;eq(touch(),undefined);
}
// Smart Weekly uses manual proof, never bulk checks, as the review clock.
cfg={}; today='2026-12-15';
s.Date=class extends Date {constructor(...args){super(...(args.length?args:[today+'T05:00Z']))}};
const dates=[2,3,4,7,8,9,10,11,14,15].map(n=>'2026-12-'+String(n).padStart(2,'0'));
s.marketAge=d=>dates.length-1-dates.indexOf(d);
items=['ABC.BK','XYZ'].map((ticker,i)=>{
  s.pxAuto[ticker]={daily:{date:dates.at(-1),close:20,suspect:false},
    brokerBars:dates.map(date=>({date,low:18,high:22}))};
  return {...holding,acct:i?'F':'M',placed:new Set(),ref:{ticker,lots:[{date:dates[0]}]},pv:{heldQty:4,stop:17}};
});
const review=(acct='M')=>s.ex2BcRows(acct)[0].rows[0].review;
const report=(duration,expiry='',acct='M')=>{
  s.ex2BrokerRender(acct);s.ex2BcWrite(acct,'h',{price:17,qty:4,duration,expiry});
};
report('Unknown');eq(review().tier,'Daily');
report('Day');eq(review().tier,'Daily');
report('GTD','2026-12-20');eq(review().tier,'Daily');
report('GTD','2026-12-21');eq(review().reason,'2026-12-19');
eq(review('F').tier,'Daily');report('GTC','','F');
today='2026-12-16';eq(s.ex2BcTodo().weekly,2);eq(s.ex2BcTodo().n,0);
items[0].ref.strategy='F';eq(review().tier,'Daily');delete items[0].ref.strategy;
items[0].placed.add(1);eq(review().tier,'Daily');items[0].placed.clear();
const bars=s.pxAuto['ABC.BK'].brokerBars, first=bars.shift();
eq(review().tier,'Daily');bars.unshift(first);
bars[2].low=17;eq(review().tier,'Do Now');bars[2].low=18;
items[0].pv.heldQty=5;eq(review().tier,'Do Now');items[0].pv.heldQty=4;
s.bookSession={conflict:true};eq(s.ex2BcTodo().urgent,2);s.bookSession.conflict=false;
today='2026-12-19';eq(s.ex2BcTodo().due,1);eq(review().tier,'Daily');
s.ex2BrokerRender('F');s.ex2MatchRest();eq(s.ex2BcTodo('F').n,1);
const usBars=s.pxAuto.XYZ.brokerBars, usFirst=usBars.shift();
s.ex2BrokerRender('F');s.ex2MatchRest();eq(s.ex2BcTodo('F').n,0);
usBars.unshift(usFirst);eq(s.ex2BcTodo('F').due,1);
today='2026-12-21';eq(s.ex2BcTodo('F').due,1);
s.ex2BrokerRender('F');s.ex2Tick('F','h');eq(review('F').reason,'2026-12-26');
eq(s.ex2BcTodo('F').n,0);
// An explicit selection uses each plan, even when another account shares an ID.
cfg={};items.push({...items[0],id:'second',pv:{stop:16,heldQty:7}},order);
s.ex2BrokerRender();
const confirmBatch=(ids,duration='GTC',expiry='')=>s.ex2BcWrite('M',null,{duration,expiry},new Set(ids));
const beforeBatch=writes;
confirmBatch(['h','o']);confirmBatch(['h','missing']);confirmBatch(['h','second'],'GTD');
confirmBatch([]);confirmBatch(['h','second'],'');
eq(writes,beforeBatch);
items[2].pv.heldQty=8;confirmBatch(['h','second']);eq(writes,beforeBatch);
confirmBatch(['h','second']);eq(writes,beforeBatch+1);
eq(cfg.brokerEvidence.M.h.proof.price,17);eq(cfg.brokerEvidence.M.second.proof.qty,8);
eq(cfg.brokerEvidence.M.second.proof.price,16);eq(cfg.brokerEvidence.F,undefined);
eq(s.ex2BcTodo('M').n,1);eq(s.ex2BcTodo('F').n,1);
bars[2].low=17;s.ex2BrokerRender();confirmBatch(['h','second'],'Day');
eq(writes,beforeBatch+1);eq(cfg.brokerEvidence.M.second.proof.duration,'GTC');
console.log('Execution:',count,'checks passed');
