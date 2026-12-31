const test=require('node:test');
const assert=require('node:assert/strict');
const {periods,rolling,publicRows,flowCard,rotation}=require('../today-market.js');
const weekday=d=>![0,6].includes(new Date(d).getUTCDay());
const set=d=>weekday(d)&&!['2026-12-07','2026-12-10'].includes(d);
const us=d=>weekday(d)&&d!=='2026-12-25';

test('SET synthetic calendar: Dec 16 open but no data, block 20D only',()=>{
  const series=periods(publicRows.SET,false,set);
  assert.deepEqual(series.filter(x=>x.value===null).map(x=>x.date),['2026-12-16']);
  assert.equal(rolling(series,5),5517);
  assert.equal(rolling(series,20),null);
});
test('BTC ETF: Christmas excluded and both rolling periods complete',()=>{
  const series=periods(publicRows['BTC ETF'],false,us);
  assert.equal(series.length,20);
  assert.equal(rolling(series,5),155.4);
  assert.equal(rolling(series,20),Number(publicRows['BTC ETF'].reduce((a,r)=>a+r[1],0).toFixed(6)));
});
test('weekly: a missing report is a gap and holiday-shifted report dates remain adjacent',()=>{
  assert.deepEqual(periods(publicRows['Gold ETF'],true).slice(-5).map(x=>x.value),[-2149,-1084.6,null,727.5,535.9]);
  assert.equal(periods(publicRows['US Equity'],true).length,5);
});
test('unknown session, duplicates, zero and revisions do not become fabricated observations',()=>{
  const input=[['2026-12-11',0],['2026-12-11',0],['2026-12-14',-4]];
  assert.equal(rolling(periods(input,false,weekday),2),-4);
  assert.equal(rolling(periods(input,false,()=>null),2),null);
  assert.equal(rolling(periods(input.concat([['2026-12-14',42]]),false,weekday),2),null);
});
test('offline history displays dated fallback and explicit estimate labels',()=>{
  global.setClosures=()=>new Set(['12-07','12-10']);
  global.ux3IsSession=us;
  const setFlow=flowCard('SET',0);
  assert.match(setFlow,/สำรอง/);
  assert.match(setFlow,/5,633.42/);
  assert.match(setFlow,/20D · ข้อมูลไม่ครบ/);
  const gold=flowCard('Gold ETF',3);
  assert.match(gold,/ประมาณการ/);
  assert.doesNotMatch(gold,/20D/);
  assert.match(gold,/tm-gap/);
});
test('RRG uses real relative5 scores rather than z scores, ranks only available daily values',()=>{
  global.ffState=()=>({rrg:{}});
  global.escHtml=s=>s;
  global.rrgSgn=n=>n.toFixed(2);
  global.lr4ChartHtml=(rows,ph,fit,full,period)=>'preview-'+period;
  global.flowRrgView=(r,tf)=>({rows:[{name:'b',sym:'B',relative5:tf==='D'?2:5},{name:'a',sym:'A',relative5:3},{name:'z',sym:'Z',relative5:null}]});
  const html=rotation();
  assert.ok(html.indexOf('<b>A')<html.indexOf('<b>B'));
  assert.match(html,/5.00/);
  assert.doesNotMatch(html,/<b>Z/);
  assert.match(html,/preview-D/);
});
test('SET: Dec 16 closure makes 20 sessions complete with the configured fallback',()=>{
  const closed=d=>set(d)&&d!=='2026-12-16';
  const series=periods(publicRows.SET,false,closed);
  assert.equal(series.length,20);
  assert.equal(rolling(series,20),-2749.08);
});

test('expanded Research compares adjacent verified periods and refuses to bridge a gap',()=>{
  const gold=rows=>flowCard('Gold ETF',3,{rows});
  assert.match(gold([['2026-12-18',10],['2026-12-25',5]]),/เงินไหลเข้าชะลอลง/);
  assert.match(gold([['2026-12-18',10],['2027-01-01',5]]),/ยังเทียบแนวโน้มไม่ได้/);
  assert.match(gold([['2026-12-18',10],['2026-12-25',-5]]),/พลิกเป็นขายสุทธิ/);
});
