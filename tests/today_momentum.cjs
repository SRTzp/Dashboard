// Run with node tests/today_momentum.cjs. No network or account writes.
const assert=require('node:assert/strict'), R=require('../risk-engine.js');
const html=require('node:fs').readFileSync(__dirname+'/../index.html','utf8');
const cut=(from,to)=>html.slice(html.indexOf('function '+from+'('),html.indexOf('function '+to+'(',html.indexOf('function '+from+'(')));
const ids=['main','fam'], states={}, now=Date.parse('2026-12-24T12:00:00+07:00');
const ctx={RiskEngine:R,escHtml:String,re1Name:String,re1L:id=>states[id],acctList:ids.map(id=>({id})),td6bAccts:()=>ids};
const functions=['re1Money','re1Pct'].map(n=>html.split('\n').find(line=>line.startsWith('function '+n+'('))).join('\n');
const {detail,header}=new Function(...Object.keys(ctx),functions+'\n'+cut('mpRules','mpHalfTxt')+cut('mpWeekLocked','mpRowState')+cut('mpHeaderHtml','mpWrap')+cut('todayMomentumDetail','td4RiskOpen')+'return {detail:todayMomentumDetail,header:id=>mpHeaderHtml(id,true)}')(...Object.values(ctx));
const ideas=ids.map((account,i)=>({id:account,sym:i?'FAMONLY':'MAINONLY',account,status:'ordered',strategy:i?'sat':'winner',entryAt:now-1,workingOrders:[{qty:i?2:5,entry:120,stop:110,fx:33,mult:1}]}));
for(const id of ids){
 const basis={ok:true,weekEquity:1e6,lastDate:'2026-12-21'};
 states[id]={basis,ideasW:ideas,mp:R.mpState({basis,account:id,ideas,now})};
}
assert.match(detail('main'),/MAINONLY/);
assert.doesNotMatch(detail('main'),/FAMONLY/);
assert.match(detail('fam'),/FAMONLY/);
assert.doesNotMatch(detail('fam'),/MAINONLY/);
assert.match(detail('main'),/฿1,650/);
assert.match(detail('main'),/฿10,350/);
assert.match(detail('fam'),/฿660/);
assert.match(header('main'),/0.165%/);
const L=states.main,k=L.mp.counters;
k.monthUsed=k.monthLimit;
assert.match(header('main'),/Month risk limit/);
assert.doesNotMatch(header('main'),/data-mp-weeklimit/);
k.monthUsed=0;k.dayUsed=k.dayLimit;
assert.match(header('main'),/Day risk limit/);
assert.doesNotMatch(header('main'),/class="v491-cap-hit"/);
k.weekUsed=k.weekLimit;
assert.match(header('main'),/data-mp-weeklimit/);
L.mp.half=true;L.mp.streak.n=2;
assert.match(header('main'),/½ risk/);
assert.doesNotMatch(header('main'),/today.halfRisk/);
k.unknownRisk=['missing'];
assert.match(detail('main'),/Exposure unknown/);
assert.doesNotMatch(detail('main'),/Week risk used/);
L.basis={ok:false};L.mp=R.mpState({basis:L.basis,account:'main',ideas,now});
assert.match(detail('main'),/Confirm equity/);
assert.doesNotMatch(detail('main'),/฿/);
L.basis.snapshot={bkkDate:'2026-09-28'};
assert.match(detail('main'),/Snapshot stale/);
assert.match(detail('main'),/2026-09-28/);
console.log('Today Momentum detail and limit checks passed');

// Include live alerts in the existing Today regression entry point.
require('./lev_live_test.js');
