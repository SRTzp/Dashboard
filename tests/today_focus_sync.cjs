// Two independent browser stores connected to one mock Firestore.
const fs=require('node:fs'), vm=require('node:vm'), assert=require('node:assert/strict');
const html=fs.readFileSync(__dirname+'/../index.html','utf8');
const src=html.slice(html.indexOf('function focusTodayStage1('),html.indexOf('function focusTodaySetupHtml('))+
  html.slice(html.indexOf("document.addEventListener('focusorderchange'"),html.indexOf("document.addEventListener('keydown'",html.indexOf("document.addEventListener('focusorderchange'")));
const mock={window:{},setTimeout,console};
vm.runInNewContext(fs.readFileSync(__dirname+'/mock-firebase.js','utf8'),mock);
const db=mock.window.firebase.__mockDb;
function device(user,initial=[]){
  const storage=new Map([['dash.focusToday.'+user,JSON.stringify(initial)]]);
  const ctx={db,uid:user,focusLegacy:()=>false,activeTab:'today',todayRefresh(){},re1Toast:assert.fail,
    localStorage:{getItem:k=>storage.get(k),setItem:(k,v)=>storage.set(k,v)}};
  Object.assign(ctx,{acctActive:'main',td6bPortOf:i=>i.port,lr2AcctOf:i=>i.acct,
    bdById:id=>({id,acct:id.startsWith('f')?'family':'main',port:id==='core'?'comp':id==='lev'?'sat':'mom',
      status:id==='holding'?'hold':id==='order'?'ord':'plan',sx1b:true,ref:{sx1_method:id==='ready'?'Pivot':''}}),
    document:{addEventListener:(name,fn)=>ctx.advance=fn}});
  vm.runInNewContext(src,ctx);
  ctx.focusSyncStart(user);
  return ctx;
}
const tick=()=>new Promise(resolve=>setTimeout(resolve,30));
(async()=>{
  const mac=device('user',[['main','old']]);
  await tick();
  const phone=device('user'),other=device('other');
  await tick();
  assert.equal(phone.focusTodayPins().get('main').join(),'old');
  mac.focusTodaySavePins(new Map([['main','new']]));
  phone.focusTodaySavePins(new Map([['main','old'],['family','fam']]));
  await tick();
  for(const d of [mac,phone])assert.deepEqual(Object.fromEntries([...d.focusTodayPins()].map(([k,v])=>[k,v.join()])),{main:'new',family:'fam'});
  phone.focusTodaySavePins(new Map([['family','fam']]));
  await tick();
  assert.equal(mac.focusTodayPins().has('main'),false);
  const returning=device('user',[['main','stale']]);
  await tick();
  assert.deepEqual(Object.fromEntries([...returning.focusTodayPins()].map(([k,v])=>[k,v.join()])),{family:'fam'});
  assert.equal(other.focusTodayPins().size,0);
  for(const id of ['holding','order','core','ready','fam'])mac.focusTodayToggle(id);
  assert.equal(mac.focusTodayPins().has('main'),false);
  mac.focusTodayToggle('stock');
  await tick();
  assert(phone.focusTodayPinned('stock'));
  phone.focusTodayToggle('lev');
  await tick();
  assert.equal(mac.focusTodaySelection(['lev','stock','extra'].map(id=>({it:mac.bdById(id)})),'main').map(x=>x.it.id).join(),'stock,lev');
  let warning='';
  mac.re1Toast=msg=>warning=msg;
  mac.focusTodayToggle('third');
  assert.match(warning,/Unpin/);
  assert.equal(mac.focusTodayPins().get('main').join(),'stock,lev');
  mac.acctActive='family';
  mac.focusTodayToggle('fam2');
  await tick();
  assert.equal(phone.focusTodayPins().get('family').join(),'fam,fam2');
  assert.equal(phone.focusTodayPins().get('main').length,2);
  phone.advance({detail:{state:'ready',acct:'main',id:'stock'}});
  await tick();
  assert.equal(mac.focusTodayPins().get('main').join(),'lev');
  mac.focusTodayToggle('fam2');
  phone.focusTodayToggle('lev');
  await tick();
  assert.equal(phone.focusTodayPins().get('family').join(),'fam');
  assert.equal(mac.focusTodayPins().has('main'),false);
  mac.focusSyncStart(null);
  phone.focusTodaySavePins(new Map());
  await tick();
  assert.equal(mac.focusTodayPins().get('family').join(),'fam');
  assert.equal(returning.focusTodayPins().size,0);
  console.log('Focus sync passed');
})().catch(err=>{console.error(err);process.exitCode=1});
