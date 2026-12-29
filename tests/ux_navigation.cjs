// Exercise the shipped handlers offline, with a controlled clock and a mock DOM.
const assert = require('node:assert/strict');
const vm = require('node:vm');
const html = require('node:fs').readFileSync(__dirname+'/../index.html','utf8');
function section(a,b){
  const start=html.indexOf(a), end=html.indexOf(b,start);
  assert(start>=0 && end>start,a);
  return html.slice(start,end);
}
const listeners={}, timers=new Map(), opens=[];
let now=1000,id=0,modal=false;
const nodes={};
const el=k=>nodes[k]??={dataset:{},style:{setProperty(k,v){this[k]=v}},classList:{add(k){this[k]=true},toggle(key,v){this[key]=v}},
  setAttribute(key,v){this[key]=v},scrollIntoView(){},querySelector:t=>el(k+' '+t)};
const document={
  addEventListener(k,f){(listeners[k]??=new Set()).add(f)},
  removeEventListener(k,f){listeners[k]?.delete(f)},
  getElementById:el,querySelectorAll:()=>[],
  querySelector:k=>k==='dialog[open]'?modal:k==='.overlay.show'?null:el(k)
};
const tabs=['today','plan','flow','watch','journal','mix'];
const ctx={document,Date:{now:()=>now},window:{...document,matchMedia:()=>({matches:true})},
  setTimeout(f,ms){timers.set(++id,[now+ms,f]);return id},clearTimeout:k=>timers.delete(k),
  kbAppReady:()=>true,bdSheetsOpen:()=>false,bdPopOpen:()=>false,acctActive:'main',
  pb2OpenType:()=>opens.push([ctx.activeTab,ctx.acctActive]),
  visibleTabs:()=>tabs,switchTab:t=>ctx.activeTab=t,lr4Events:()=>[],lr4Phone:()=>false,
  lr4CalGridHtml:()=>'',lr4SelectedMonday:()=>'',v491AgendaHtml:()=>'Gold',
  pbRender:()=>{},satPbKeyOf:()=>true,localStorage:{setItem(){}},sheets:0,lr4CalSheet:()=>ctx.sheets++};
vm.createContext(ctx);
const run=src=>vm.runInContext(src,ctx);
run(section('const SWIPE_NEVER_SEL','/* Phone section paging'));
function advance(ms){
  now+=ms;
  for(const [key,[at,f]] of timers) if(at<=now){timers.delete(key);f()}
}
run(section('function pb2OpenType()', 'function pb2OpenAsset('));
Object.assign(ctx,{focusLegacy:()=>false,acctList:[{id:'main'},{id:'fam'}],closeMoreMenu(){},bdChip:'all',
  pb2Render(){opens.push([ctx.activeTab,ctx.acctActive,ctx.pb2.nacct])}});
