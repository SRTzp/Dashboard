'use strict';
const assert=require('node:assert/strict'),vm=require('node:vm');
const A=require('../re1-adapter.js'),src=require('node:fs').readFileSync(__dirname+'/../index.html','utf8');
const section=(a,b)=>src.slice(src.indexOf(a),src.indexOf(b,src.indexOf(a)));
const ids=['main','fam'],accounts=ids.map(id=>({id,name:id})),books={};
const settings=equity=>({fx:33,equitySnapshots:[{id:'s',equity,bkkDate:'2026-12-21',confirmed:true}]});
const trade=(id,sym,qty,entry,sl,mult,cur,port='satB')=>({id,sym,qty,entry,sl,sl0:sl,mult,cur,port,status:'open',bias:'Long',date:'2026-12-21'});
const gold=trade('g','XAUUSD',.05,2640,2600,100,'USD'),nv=trade('n','NVDA',11,100,95,1,'USD','core');
books.main={settings:settings(5e6),trades:[gold,nv]};
const s50=trade('s','S50',4,900,880,1,'THB');
books.fam={settings:settings(1e7),trades:[s50,{...nv,qty:5},trade('p','PTT.BK',3000,33,30,1,'THB','core')]};
const env={acctList:accounts,getBookSafe:id=>books[id],getBook:id=>books[id],ps1E:id=>books[id].settings.equitySnapshots[0].equity,
  thaiToday:()=>'2026-12-25',in1NoCap:s=>s,re1DryKey:String,PORTS:{core:{cur:'THB'},satB:{cur:'USD'}},
  productCfg:s=>({contract:{S50:200,XAUUSD:100}[s]||1,lotStep:1,minLot:1,cur:s==='S50'?'THB':'USD'})};
vm.createContext(env);
vm.runInContext([section('function tradeCur(','function portCapTHB'),section('const PRODUCTS =','function productCustomMap'),section('function lr5cIsFut','/* Port only.'),
 section('function in1Snap(','function in1AcctOfState'),section('function re1DrySrc','let re1DryLast'),
 section('function lr2Futures','function lr2ActHead')].join('\n'),env);
const leg=(t,px,fx=33)=>env.portLeg(t,fx,px);
for(const mult of [1,200]){
  s50.mult=mult;
  const input=env.re1DrySrc();input.now=Date.parse('2026-12-25T05:00:00Z');
  const counters=id=>A.live(input,id).mp.counters;
  assert.equal(counters('fam').weekUsed,25825);
  assert.equal(counters('main').weekUsed,8415);
  assert.equal(s50.mult,mult);
  assert.equal(env.lr2Futures('fam'),.072);
  assert.equal(env.lr2Futures('main'),null);
  assert.deepEqual(JSON.parse(JSON.stringify(leg(s50,930))),{amount:720000,market:744000,pnl:24000,atStop:-16000,risk:16000,qty:4});
}
for(const mult of [1,300])assert.equal(leg({...s50,sym:'GO',mult},910).risk,24000);
assert.equal(leg({...nv,sym:'GO'},110).risk,1815);
assert.equal(leg({...nv,sym:'GOZ26'},110).risk,1815);
for(const sym of ['GO','GOZ26','GOH27']){
  const raw={...s50,cur:undefined,mult:1,sym};
  assert.equal(leg(raw,930).pnl,36000);
  assert.equal(leg(raw,930).risk,24000);
  assert.equal(raw.cur,undefined);assert.equal(raw.mult,1);
}
for(const sym of ['GOOG','GOLD','GOA26','GOZ2','GOZ260'])assert.equal(env.lr5cIsFut(sym,'satB'),null);
assert.equal(leg({...s50,sym:'S50Z26',mult:1},930).risk,16000);
assert.equal(leg({...s50,bias:'Short',sl:920},890).pnl,8000);
assert.equal(leg({...s50,bias:'Short',sl:880},870).atStop,16000);
assert.equal(leg({...s50,sl:920},930).risk,0);
assert.equal(leg({...nv,sl:105},110).atStop,1815);
assert.equal(leg({...nv,sl:100},110).atStop,0);
assert.equal(leg({...nv,sl:null},110).atStop,null);
assert.equal(leg(gold,null).pnl,null);
assert.equal(leg(gold,2650).pnl,1650);
assert.equal(leg(gold,2650,null),null);
const st=books.main.settings;
assert.equal(env.portCash(st),null);
st.equitySnapshots[0].split={core:4e6,sat:1e6,cash:0};
assert.equal(env.portCash(st).cash,0);
st.equitySnapshots[0].split.cash=100;
assert.equal(env.portCash(st),null);
console.log('PASS Port: futures formats, risk engine per account, FX, long/short, missing data and cash');
