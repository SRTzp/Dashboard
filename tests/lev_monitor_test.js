// Offline end-to-end contract: Apps Script + two isolated browser contexts.
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const read=file=>fs.readFileSync(__dirname+'/../'+file,'utf8');
const html=read('index.html');
const helpers=['function sx1ZoneParse(t){','function sx1Bias(i){','const SX1_METHODS ='].map(prefix=>{
  const pos=html.indexOf(prefix);
  return html.slice(pos,html.indexOf(prefix.includes('ZoneParse')?'\n}':'\n',pos)+(prefix.includes('ZoneParse')?2:0));
}).join('\n');
const src=html.match(/const levLive = \(\(\)=>\{[\s\S]*?\n\}\)\(\);/)[0];
let now=Date.now(),gold=3550,btc=43950,doc=null,revision=0,writes=0,requests=0,conflict=false;
const Clock=class extends Date{static now(){return now}};
const iso=()=>new Date(now).toISOString();
const response=(obj,code=200)=>({getContentText:()=>JSON.stringify(obj),getResponseCode:()=>code});
const listeners=new Set();
const snap=()=>({exists:!!doc,metadata:{fromCache:false},data:()=>({payload:JSON.stringify(doc)})});
function write(d){doc=d;revision++;writes++;for(const fn of listeners)fn(snap())}
const ref={onSnapshot(opts,cb){listeners.add(cb);cb(snap());return ()=>listeners.delete(cb)}};
const db={async runTransaction(fn){await fn({get:r=>{assert.equal(r,ref);return snap()},set(r,d){assert.equal(r,ref);write(JSON.parse(d.payload))}})}};
const fakeTriggers=[];
const gas={Date:Clock,PROJECT_ID:'mock',PropertiesService:{getScriptProperties:()=>({getProperty:()=> 'user'})},
 LockService:{getScriptLock:()=>({tryLock:()=>true,releaseLock(){}})},
 ScriptApp:{getOAuthToken:()=> 'fake',getProjectTriggers:()=>fakeTriggers,newTrigger:name=>({
  timeBased(){return this},everyMinutes(n){assert.equal(n,1);return this},create(){fakeTriggers.push({getHandlerFunction:()=>name})}
 }),deleteTrigger:t=>fakeTriggers.splice(fakeTriggers.indexOf(t),1)},
 UrlFetchApp:{
  fetch(url,opt){
    assert(url.startsWith('https://firestore.googleapis.com/v1/projects/mock/databases/(default)/documents/users/user/digest/levMonitor'));
    if(opt.method==='patch'){
      if(conflict){conflict=false;doc.rows[0].event.seen=true;revision++;return response({},409)}
      assert(url.endsWith(doc?'updateTime='+revision:'exists=false'));
      write(JSON.parse(JSON.parse(opt.payload).fields.payload.stringValue));
    }
    return doc?response({fields:{payload:{stringValue:JSON.stringify(doc)}},updateTime:String(revision)}):response({},404)
  },
  fetchAll(rs){requests+=rs.length;return rs.map(r=>{
    assert(!r.headers);
    return r.url.includes('gold-api')?response({symbol:'XAU',currency:'USD',updatedAt:iso(),price:gold}):
      response({price:btc,time:iso()});
  })}
 }};