ctx.pb2HoldT=0;
el('bdPop').remove=()=>{};
run(section('bdPopClose = function(){ pb2 = null;', 'bdNewOpen = function(){ pb2OpenType();'));
let portrait=true;
ctx.window.matchMedia=()=>({matches:portrait});
function fire(type,x=120,n=1,y=700,plan=true,button='source'){
  const point={clientX:x,clientY:y};
  const e={target:{closest:s=>s===".tabbtn" && plan!==null ? el(button) : plan!==null&&(s==='#tabsMain'||s==='.topbar'||(plan&&s==='#tabBtnPlan'))},cancelable:true,
    touches:type==='touchend'?[]:Array(n).fill(point),changedTouches:[point],preventDefault(){this.prevented=true},
    stopImmediatePropagation(){},stopPropagation(){}};
  for(const f of [...listeners[type]||[]]) f(e);
  return !!e.prevented;
}
for(const vertical of [true,false]) for(const tab of tabs) for(const acct of ['main','fam']){
  portrait=vertical;
  ctx.activeTab=tab;ctx.acctActive=acct;fire('touchstart');advance(449);assert.equal(opens.length,0);
  advance(1);advance(500);assert.equal(opens.length,0);
  fire('touchend');assert(!fire('click'));
  const dy=vertical?-1:1;
  fire('touchstart');fire('touchmove',125,1,700+dy*25);
  if(vertical){
    assert.equal(el('planPullHint').dataset.state,'pull');
    const lift=parseFloat(el('planPullHint').style['--lift']);
    fire('touchmove',125,1,650);assert.equal(el('planPullHint').dataset.state,'ready');advance(159);assert.equal(opens.length,0);
    assert(parseFloat(el('planPullHint').style['--lift'])<lift);
    advance(1);assert.equal(el('planPullHint').dataset.state,undefined);assert.equal(opens.length,1);advance(500);
  }
  assert(fire('touchend',125,1,700+dy*50));
  assert.deepEqual(opens.splice(0),[[tab,acct,['today','flow','watch'].includes(tab)?acct:'main']]);
  assert(fire('click'));
  assert(!fire('click',120,1,240,null),'Immediate dialog close must reach the picker');
  assert(fire('click'),'Second compatibility click on the bar is still swallowed');
  assert(!fire('click',120,1,700,false,'flow'),'Guard must only cover the initiating button');
  ctx.bdPopClose();
  assert(!fire('click'),'Closing the picker must release the source button immediately');
  assert.equal(ctx.activeTab,tab);assert.equal(ctx.acctActive,acct);
  fire('touchstart');fire('touchend');assert(!fire('click'));
  for(const shift of [30,-60]){
    fire('touchstart');fire('touchend',120,1,700+dy*shift);assert.equal(opens.length,0);
  }
  fire('touchstart',120,1,700,false);fire('touchend',120,1,700+dy*60);assert.equal(opens.length,0);
}
portrait=true;
for(const x of [30,90,155,220,285,345]){
  fire('touchstart',x,1,700,false);fire('touchmove',x,1,668,false);advance(60);
  fire('touchmove',x,1,630,false);advance(99);assert.equal(opens.length,0);
  advance(1);assert.equal(opens.splice(0).length,1);
  assert(fire('touchend',x,1,630,false));assert(fire('click'));
}
for(const target of [true,false,null]){
  fire('touchstart',310,1,700,target);fire('touchmove',310,1,650,target);
  advance(target===null?500:150);fire('touchend',310,1,650,target);
  advance(300);assert.equal(opens.length,0);
}
ctx.acctList=[{id:'fam'}];ctx.pb2OpenType();assert.equal(opens.pop()[2],'fam');
ctx.acctList.push({id:'main'});
ctx.activeTab='today';
for(const abort of ['touchmove','touchcancel','blur','orientationchange','visibilitychange','multi','modal','account','tab']){
  ctx.activeTab='today';ctx.acctActive='fam';fire('touchstart');fire('touchmove',120,1,650);
  if(abort==='modal') modal=true;
  else if(abort==='multi') fire('touchstart',120,2);
  else if(abort==='account') ctx.acctActive='main';
  else if(abort==='tab') ctx.activeTab='flow';
  else fire(abort,144);
  advance(500);assert.equal(el('planPullHint').dataset.state,undefined);assert.equal(opens.length,0,abort);fire('touchend',120,1,640);assert.equal(opens.length,0,abort);modal=false;
}
for(const fresh of [false,true]){
  ctx.activeTab='today';fire('touchstart');fire('touchmove',30);advance(500);fire('touchend',30);
  assert.equal(ctx.activeTab,'plan');assert.equal(opens.length,0);
  assert(fire('click'));
  assert(fire('click'));
  if(fresh){fire('touchstart');fire('touchend')}
  else advance(401);
  assert(!fire('click'));
}
console.log('PASS six tabs, two accounts, tap, vertical pull, account defaults by tab, no hold, cancellation, swipe and rapid next tap');
run("let lr4Tab='cal';"+section('function lr4CalRender()', 'function lr4CalGo()'));
for(const name of ['td4MacroGo','lr4ShowPlaybook','pvOpenPlaybook','ideaGoAsset']){
  const start=html.indexOf('function '+name+'(');
  run(html.slice(start,html.indexOf('\n}',start)+2).split('\nfunction ')[0]);
}
const action=html.match(/class="v491-flow-agenda"><h2>Weekly Impact<\/h2><button type="button" onclick="([^"]+)"/)[1];
function check(m){
  assert.equal(el('v491Agenda').hidden,m);
  assert.equal(el('[data-lr4-macro]').hidden,!m);
  assert.equal(el('#lr4Cal .v491-flow-agenda button').textContent,m?'‹ Weekly Impact':'ICT ›');
  assert.equal(el('lr4Cal').classList['macro-open'],m);
  assert.equal(el('#tabFlow .v491-flow-macro')['aria-expanded'],String(m));
}
run('lr4CalRender()');check(false);
for(const open of ['lr4MacroRow()', 'td4MacroGo()', 'pvOpenPlaybook()', 'ideaGoAsset("BTC")']){
  for(const close of [action,'lr4MacroRow()']){
    run(open);run('lr4CalRender()');check(true);run(close);check(false);
  }
}
run(action);assert.equal(ctx.sheets,1);
console.log('PASS four Playbook entry paths, both return paths and ICT');
