// Two independent Watch clients sharing the existing Firestore mock. No network or credentials.
'use strict';
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const html=fs.readFileSync(__dirname+'/../index.html','utf8');
const mock={window:{},console,setTimeout};
vm.runInNewContext(fs.readFileSync(__dirname+'/mock-firebase.js','utf8'),mock);
const db=mock.window.firebase.__mockDb;
const path=['users','owner','watchlist','ABC'];
const initial={ticker:'ABC',watchResearch:{market:{closes:[1,2]},financial:{quarters:[{sales:80}]}},hw:{trigger:'keep'},note:'keep'};
const source=html.slice(html.indexOf('function wrValidateReview('),html.indexOf('function wrRange('));
function device(){
  const cache=new Map(),d={uid:'owner',wlUnsubUid:'owner',URL,Blob,db,crypto:require("node:crypto"),
    localStorage:{getItem:k=>cache.get(k),setItem:(k,v)=>cache.set(k,v)},cache,thaiToday:()=>'2026-12-27',wlNormTicker:x=>x.toUpperCase(),
    wlItemOf:k=>k==='ABC'?d.item:null,wlCol:()=>db.collection('users').doc(d.uid).collection('watchlist'),
    wl1TrkOf:()=> 'winner',escHtml:String,v491WatchKey:()=> 'data-key="ABC"'};
  d.refresh=()=>{d.item=db.__getDoc(path);d.wlItems=d.item?[d.item]:[]};
  d.refresh();vm.runInNewContext(source,d);return d;
}
const view={headline:'Growth',analysis:'Test',snapshot:Array(4).fill(['Label','Value','Note'])};
const review={ticker:'ABC',asOf:'2026-12-25',period:'Q3',momentum:view,core:{...view,headline:'Moat'},
  sections:Array(6).fill(['Topic','Detail']),sources:[['IR','https://example.org']]};
async function check(){
  db.__seedDoc(path,initial);
  const mac=device(),phone=device(),json=JSON.stringify(review);
  const header=mac.wrReviewHeader(initial);
  assert.equal((header.match(/<button/g)||[]).length,1);
  assert(header.includes('AI Business Review')&&!header.includes('Import JSON'));
  mac.cache.set(mac.wrReviewKey('ABC'),json);assert.equal(mac.wrReadReview('ABC').period,'Q3');
  await mac.wrMigrateReviews('owner');
  assert.equal(mac.cache.get(mac.wrReviewKey('ABC')),json);
  phone.refresh();mac.refresh();
  assert.equal(phone.wrReadReview('ABC').core.headline,'Moat');
  const expected=phone.wrReviewRemote('ABC');
  const update=JSON.stringify({...review,period:'Q4',asOf:'2026-12-26',privateField:'discard'});
  await phone.wrSaveReview('ABC','owner',expected,update);
  await assert.rejects(mac.wrSaveReview('ABC','owner',expected,JSON.stringify({...review,period:'stale',asOf:'2026-12-26'})),/another device/);
  mac.refresh();const current=mac.wrReviewRemote('ABC');
  assert.equal(mac.wrReadReview('ABC').period,'Q4');assert(!current.includes('privateField'));
  const {businessReviewJson,...rest}=db.__getDoc(path);assert.deepEqual(JSON.parse(JSON.stringify(rest)),initial);
  for(const bad of [json,'{',' '.repeat(200001),JSON.stringify({...review,ticker:'XYZ'}),JSON.stringify({...review,sources:[['x','javascript:alert(1)']]})])
    await assert.rejects(mac.wrSaveReview('ABC','owner',current,bad));
  db.__denyPath(path);await assert.rejects(mac.wrSaveReview('ABC','owner',current,update));db.__allowPath(path);
  mac.uid='other';assert.equal(mac.wrReadReview('ABC'),null);
  await assert.rejects(mac.wrSaveReview('ABC','owner',current,update));
  assert.equal(db.__getDoc(path).businessReviewJson,current);
  phone.refresh();db.__seedDoc(path,{...initial,archived:true});
  await assert.rejects(phone.wrSaveReview('ABC','owner',current,update));
  await phone.wlCol().doc('ABC').delete();
  await assert.rejects(phone.wrSaveReview('ABC','owner',current,update));assert.equal(db.__getDoc(path),undefined);
  console.log('PASS Business Review · one action, legacy sync, two devices, stale saves, safety and provider isolation');
}
check().catch(e=>{console.error(e);process.exitCode=1});
