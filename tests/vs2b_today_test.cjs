// Run with node tests/vs2b_today_test.cjs. Only exercise display helpers.
const assert = require('node:assert/strict');
const html = require('node:fs').readFileSync(require('node:path').join(__dirname,'..','index.html'),'utf8');
const src = (a,b)=>html.slice(html.indexOf('function '+a+'('),html.indexOf('function '+b+'(',html.indexOf('function '+a+'(')));
const api = new Function('td6bE','pvQtyTxt','mt1State','rxSatState','mt1StaleDays','thaiToday','hf5When','pvMoney','td3Num','R_MARKS',
  src('vs2Metric','v491RowDisclosure')+src('td6dTicket','td6cActBd')+';return {vs2Row,td6dTicket,vs2Size,pvQtyLabel}')(
  String,String,it=>it.ms,it=>it.rs,day=>day==='2026-12-01'?8:0,()=> '2026-12-15',String,(_,v)=>'$'+v,String,{comp:[5]});
let n=0;
function check(val){ assert.ok(val); n++; }
assert.equal(api.pvQtyLabel('14,000',{unit:'sh'}),'#14,000');
assert.equal(api.vs2Size(0.25,{unit:'lot'}),'0.25 lot');
assert.equal(api.vs2Size(null,{unit:'sh'}),'—');
assert.equal(api.pvQtyLabel(0,{unit:'sh'}),'#0');
const pv={heldQty:100, price:112, priceAt:'2026-12-14',stop:110,rUnit:5,dir:'long',unit:'sh',legs:[{out:true,done:false,px:135}]};
const it={kind:'core',status:'hold',ref:{plan:{}}};
const hold=(opts={},item={},act={k:'manage',l2:''})=>api.vs2Row({it:{...it,...item},_vs2Pv:{...pv,...opts}},act);
const near=hold({}, {},{k:'stop-near'});
check(near.meta.includes('0.4R from stop'));
check(near.metrics.includes('135'));
check(near.qty.includes('#100'));
check(hold({price:109},{},{k:'stop-near'}).meta.includes('past stop'));
check(hold({price:null}).priceWarning.includes('No price'));
check(hold({price:133}).meta.includes('0.4R to TP'));
check(!hold({price:133,priceAt:'2026-12-01'}).meta.includes('to TP'));
check(hold({price:133,priceAt:'2026-12-01'}).priceWarning.includes('Outdate'));
check(hold({legs:[{out:true,done:true,qty:25}]}).qty.includes('#75'));
const lev=hold({heldQty:.2,unit:'lot',price:74.3,stop:77,rUnit:1,dir:'short',legs:[{out:true,done:true,qty:.2}]},{kind:'sat',rs:{k:'runner',tp2:74}});
check(lev.qty.includes('0.2 lot'));
check(lev.meta.includes('0.3R to TP2'));
let x={it:{kind:'core',tag:'COMP',status:'plan',sl:64},_vs2Pv:pv};
let raw=api.td6dTicket(x.it,pv,36,70,String,null,x);
check(raw.includes('#36 @ 70'));
check(api.vs2Row(x,{blocked:true})===null);
check(api.vs2Row({...x,it:{...x.it,sx1b:true}}, {})===null);
const plan=api.vs2Row(x,{});
check(plan.metrics.replace(/<[^>]*>/g,'').includes('Entry 70Stop 64Size #36'));
check(plan.meta.includes('5R')&&plan.meta.includes('100'));
// Run the actual full and collapsed row renderers without a browser or account.
const render=new Function('api',`
const v491Parking=new Set(['today.compactLayout']),focusLegacy=()=>false,lr2AcctOf=i=>i.acct,lr2AcctWord=([id])=>id==='fam'?'Family':'Main',
 td6bPortOf=i=>i.kind==='sat'?'sat':'comp';
const {vs2Row}=api,td6bE=String,td6cAct=x=>x.action,td6cQ=String,
 td6cFn=String,td6cKey=()=>({txt:''}),td6cStr=String,
 acctList=[{id:'main'},{id:'fam'}],bdFam=a=>a==='fam',
 TD6D_DOT={hold:'green',plan:'blue',ord:'grey'};
`+src('vs2Direction','vs2Metric')+src('td6bAttr','td6dTitle')+src('v491RowDisclosure','focusTodayPins')+src('entryAllocation','entryOpen')
+src('todayTag','todayRoute').split('// Switch through')[0]+src('td6bItemHtml','td6bAssetTxt')
+src('td6dShortRow','td6bCardHtml')+';return [td6bItemHtml,td6dShortRow]')(api);
function rows(row,action={k:'manage',label:'Manage ›',fn:"bdOpen('id')"}){
 const item={acct:'main',id:'id',sym:'XYZ',ref:{},...row.it};
 const z={...row,it:item,action,port:item.kind==='sat'?'sat':'comp',sym:'XYZ',sec:item.status,key:'row'};
 return render.map(fn=>fn(z));
}
const pair=rows({...x,it:{...x.it,acct:'fam'}},{k:'place',label:'Place ›',fn:'place()',st:{txt:'waiting'}});
for(const h of pair){
 check(h.includes('vs2-plan')&&h.includes('Entry')&&h.includes('#36')&&!h.includes('vs2-prices'));
 check(h.includes('>F<')&&h.includes('waiting')&&h.includes('place()'));
}
const splitRows=rows({it:{...it,acct:'fam',ref:{acct:'fam',entrySplit:{account:'fam',port:'comp'},lots:[{px:100,qty:10}]}},_vs2Pv:pv});
for(const h of splitRows){
 check(h.includes('data-account="fam"')&&h.includes('>Family<'));
 check(h.includes('1 / 3 ไม้')&&h.includes('Add 50%')&&h.includes('entryOpen('));
}
const oldRows=rows({it,_vs2Pv:{...pv,priceAt:'2026-12-01'}},{k:'stop-near',label:'Near stop ›',fn:'open()'});
for(const h of oldRows) check(h.includes('Outdate')&&!h.includes('0.4R'));
const shortRows=rows({it:{...it,kind:'sat',acct:'fam',ref:{bias:'Short'},rs:{k:'runner',tp2:74}},_vs2Pv:{...pv,heldQty:.2,unit:'lot',price:74.3,stop:77,rUnit:1,dir:'short'}});
for(const h of shortRows){
 check(h.includes('Short')&&h.includes('0.2 lot')&&h.includes('TP2')&&h.includes('>F<'));
 check(h.includes('vs2-hold')&&!h.includes('vs2-plan')&&h.includes("bdOpen('id')"));
}
for(const h of rows({it,_vs2Pv:{...pv,price:null}},{k:'hw',label:'Homework ›',fn:'hw()'})) check(h.includes('No price')&&h.includes('hw()'));
check(api.vs2Row(x,{blocked:true})===null);
check(hold({priceAt:null}).priceWarning.includes('Outdate'));
check(!hold({priceAt:null,price:134}).meta.includes('to TP'));
check(hold({price:110}).meta.includes('2026-12-14'));
check(hold({price:132.5}).meta.includes('0.5R to TP'));
check(!hold({price:132.4}).meta.includes('to TP'));
check(hold({priceSrc:'manual'}).metrics.includes('Last'));
check(hold({legs:[{out:true,done:true,qty:30},{out:true,done:true,qty:20}]}).qty.includes('#50'));
check(api.vs2Row({it:{...it,status:'ord'},_vs2Pv:pv},{})===null);
console.log('VS2b Today:',n,'checks passed');
const prev=n;
for(const bias of ['Long','Short']){
 const r=rows({it:{...it,kind:'sat',ref:{bias},status:'ord'}},{fn:'fill()',label:'Filled?',k:'fill'});
 for(const h of r) check(h.includes('data-vs-side="'+bias+'"')&&h.includes('fill()'));
}
const cal=new Function('events','vertical',`
const bdE=t=>String(t).replaceAll('<','&lt;'),wiCurMon=()=>0,lr4Events=()=>events,
 thaiToday=()=>'2026-12-15',Calc={wiAddDays:(_,i)=>'2026-12-'+(14+i)};
`+src('lr4CalGridHtml','lr4CalRender')+';return lr4CalGridHtml(vertical)');
for(const mobile of [true,false]){
 const empty=cal([],mobile);
 check(empty.includes('wiOpenPaste()')&&!empty.includes('data-lr4-day='));
 const grid=cal([{id:'a',day:'2026-12-15',tier:'HIGH',title:'<US> Consumer Price Index full title',hm:'20:30'}],mobile);
 check(grid.includes('Today · Tue 15')&&grid.includes('20:30')&&grid.includes('&lt;US> Consumer Price Index full title'));
 check(grid.split('data-lr4-day=').length===6);
}
const filter=new Function('wl5Filter','wl5Q','shown',`
const escHtml=String,WL5_FILTERS=[['need','Needs homework']];
`+src('vsWatchFilter','wl5Pickers')+';return vsWatchFilter(shown,12)');
check(filter('all','',12)==='');
check(filter('need','',5).includes('5 of 12 · Needs homework'));
check(filter('all','XYZ',0).includes('Clear filters'));
const arch=new Function('L',`const wl1ArchRows=()=>L,escHtml=String,wl1Bare=String,wlArchOpen=false;`+src('wl5ArchHtml','wl5Why')+';return wl5ArchHtml({})');
check(arch([])==='');
check(arch([{sym:'XYZ',item:{ticker:'XYZ'}}]).includes('Restore'));
const todo=new Function('nn','mine',`
const td6bE=String,ln4TodoGrouped=x=>x,ln4TodoItems=()=>[],td5List=()=>mine,
 td6bTodoAll=false,td6cNewsN=()=>nn,ln4Exec=()=>({x:1,y:2}),td6cMineOpen=false,
 td5Open=false,td5EditId='',td5Plus=()=>'<button>+</button>';
`+src('td6cTodoHtml','td6bTodoMore')+';return td6cTodoHtml({})');
check(!/News 0|Mine 0/.test(todo(0,[]))&&todo(0,[]).includes('Exec 1/2'));
check(todo(2,[{}]).includes('News 2')&&todo(2,[{}]).includes('Mine 1'));
console.log('VS2c direction, Flow, Watch and To do:',n-prev,'checks passed');

// Weekend snapshot is a reminder, independent of the review checklist.
{
  const basis = {Main:{ok:true}, Family:{ok:true}};
  const reminder = new Function('re1Accts','re1L','re1Name','td3E',
    src('tdDow','tdMonday') + html.match(/function aw1SnapDue\(acct\)[^\n]+/)[0] + '\n' +
    "let weekendBook='';" + src('weekendAccount','weekendSelect') + src('v491WeekendSnapshot','v491WeekChecklist') + 'return v491WeekendSnapshot;'
  )(()=>Object.keys(basis), id=>({basis:basis[id]}), String, String);
  const sat='2026-12-26', sun='2026-12-27', fri='2026-12-25';
  assert.equal(reminder(fri), '');
  assert.equal(reminder(sat,true), '');
  assert.match(reminder(sat), /Main \+ Family/);
  basis.Main.confirmedThisWeek=true;
  assert.match(reminder(sun), /snapshot · Family<\/span>/);
  basis.Family.confirmedThisWeek=true;
  assert.equal(reminder(sun), '');
  basis.Main.ok=false;
  assert.match(reminder(fri), /snapshot · Main<\/span>/);
  console.log('Weekend snapshot: 6 checks passed');
}
