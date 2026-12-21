'use strict';
// Run compact Watch keyboard handlers outside the browser with fixture data.
const fs=require('node:fs'),assert=require('node:assert/strict'),vm=require('node:vm');
const html=fs.readFileSync(__dirname+'/../index.html','utf8');
function section(a,b){
  const start=html.indexOf('function '+a+'('),end=html.indexOf('function '+b+'(',start);
  assert(start>=0 && end>start);
  return html.slice(start,end);
}
const ctx={
  wlView:'wl',wlFull:false,wl5Filter:'all',hw1On:()=>false,hw1BackOn:()=>false,
  wl1Blocked:()=>false,renderWatchlist(){},rs2Save(){},RS2_PAGE:2,
  RS2_PRESET_DEFAULTS:{leaders:{},emerging:{},pullback:{}},
  rs2:{preset:'leaders',sel:'A',shown:2,tick:{}},
  rs2Presets(){return ctx.RS2_PRESET_DEFAULTS},
  wl5FilterSet(v){ctx.wl5Filter=v},
  rs2ScreenSort:()=>'rs',rs2View:v=>{assert.equal(v,'rs');return ['A','B','C','D'].map(t=>({t}))},
  document:{querySelector(s){
    if(s.includes('dialog'))return null;
    return {dataset:{sym:ctx.rs2.sel},scrollIntoView(){ctx.scrolled=true}};
  },querySelectorAll:()=>[]}
};
vm.createContext(ctx);
vm.runInContext(section('kbEditableTarget','kbOpenWatchView')+section('watchListKeys','kbHandle')+
 section('rs2StepRow','rs2TkAll')+section('rs2Set','rs2Reset'),ctx);
let n=0;
function eq(a,b){assert.equal(a,b);n++}
function key(key,extra={}){
  let handled=false;
  ctx.watchListKeys({key,code:key===' '?'Space':key,target:{nodeType:1,closest:()=>null},preventDefault(){handled=true},...extra});
  return handled;
}
for(const [k,f] of [['Right','focus'],['Right','need'],['Right','need'],['Left','focus'],['Left','all'],['Left','all']]){
  eq(key('Arrow'+k),true);eq(ctx.wl5Filter,f);
}
for(const v of ['hw1On','wl1Blocked','hw1BackOn']){
  ctx[v]=()=>true;eq(key('ArrowRight'),false);ctx[v]=()=>false;
}
ctx.wlView='screen';
for(const extra of [{ctrlKey:true},{metaKey:true},{shiftKey:true},{altKey:true},{isComposing:true},{target:{nodeType:1,isContentEditable:true}},{target:{nodeType:1,closest:s=>s.includes('input')}}])eq(key('ArrowRight',extra),false);
eq(key(' '),true);eq(ctx.rs2.tick.A,true);
key(' ',{repeat:true});eq(ctx.rs2.tick.A,true);
key('ArrowRight');eq(ctx.rs2.preset,'emerging');eq(Object.keys(ctx.rs2.tick).length,0);
key('ArrowRight');key('ArrowRight');eq(ctx.rs2.preset,'pullback');
key('ArrowLeft');eq(ctx.rs2.preset,'emerging');
ctx.rs2StepRow(1);ctx.rs2StepRow(1);ctx.rs2StepRow(1);
eq(ctx.rs2.sel,'D');eq(ctx.scrolled,true);eq(ctx.rs2StepRow(1),false);
key(' ');eq(ctx.rs2.tick.D,true);
key(' ');eq(ctx.rs2.tick.D,undefined);
ctx.wlView='idea';eq(key('ArrowRight'),false);
ctx.nt1S=(v,max)=>String(v||'').trim().slice(0,max);
ctx.escHtml=String;
vm.runInContext(section('nt1Chart','nt1ChartErr')+section('watchSnapshotHtml','watchSnapshotDialog'),ctx);
const snapshot=ctx.nt1Chart('https://www.tradingview.com/x/AbC123/');
eq(snapshot.url,'https://s3.tradingview.com/snapshots/a/AbC123.png');
const card=ctx.watchSnapshotHtml(snapshot);
eq(card.includes('data-nt1-zoom'),true);
eq(card.includes('<img src="'+snapshot.url+'"'),true);
eq(card.includes('href='),false);
eq(ctx.watchSnapshotHtml(null).includes('snapshotEdit'),true);
eq(ctx.watchSnapshotHtml(ctx.nt1Chart('https://tradingview.com/chart/abc')).includes('<img'),false);
eq(ctx.nt1Chart('https://tradingview.com.example.org/x/abc/').kind,'link');
console.log(n,'Watch checks passed');
