// Isolated clients running the shipped persist path against one versioned in-memory document.
'use strict';
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const html=fs.readFileSync(__dirname+'/../index.html','utf8');
const source=html.slice(html.indexOf('let bookSession=null;'),html.indexOf('function retrySync(){'))+
  '\nresetBookSession();bookSession.base=bookTradeBase(initial);bookSession.accept=accept;globalThis.session=bookSession;';
const copy=structuredClone;
function server(){
  const s={version:0,doc:{_v:2,accounts:[{id:'main'},{id:'fam'}],books:{
    main:{trades:[{id:'x',qty:10,sl:90}]},fam:{trades:[{id:'y',qty:7,sl:50}]}}}};
  const read=()=>{const data=copy(s.doc);return {data:()=>copy(data),metadata:{fromCache:false},exists:true}};
  const ref={get:async()=>read()};
  s.db={collection:()=>({doc:()=>ref}),async runTransaction(fn){
    if(s.offline)throw Error('offline');
    for(let retry=0;retry<4;retry++){
      const version=s.version;let write;
      await fn({get:async()=>read(),set:(r,p,o)=>{assert.equal(r,ref);write=()=>{
        for(const key of o.mergeFields){
          if(key.startsWith('books.')){
            const id=key.slice(6);s.doc.books[id]=copy(p.books[id]);
          }else s.doc[key]=copy(p[key]);
        }
      }}});
      if(s.pause){const wait=s.pause;s.pause=null;await wait()}
      if(s.version!==version)continue;
      write();s.version++;return;
    }
    throw Error('Too many retries');
  }};
  return s;
}
function device(s,acct='main'){
  const raw=copy(s.doc),events={};
  const e={uid:'test',initial:raw,acctList:raw.accounts,acctBooks:raw.books,acctActive:acct,state:raw.books[acct],acctExtra:{},acctCtx:null,
    serverConfirmed:true,stateFromServer:true,pendingLocalWrite:false,pendingDeletedBookIds:[],persistTimer:null,cl2aBusy:false,cl2aGateOn:false,
    db:s.db,dirtyBooks:new Map(),window:{addEventListener:(k,f)=>events[k]=f},console:{error(){},warn:console.warn},
    // Headless clients have no mounted Today panel or broker sheet.
    document:{querySelector:()=>null},clearTimeout(){},setTimeout:()=>1,
    wlBookForWrite:x=>x,fsSafe:x=>x,hf6Ok:()=>e.error=null,hf6Fail:(k,err)=>e.error=err,setSyncBadge:b=>e.badge=b,
    accept(snap){const raw=snap.data();e.session.base=e.bookTradeBase(raw);e.acctBooks=raw.books;e.state=raw.books[acct];e.badge='saved'},
    events};
  vm.runInNewContext(source,e);
  return e;
}
async function test(){
  for(const reverse of [false,true]){
    const s=server(),mac=device(s),phone=device(s);
    mac.state.trades[0].qty=5;phone.state.trades[0].sl=95;
    const [first,second]=reverse?[phone,mac]:[mac,phone];
    await Promise.all([first.doPersist(),second.doPersist()]);
    assert.equal(s.version,1);assert.equal(first.badge,'saved');assert.equal(second.badge,'error');
    assert.equal(second.session.conflict,true);assert(second.pendingLocalWrite);
    assert.deepEqual(s.doc.books.main.trades,first.state.trades);
    await second.doPersist();assert.equal(s.version,1);
    let downloads=0,reloads=0;
    second.confirm=()=>true;second.location={reload:()=>reloads++};
    second.exportBackupNow=async()=>{downloads++;return false};
    await second.reviewBookConflict();assert.equal(reloads,0);assert.equal(downloads,1);
    second.exportBackupNow=async()=>true;await second.reviewBookConflict();assert.equal(reloads,1);
  }
  for(const acct of ['main','fam']){
    const s=server(),a=device(s),b=device(s,acct);
    a.state.trades[0].qty=5;b.acctBooks.fam.trades[0].sl=55;b.dirtyBooks.set('fam',1);
    await a.doPersist();await b.doPersist();
    assert.equal(b.badge,'saved');assert.equal(s.doc.books.main.trades[0].qty,5);assert.equal(s.doc.books.fam.trades[0].sl,55);
  }
  for(const conflict of [true,false]){
    const s=server(),a=device(s),b=device(s);s.offline=true;b.state.trades[0].sl=95;
    await b.doPersist();assert.equal(b.badge,'error');assert(b.pendingLocalWrite);
    s.offline=false;if(conflict){a.state.trades=[];await a.doPersist()}
    b.events.online();await b.session.tail;
    assert.equal(b.session.conflict,conflict);assert.equal(s.version,1);
    assert.equal(s.doc.books.main.trades[0]?.sl,conflict?undefined:95);
  }
  const s=server(),a=device(s);a.state.trades[0].qty=8;
  s.pause=async()=>{
    a.state.trades[0].qty=6;a.pendingLocalWrite=true;
    a.next=a.doPersist();
  };
  await a.doPersist();await a.next;
  assert.equal(s.version,2);assert.equal(s.doc.books.main.trades[0].qty,6);assert.equal(a.badge,'saved');
  const b=device(s);b.state.trades[0].qty=1;b.stateFromServer=false;await b.doPersist();assert.equal(s.version,2);
  const c=device(s);c.state.trades[0].qty=2;const pending=c.doPersist();c.uid='other';c.resetBookSession();await pending;assert.equal(s.version,2);
  // Exhaust both save orders for two stale readers. A later settings-only
  // write may succeed, but must never restore deleted shares or an older stop.
  const edits=[
    b=>b.trades[0].qty=4,b=>b.trades[0].sl=96,b=>b.trades=[],
    b=>b.trades.push({id:'extra',qty:3,sl:100}),b=>b.theme='light'
  ];
  let cases=0;
  for(const first of edits)for(const second of edits)for(const parallel of [false,true])for(const acct of ['main','fam']){
    const pair=server(),left=device(pair),right=device(pair,acct);
    first(left.state);second(right.state);
    const reviewed=copy(left.state.trades),later=copy(right.state.trades);
    if(parallel)await Promise.all([left.doPersist(),right.doPersist()]);
    else{await left.doPersist();await right.doPersist()}
    const clash=acct==='main' && first!==second && first!==edits[4] && second!==edits[4];
    assert.equal(left.badge,'saved');assert.equal(right.session.conflict,clash);
    assert.deepEqual(pair.doc.books.main.trades,acct==='main' && first===edits[4]?later:reviewed);
    if(acct==='fam')assert.deepEqual(pair.doc.books.fam.trades,later);
    cases++;
  }
  console.log('PASS',cases,'two-device save combinations');
  // Also run the transaction with the project's browser mock, including its delete token.
  const mock=server(),context={window:{},setTimeout,console};
  vm.runInNewContext(fs.readFileSync(__dirname+'/mock-firebase.js','utf8'),context);
  const firebase=context.window.firebase,path=['users','test'];
  mock.db=firebase.__mockDb;
  mock.db.__seedDoc(path,{...mock.doc,untouched:'keep'});
  const client=device(mock);client.firebase=firebase;
  client.pendingDeletedBookIds.push('fam');
  client.acctList=client.acctList.filter(a=>a.id==='main');
  client.state.trades[0].qty=6;
  await client.doPersist();
  const result=mock.db.__getDoc(path);
  assert.equal(client.badge,'saved');assert.equal(result.books.main.trades[0].qty,6);
  assert.equal(result.books.fam,undefined);assert.equal(result.untouched,'keep');
  console.log('PASS two-device conflict, backup guard, Main/Family, offline retry, remote delete, in-flight edits and session isolation');
}
test().catch(e=>{console.error(e);process.exitCode=1});
