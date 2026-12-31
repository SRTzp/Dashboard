// Run with node tests/lev_live_test.js. Exercise the shipped code offline.
const assert=require('node:assert/strict'), vm=require('node:vm');
const html=require('node:fs').readFileSync(require('node:path').join(__dirname,'../index.html'),'utf8');
const src=html.match(/const levLive = \(\(\)=>\{[\s\S]*?\n\}\)\(\);/)[0];
const helpers=['function sx1ZoneParse(t){','function sx1Bias(i){','const SX1_METHODS ='].map(prefix=>{
  const pos=html.indexOf(prefix);
  assert(pos>0);
  return html.slice(pos,html.indexOf(prefix.includes('ZoneParse')?'\n}':'\n',pos)+(prefix.includes('ZoneParse')?2:0));
}).join('\n');
const listeners={},received=[],urls=[],store=new Map();
let now=Date.now(), gold=3595,btc=44001,blocked=false;
const iso=()=>new Date(now).toISOString();
const local=new Map();
const env={
  localStorage:{getItem:k=>local.get(k),setItem:(k,v)=>local.set(k,v)},
  Date:class extends Date { static now(){return now} }, AbortController,
  setTimeout:()=>1,clearTimeout(){},window:{addEventListener(){}},
  document:{addEventListener(k,fn){listeners[k]=fn},querySelectorAll:()=>[],querySelector:()=>null,getElementById:()=>null},
  navigator:{onLine:true},sessionStorage:{getItem:k=>store.get(k),setItem:(k,v)=>store.set(k,v)},
  uid:'u',satUnsubUid:'u',satErr:null,serverConfirmed:true,stateFromServer:true,
  hf8BooksReady:()=>true,sat7dAccts:()=>[{id:'main'},{id:'fam'}],
  bdMissed:()=>false,satV3ClosedKind:()=>null,satV3PlanRowState:i=>i.stage||'draft',
  hf8Ordered:i=>i.ordered,pb2AcctOf:i=>i.pb_acct,
  lr2AcctWord:([id])=>id==='fam'?'Family':'Main',td6bE:String,td3SheetUp:()=>blocked,
  td3ToastQ:null,td3ToastShow:m=>received.push(m),satIdeasList:[],
  fetch:async(url,opts)=>{
    urls.push(url);
    assert.equal(opts.credentials,'omit');
    assert.equal(opts.referrerPolicy,'no-referrer');
    return {ok:true,json:async()=>url.includes('gold-api')?
      {price:gold,symbol:'XAU',currency:'USD',updatedAt:iso()}:{price:String(btc),time:iso()}};
  }
};
vm.runInNewContext(helpers+'\n'+src.replace('return {html,schedule,reset,act,paint,priority,signature,renderEvent,connect,satReady,disconnect,quoteFresh,display,assetKey,zoneBounds}', 'return {html,schedule,reset,act,paint,priority,quote,target,observe,tick,plans,read,renderEvent}')+'\nthis.live=levLive',env);
const live=env.live;
const zone={v3:true,id:'one',pb_acct:'main',asset:'XAUUSD',bias:'Long',sx1:true,sx1_zone:'3,600–3,590'};
const entry={v3:true,id:'two',pb_acct:'fam',asset:'BTC',bias:'Long',entry:44000,sx1_method:'Pivot'};
const levelPlan={...zone,id:'htf',setup:{htf:true,trend:true,keyLevel:3595.5}};
for(const keyLevel of [null,undefined,0,-1,NaN,Infinity,true])
 assert(!live.target({...levelPlan,setup:{...levelPlan.setup,keyLevel}},'main'));
