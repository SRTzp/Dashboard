'use strict';
// Offline production-function tests, no browser, login or external calls.
const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm');
const html=fs.readFileSync(__dirname+'/../index.html','utf8');
function section(start,end){
  const i=html.indexOf('function '+start+'('),j=html.indexOf('function '+end+'(',i);
  assert(i>=0&&j>i);
  return html.slice(i,j);
}
const cache=new Map();
const ctx={
  URL,uid:'one',localStorage:{getItem:k=>cache.get(k)||null},thaiToday:()=>'2026-12-23',
  td6cSort:(_,s,list)=>list,td6bItemHtml:x=>'['+x.key+']',
  rrgSeries:rows=>rows,RRG_MODEL:1,RRG_BENCH:'SPY',rrgToday:()=>'2026-12-23',
  rrgCompute:()=>({}),rrgToWeekly:(dates,closes)=>({dates,closes,highs:closes,lastObs:dates,partial:true}),
  wrData:it=>it
};
vm.runInNewContext(section('wrValidateReview','wrReviewOpen')+section('escHtml','todayISO')+
  section('wrPrice','wrData')+section('todayPhases','td6bCardHtml')+
  section('bdSetup','bdColHtml')+section('rrgBuildRows','rrgMergeRow'),ctx);
const strategy={headline:'H',analysis:'A',snapshot:Array(4).fill(['Label','<img src=x>','B'])};
const x={ticker:'ABC',asOf:'2026-12-22',period:'Q3',momentum:strategy,core:strategy,
  sections:Array(6).fill(['K','V']),sources:[['IR','https://example.org']]};
assert.equal(ctx.wrValidateReview(x,'ABC'),x);
for(const patch of [{asOf:'2026-12-24'},{asOf:'2026-02-30'},{core:null},{momentum:{}},{sections:[]},
  {sources:[['X','javascript:alert(1)']]},{ticker:'OTHER'}]){
  assert.throws(()=>ctx.wrValidateReview({...x,...patch},'ABC'));
}
assert(!ctx.wrReviewGrid(strategy).includes('<img'));
cache.set(ctx.wrReviewKey('ABC'),JSON.stringify(x));
assert.equal(ctx.wrReadReview('ABC').period,'Q3');
ctx.uid='two';assert.equal(ctx.wrReadReview('ABC'),null);
assert.equal(ctx.wrPrice({market:{closes:[1,null,3]}},true),'');
const chart=ctx.wrPrice({market:{closes:Array(63).fill(10)}},false,20);
assert(chart.includes('EMA 20')&&!chart.includes('NaN'));
const items=['plan','ord','hold','plan','ideas'].map((sec,i)=>({key:i,sec,it:i===4?null:{status:sec,sx1b:i===0}}));
const out=ctx.todayPhases(items,new Set());
assert.equal(out.counts,'Setup 1 · เตรียมเข้า 2 · Holding 1');
assert.deepEqual(out.html.match(/\[\d\]/g),['[0]','[1]','[3]','[2]','[4]']);
const prices=a=>new Map(a.map((c,i)=>['d'+i,{c,h:c}]));
const rows=ctx.rrgBuildRows({s:'ABC'},{ABC:prices([100,100,102,104,108,110,130])},prices([100,100,101,102,103,104,105]));
assert(Math.abs(rows.d.relative5-25)<1e-8);
assert(Math.abs(rows.w.relative5-6)<1e-8);
console.log('PASS dashboard views · review validation, user isolation, charts, Today stages and relative returns');
