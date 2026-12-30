'use strict';
// Exercise the production model with independent mock books, no live data.
const fs=require('node:fs'), vm=require('node:vm'), assert=require('node:assert/strict');
const src=fs.readFileSync(__dirname+'/../index.html','utf8');
function section(start,end){
  const a=src.indexOf('function '+start+'('), b=src.indexOf('function '+end+'(',a);
  assert(a>0 && b>a);
  return src.slice(a,b);
}
const main={id:'A',acct:'main',ticker:'ABC',status:'plan'};
const family={...main,id:'B',acct:'fam'};
const lev={id:'L',asset:'Gold',v3:true,accts:{main:{trade_id:'X'},fam:{trade_id:'X',pyr_trade_ids:['Y']}}};
const books={main:{trades:[{id:'X',status:'open',entry:50}]},fam:{trades:[
  {id:'X',status:'open',entry:60},{id:'Y',status:'open',entry:70}]}};
const current=[
  {it:{kind:'core',id:'A',acct:'main',ref:main},sec:'plan',key:'b:A'},
  {it:{kind:'core',id:'B',acct:'fam',ref:family},sec:'ord',key:'b:B'},
  {it:{kind:'sat',id:'L',acct:'main',ref:lev},sec:'hold',key:'b:L'}
];
const ctx={
  acctActive:'main',todaySingle:false,focusLegacy:()=>false,v491Parking:new Set(),
  td6bAccts:()=>['main','fam'],td6bItems:()=>current,td6bDoNow:items=>items,focusTodaySelection:()=>[],
  td6Ports:()=>null,wpWeekKey:()=>'',td6bNewsWarn:()=>'',lr2AcctOf:it=>it.acct,
  coreCardsList:[main,family,{...family,id:'C',strategy:'L',ladder:{levels:[{px:100,status:'wait'}],sl:90}},
    {...family,id:'D',status:'open',trade_id:'missing'},{...family,id:'E',status:'closed'},
    {...family,id:'F',archived:true},{...family,id:'G',status:'cancelled'},{...family,id:'H'}],
  bdMissed:id=>id==='H',coreTrackOfCard:c=>c.strategy==='L'?'ladder':'winner',
  satIdeasList:[lev],getBookSafe:key=>books[key],hf8BooksReady:()=>true,tdLabel:String,
  bdFmt:n=>n>0?String(n):'—',td6bE:String,todayTag:()=>'',todayOwner:()=>''
};
vm.runInNewContext(section('todayPortfolioRows','v491TodayHeading')+
  section('td6bItemHtml','td6bAssetTxt'),ctx);
for(const account of [null,'main','fam']){
  ctx.todaySingle=!!account;ctx.acctActive=account||'main';
  const model=ctx.v491DailyModel({});
  const ids=Array.from(model.portfolio,x=>x.it.acct+':'+x.it.id).sort();
  const want=['fam:B','fam:C','fam:D','fam:L','main:A','main:L'].filter(x=>!account||x.startsWith(account+':'));
  assert.deepEqual(ids,want);
  assert(!model.actions.some(x=>x.coverage));
  if(account!=='main'){
    const text=model.portfolio.filter(x=>x.coverage).map(x=>ctx.td6bItemHtml(x,false)).join('');
    assert.match(text,/Entry 100 · SL 90/);
    assert.match(text,/Fill 60/);
    assert.match(text,/ตรวจสอบ Sync/);
    assert.doesNotMatch(text,/onclick|NaN|undefined/);
  }
}
books.fam.trades.forEach(t=>t.status='closed');
assert(!ctx.v491DailyModel({}).portfolio.some(x=>x.it.id==='L'));
console.log('PASS Today reconciliation by book and plan ID, legacy ladders, missing trade, shared Lev and partial legs');