for(const asset of ['XAUUSD','BTCUSD']){
 const point=live.target({...levelPlan,asset},'main');
 assert.equal(point.kind,'Key Level');
 for(const price of [3595.4949,3595.495,3595.496,3595.5,3595.50499,3595.505]){
   assert.equal(live.observe(point,{price,at:now}).notify,price>=3595.495&&price<3595.505);
 }
 let prev={},t=now;
 const sample=price=>{prev=live.observe(point,{price,at:t+=30000},prev);return prev.notify};
 assert.deepEqual([3595.496,3595.501,3595.49,3595.51,3595.49,3595.5].map(sample),[true,false,false,false,false,false]);
 assert.deepEqual([3594,3596,3594,3596,3594].map(sample),[false,false,true,false,true]);
 assert(live.observe(point,{price:3595.5,at:now}).notify);
 assert(!live.observe(point,{price:3596,at:now}).notify);
 for(const sign of [-1,1]){
   const q={price:3595.5+sign,at:now};
   assert(live.observe(point,q,{price:3595.5-sign,at:now-30000}).notify);
   assert(!live.observe(point,q,{price:3595.5-sign,at:now-91000}).notify);
 }
 assert.equal(live.target({...levelPlan,asset,entry:3600},'main').kind,'Entry');
}
const z=live.target(zone,'main');
assert.equal(z.lo,3590);assert.equal(z.hi,3600);
for(const price of [3590,3595,3600])assert(live.observe(z,{price,at:now}).notify);
for(const sx1_zone of ['','0-100','1-2-3','invalid','3,59'])assert(!live.target({...zone,sx1_zone},'main'));
assert(!live.target({...zone,sx1_in_zone:true},'main'));
assert(!live.target({...zone,asset:'BTCUSDT'},'main'));
assert.equal(live.observe(z,{price:3610,at:now},{price:3580,at:now-30000}).message,'ข้าม Zone');
assert(!live.observe(z,{price:3610,at:now},{price:3580,at:now-100000}).notify);
for(const [bias,method,sign] of [['Long','Signal',-1],['Short','Signal',1],['Long','Pivot',1],['Short','Pivot',-1]]){
 const p=live.target({...entry,bias,sx1_method:method},'fam');
 assert(live.observe(p,{at:now,price:44000}).notify);
 assert(live.observe(p,{at:now,price:44000+sign}).notify);
 assert(!live.observe(p,{at:now,price:44000-sign}).notify);
}
for(const price of [NaN,Infinity,0,-3,'bad',null,true])assert(!live.quote('BTCUSD',{price,time:iso()},now));
for(const delta of [-91000,11000])assert(!live.quote('BTCUSD',{price:1,time:new Date(now+delta).toISOString()},now));
assert(!live.quote('XAUUSD',{symbol:'XAG',currency:'USD',price:1,updatedAt:iso()},now));
console.log('PASS quote validation, zones, gaps, long and short limit/stop');
async function step(ms=30000){now+=ms;live.tick();await new Promise(setImmediate)}
(async()=>{
 env.satIdeasList=[{...zone,status:'cancelled'},{...zone,stage:'open'},{...entry,status:'closed'},{...entry,wrongSide:true}];
 await step();assert.equal(urls.length,0);
 env.satIdeasList=[Object.freeze(zone),Object.freeze(entry),{...zone,id:'other',pb_acct:'fam'}];
 blocked=true;await step();assert.equal(urls.length,2);assert.equal(received.length,0);
 assert.equal(live.html('main'),'');assert.equal(live.html('fam'),'');
 env.document.hidden=true;listeners.visibilitychange();await step();
 assert.equal(urls.length,2);assert.equal(live.html(),'');
 env.document.hidden=false;listeners.visibilitychange();await step();
 assert.equal(received.length,0);assert.equal(urls.length,4);
 blocked=false;await step(3000);await step(3000);await step(3000);
 assert.equal(new Set(received).size,3);assert.equal(urls.length,4);
 assert(received.some(m=>/^Main .*XAUUSD .*เข้า Zone .*\nราคา 3,595/.test(m)));
 assert(received.some(m=>/^Family .*XAUUSD .*เข้า Zone .*\nราคา 3,595/.test(m)));
 assert(received.some(m=>/^Family .*BTCUSD .*ถึง Entry .*\nราคา 44,001/.test(m)));
 assert(!received.some(m=>/^Main .*BTCUSD/.test(m)));
 await step();assert.equal(received.length,3);assert.equal(live.html(),'');
 live.reset();await step();assert.equal(received.length,3);
 gold=3580;await step();await step();gold=3595;await step();await step(3000);
 assert.equal(received.length,5);
 console.log('PASS Main + Family, two requests for three plans, queue, dedup and re-entry');
 // Once the trigger has cleared, do not deliver a queued alert on return.
 env.satIdeasList=[{...zone,id:'withdrawn'}];blocked=true;await step();
 env.document.hidden=true;listeners.visibilitychange();gold=3620;blocked=false;
 env.document.hidden=false;listeners.visibilitychange();await step();
 assert.equal(received.length,5);assert.equal(live.html(),'');
 console.log('PASS suspend and resume, revalidate queued alerts and discard expired conditions');
 env.navigator.onLine=false;await step();assert.match(live.html(),/พักเตือน/);
 assert.match(live.html('main'),/XAUUSD .*พักเตือน/);assert.equal(live.html('fam'),'');
 assert(!live.html().includes('3,620'));
 env.navigator.onLine=true;await step();assert.equal(live.html(),'');
 console.log('PASS quiet Do now, alert prices only in toasts, scoped outage and recovery');
 env.satIdeasList=[{...entry,id:'late'}];
 let resolve;env.fetch=()=>new Promise(r=>resolve=r);await step();assert.equal(live.html(),'');
 env.satIdeasList=[];resolve({ok:true,json:async()=>({price:'45000',time:iso()})});await new Promise(setImmediate);
 assert.equal(received.length,5);assert.equal(live.html(),'');
 env.satIdeasList=[zone];env.fetch=async()=>{throw Error('offline')};await step();
 assert.match(live.html(),/พักเตือน/);live.reset();assert.equal(live.html(),'');
 console.log('PASS offline, stale request after cancellation, network failure, session cleanup');
 const poll=async()=>({ok:true,json:async()=>({price:gold,symbol:'XAU',currency:'USD',updatedAt:iso()})});
 env.fetch=poll;gold=3598;
 env.satIdeasList=[{...zone,id:'persist'},{...zone,id:'family',pb_acct:'fam'}];
 const [main,fam]=live.plans();
 await step();
 const first=live.read(main);
 assert.equal(first.price,3598);
 const ack=()=>live.act({dataset:{levKey:main.key,at:String(first.at)}},true);
 gold=3620;await step();await step();
 assert.match(live.renderEvent(live.priority('main')[0]),/นอก Zone แล้ว/);
 assert.equal(live.read(main).at,first.at);
 const freshEnv={...env,sessionStorage:{getItem:()=>null,setItem(){}}};
 vm.runInNewContext(helpers+'\n'+src.replace('return {html,schedule,reset,act,paint,priority,signature,renderEvent,connect,satReady,disconnect,quoteFresh,display,assetKey,zoneBounds}', 'return {html,schedule,reset,act,paint,tick,read}')+'\nthis.live=levLive',freshEnv);
 freshEnv.live.tick();await new Promise(setImmediate);
 assert.equal(freshEnv.live.read(main).price,3598);
 assert.equal(live.priority().length,2);ack();assert.equal(live.priority().length,1);assert(live.read(main).seen);assert(!live.read(fam).seen);
 gold=3597;await step();assert(!live.read(main).seen);
 ack();assert(!live.read(main).seen);
 assert.equal(live.read(live.target({...zone,id:'persist',sx1_zone:'3700'},'main')),null);
 env.satIdeasList=[];await step();assert.equal(live.plans().length,0);
 env.satIdeasList=[levelPlan];gold=3594;await step();
 assert.equal(live.priority().length,0);
 gold=3596;await step();
 assert.match(live.renderEvent(live.priority('main')[0]),/ข้าม Key Level 3,595[.]50/);
 assert.match(received.at(-1),/ข้าม Key Level/);
 const count=received.length;
 gold=3595.5;await step();assert.equal(received.length,count);
 console.log('PASS Key Level exact, crossing, debounce, stale gap and checkbox-only setup');
 console.log('PASS Do now survives restart and exit, scoped acknowledgement, re-entry, changed levels and cancellation');
})().catch(e=>{console.error(e);process.exitCode=1});

