'use strict';
const assert=require('node:assert/strict');
const html=require('node:fs').readFileSync(__dirname+'/../index.html','utf8');
function read(name){
  const start=html.indexOf('function '+name+'(');
  assert.ok(start>=0,name);
  return html.slice(start,html.indexOf('\n}',start)+2);
}
const names=['orderPrice','sx1PriceIssue','watchQtyAccount','quickInputsEnabled','watchQtyShow','watchQtyEdit','deWatchCheck'];
const {orderPrice,sx1PriceIssue,watchQtyAccount,watchQtyEdit,deWatchCheck}=new Function(
  'deWatchPosition','dePlanOptions','re4Due','re1CardModel','re1Money','fmt0','lr2AcctWord',
  names.map(read).join('\n')+';return {'+names+'}'
)(()=>null,()=>[['D']],()=>false,({acct})=>({m:{qty:acct==='main'?92:30,money:1},spec:{fx:33,lotStep:1}}),String,String,String);
for(const v of ['1,2','2e3','-1','0','2345x','1.2.3',''])assert.equal(orderPrice(v),null);
assert.equal(orderPrice('2,342.50'),2342.5);
const gold={name:'XAUUSD',priceDecimals:2};
assert.equal(sx1PriceIssue(2342.50,2334.25,gold),'');
assert.match(sx1PriceIssue(2342.501,2334.25,gold),/^Entry/);
assert.match(sx1PriceIssue(2342.50,2334.2579,gold),/^SL/);
assert.equal(sx1PriceIssue(1.00005,1.00003,null),'');
const watch={ticker:'NVDA',strategy:'D'},copy=[{},{},{}],badge={};
const shares={value:'',validity:{},get valueAsNumber(){return Number(this.value)},parentElement:{querySelector:()=>badge}};
const elements={shares,account:{},entry:{valueAsNumber:176},stop:{valueAsNumber:168},symbol:{value:'NVDA'},strategy:{value:'D'}};
const form={watch,elements,querySelector:()=>({}),querySelectorAll:()=>copy};
function check(acct,value,ok,edit){
  elements.account.value=acct;
  watchQtyAccount(shares,watch,acct);
  if(edit!=null){shares.value=edit;watchQtyEdit(shares)}
  assert.equal(deWatchCheck(form),ok);
  assert.equal(shares.value,value);
  assert.ok(copy.every(b=>b.disabled===!ok));
}
global.document={activeElement:null};
check('main','92',true);
check('main','80',true,'80');
check('fam','30',true);
check('fam','20',true,'20');
check('main','80',true);
check('fam','20',true);
for(const v of ['0','1.5','31','-1'])check('fam',v,false,v);
check('main','80',true);
elements.stop.valueAsNumber=177;
check('main','80',false);
elements.stop.valueAsNumber=168;
check('main','92',true,'');
check('fam','-1',false);
check('main','92',true);
console.log('PASS order price validation, per-account draft recovery, sizing and Copy guards');

// Display only. An existing broker quantity must never inherit today's streak.
{
 const rate={ok:true,half:true,streak:{half:true,n:3},baseRiskPct:0.25,riskPct:0.125};
 const note=new Function('mpRules','bdE',read('sx1RiskNote')+'; return sx1RiskNote')(
  (acct,kind)=>acct==='main'?{...rate,...(kind==='stock'?{baseRiskPct:0.4,riskPct:0.2}:{})}:{ok:true,half:false},String);
 const s={acct:'main'},o={ok:true},m={factors:['STEP_1'],effPct:0.125};
 assert.match(note(s,o,m),/0\.25% → 0\.125%/);
 assert.match(note({...s,stock:true},o,{factors:['HOMEWORK_70'],effPct:0.14}),/0\.4% → 0\.2% → 0\.14%/);
 assert.equal(note({...s,editing:true},o,m),'');
 assert.equal(note({acct:'family'},o,m),'');
 assert.equal(note(s,{ok:false},m),'');
 assert.match(note({acct:'family'},o,{factors:['NEWS_50'],effPct:0.125}),/ช่วงข่าว 50%/);
 console.log('PASS risk explanation, account isolation, stacked modifiers and saved orders');
}
