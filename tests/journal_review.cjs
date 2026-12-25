'use strict';
const assert=require('node:assert/strict'),vm=require('node:vm');
const src=require('node:fs').readFileSync(__dirname+'/../index.html','utf8');
const section=(a,b)=>src.slice(src.indexOf(a),src.indexOf(b,src.indexOf(a)+1));
const main=[{id:'a',qty:1,entry:100,exitPrice:90,sl0:90,exitReason:'sl',cur:'USD',status:'closed'},
  {id:'b',qty:1,entry:100,exitPrice:130,review:{why:'disc'},cur:'USD',status:'closed'}];
const fam=[{id:'a',qty:1,entry:100,exitPrice:170,sl0:90,cur:'THB',exitFx:35,status:'closed',review:{why:'planned'}}];
const books={main:{trades:main,settings:{fx:33}},fam:{trades:fam,settings:{fx:34}}};
const env={uid:'user',thaiToday:()=> '2026-12-25',tradeCur:t=>t.cur,tradeSym:t=>t.cur,re1CostsOn:()=>false,
  LR5:{port:'all'},lrSwIds:()=>['main','fam'],acctList:[{id:'main'},{id:'fam'}],
  withAccount:(id,fn)=>{env.state=books[id];fn()},sl0Of:t=>t.sl0,jBucketOf:()=> 'winner',lr5InPeriod:()=>true,tradeOffPlan:t=>!!t.offPlan,
  getBook:id=>books[id],document:{querySelectorAll:()=>[]},render(){},lr5SheetClose(){},saveBook:id=>{env.saved=id}};
vm.createContext(env);
vm.runInContext([
  section('function realizedPnlOf','function re1CostsRecorded'),
  section('const LR5_WHY =','const LR5_EXIT_EN'),section('const LR5_EXMAP','function lr5Day'),
  section('function lr5WhyOf','function lr5NotTaken'),section('function lr5Stats','function lr5Scope'),
  section('function lr5Find','function lr5Pick'),section('function lr5Save','function lr5SheetClose')
].join('\n'),env);
const t={exitDate:'2026-12-25'};
env.lr5CaptureFx(t,{fx:35});env.lr5CaptureFx(t,{fx:99});assert.equal(t.exitFx,35);
const back={exitDate:'2026-12-01'};env.lr5CaptureFx(back,{fx:32});assert.equal(back.exitFx,undefined);
const legs=[{...main[0],exitFx:30},{...main[1],exitFx:32}];
assert.equal(env.lr5Cash(legs,40).thb,660);
assert.equal(env.lr5Cash(legs,40).estimateThb,false);
assert.equal(env.lr5Cash(main,0).thb,null);
assert.equal(env.lr5Cash(main,0).usd,20);
assert.equal(env.lr5Cash(main,33).estimateThb,true);
assert.equal(env.lr5Cash(fam,33).usd,2);
const rows=env.LR5.rows=env.lr5Collect(),stats=env.lr5Stats(rows,[]);
assert.deepEqual([stats.followed,stats.confirmed,stats.toReview,stats.nR,stats.rSum,stats.thb],[1,2,1,2,6,730]);
const x=env.lr5Find('main:a'),y=env.lr5Find('fam:a');
assert.equal(x.plan.k,'pending');
main[0].offPlan=true;
const flagged=env.lr5Collect();
assert.equal(flagged.find(row=>row.key==='main:a').plan.tx,'× Off plan');
const pending=env.lr5Stats(flagged,[]);
assert.deepEqual([pending.confirmed,pending.disc,pending.toReview],[2,1,1]);
delete main[0].offPlan;
env.LR5.sel=x.key;env.LR5.draft={why:'',lesson:'draft'};
env.lr5DraftChanged();env.lr5Save();assert.equal(env.saved,undefined);
assert.equal(env.lr5DraftFor(x).lesson,'draft');assert.equal(env.lr5DraftFor(y).lesson,'');
env.LR5.draft={why:'stop',lesson:''};env.lr5Save();
assert.equal(env.saved,'main');assert.equal(main[0].review.why,'stop');assert.equal(fam[0].review.why,'planned');
assert.equal(env.lr5DraftFor(x).lesson,'');
assert.equal(env.lr5Stats(env.lr5Collect(),[]).confirmed,3);
console.log('PASS Journal FX per exit, review status, missing stops, draft and account isolation');