// Render the real Do now template with pinned, already listed and ordinary plans.
{
 const start=html.indexOf('function td6bDoNowHtml(');
 const template=html.slice(start,html.indexOf('\n}',start)+2);
 const row=id=>({key:'b:'+id,sym:id,port:'sat',it:{kind:'sat',id,acct:'main'}});
 const zone=row('XAU'),entry=row('BTC'),other=row('other');
 const stub=()=>'',identity=x=>x;
 let hits=[zone,entry].map(x=>({p:{id:x.sym,acct:'main',kind:x===zone?'Zone':'Entry'},status:''}));
 const ctx={td6bE:identity,td6bAccts:()=>['main'],lr2AcctWord:env.lr2AcctWord,acctList:env.sat7dAccts(),vs2Price:String,focusLegacy:()=>false,
  au2ChipHtml:stub,levLive:{priority:()=>hits,signature:stub,html:stub,renderEvent:()=>'<em>trigger</em>'},
  lr2AcctOf:it=>it.acct,td6cAct:x=>({label:'Step',fn:'step'+x.sym+'()',k:'zone'}),
  focusTodayReady:()=>false,td6cQ:identity,td6cFn:identity,vs2Direction:stub,v491TodayActionLabel:(x,a,l)=>l,
  td6bWhen:stub,focusTodayDoDetail:stub,todayOwner:stub,todayRoute:stub,v491RowDisclosure:stub,
  focusTodaySetupHtml:()=>'<i>pinned</i>',EX2:{}};
 const helper=(from,to)=>html.slice(html.indexOf('function '+from+'('),html.indexOf('function '+to+'('));
 vm.runInNewContext(helper('todayTag','todayOwner')+helper('todayEntryLabel','td6bDoNowHtml')+template,ctx);
 const draw=()=>ctx.td6bDoNowHtml([other,entry],null,[zone],[other,zone,entry]);
 const rendered=draw();
 assert.match(rendered,/today-account">Main</);
 other.it.acct='fam';assert.match(draw(),/today-account family">Family</);
 other.it.acct='main';ctx.acctList=[{id:'main'}];assert.doesNotMatch(draw(),/today-account/);
 assert.deepEqual([...rendered.matchAll(/data-td6b-di="b:(.*?)"/g)].map(x=>x[1]),['XAU','BTC','other']);
 assert(!rendered.includes('pinned'));
 assert.match(rendered,/stepXAU\(\)/);assert.match(rendered,/stepBTC\(\)/);
 hits[0].status='นอก Zone แล้ว';assert(!draw().includes('stepXAU()'));assert.match(draw(),/bdOpen/);
 hits=[];assert.match(draw(),/pinned/);assert(!draw().includes('trigger'));
 console.log('PASS Do now alert order, pin restoration, original actions and out-of-zone review');
}