vm.runInNewContext(read('tools/lev-monitor.gs'),gas);
const zone={v3:true,id:'a',asset:'XAUUSD',sx1:true,sx1_zone:'3590-3600',bias:'Long',pb_acct:'main'};
const entry={v3:true,id:'b',asset:'BTC',entry:44000,sx1_method:'Pivot',bias:'Long',pb_acct:'fam'};
function device(ideas=[zone,entry]){
 const store=()=>{const m=new Map();return {getItem:k=>m.get(k),setItem:(k,v)=>m.set(k,v)}};
 const env={db,Date:Clock,AbortController,sessionStorage:store(),localStorage:store(),console,
  setTimeout:()=>1,clearTimeout(){},window:{addEventListener(){}},document:{addEventListener(){},querySelectorAll:()=>[],
  getElementById:()=>null,querySelector:()=>null},navigator:{onLine:true},uid:'user',satUnsubUid:'user',satErr:null,
  serverConfirmed:true,stateFromServer:true,hf8BooksReady:()=>true,sat7dAccts:()=>[{id:'main'},{id:'fam'}],
  bdMissed:()=>false,satV3ClosedKind:()=>null,satV3PlanRowState:()=> 'draft',td3ToastQ:null,
  satIdeasList:ideas,td3SheetUp:()=>true,fetch:async()=>({ok:false})};
 vm.runInNewContext(helpers+'\n'+src.replace('return {html,schedule,reset,act','return {tick,html,schedule,reset,act')+'\nthis.live=levLive',env);
 const api=env.live,off=api.connect('user',ref);
 api.satReady(true);api.tick();
 return {api,env,close(){off();api.disconnect()}};
}
const settle=()=>new Promise(setImmediate);
const tick=()=>{now+=60000;gas.levMonitorTick()};
(async()=>{
 let mac=device();await settle();assert.equal(writes,0);mac.close();
 gas.installLevMonitor();gas.installLevMonitor();assert.equal(fakeTriggers.length,1);
 tick();assert.equal(requests,0);
 mac=device();await settle();assert.equal(doc.rows.length,2);mac.close();
 tick();assert.equal(requests,2);assert(!doc.rows[0].event);
 gold=3594;btc=44002;tick();assert(doc.rows.every(r=>r.event));
 const hit=now;gold=3610;btc=43990;tick();tick();
 assert(doc.rows.every(r=>!r.last.latched&&r.event.at===hit));
 console.log('PASS closed clients, 1-minute trigger, two assets, price exit and durable events');
 const phone=device();mac=device();await settle();
 assert.equal(phone.api.priority().length,2);assert.equal(mac.api.priority('main').length,1);
 const {p,event}=phone.api.priority('main')[0];
 phone.api.act({dataset:{levKey:p.key,at:String(event.at)}});
 await settle();assert.equal(mac.api.priority('main').length,0);assert.equal(mac.api.priority('fam').length,1);
 const n=writes;mac.api.tick();phone.api.tick();await settle();assert.equal(writes,n);
 phone.close();mac.close();
 console.log('PASS cross-device acknowledgement, account isolation, no echo writes');
 gold=3596;tick();assert(!doc.rows[0].event.seen);
 conflict=true;tick();assert(doc.rows[0].event.seen);
 gold=0;tick();assert(doc.unavailable.includes('XAUUSD'));assert(doc.rows[0].event.seen);
 mac=device();await settle();mac.env.satIdeasList=[];mac.api.satReady(false);mac.api.tick();await settle();assert.equal(doc.rows.length,2);
 const lagging=device();await settle();
 mac.api.satReady(true);mac.api.tick();await settle();assert.equal(doc.rows.length,0);
 lagging.api.tick();await settle();assert.equal(doc.rows.length,0);lagging.close();mac.close();
 console.log('PASS lagging client cannot republish unchanged plans');
 const level={...zone,id:'level',setup:{htf:true,trend:true,keyLevel:3555}};
 const watcher=device([level]);await settle();
 assert.equal(doc.rows.length,1);const point=doc.rows[0].plan;
 assert.equal(point.lo,3554.995);assert(point.hi<3555.005&&point.hi>3555.004999);
 for(const price of [3554.9949,3554.995,3554.996,3555,3555.00499,3555.005]){
   const r=gas.levStep_({plan:point,armedAt:now},{price,at:now});
   assert.equal(!!r.event,price>=3554.995&&price<3555.005);
 }
 watcher.close();
 gold=3552;tick();assert(!doc.rows[0].event);
 gold=3557;tick();assert.equal(doc.rows[0].event.message,'ข้าม Zone');
 const reader=device([level]);await settle();
 assert.equal(reader.api.priority('main')[0].p.kind,'Key Level');
 reader.close();
 console.log('PASS background Key Level crossing and retrieval');
 gas.stopLevMonitor();assert.equal(fakeTriggers.length,0);assert(!doc.enabled);
 console.log('PASS re-arm, competing writes, feed failure, cached-plan guard, cleanup and shutdown');
})().catch(e=>{console.error(e);process.exitCode=1});
