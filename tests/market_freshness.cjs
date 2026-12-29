// Offline. Run with node tests/market_freshness.cjs.
const assert = require('node:assert/strict');
const src = require('node:fs').readFileSync(require('node:path').join(__dirname, '../index.html'),'utf8');
const block = (a,b)=>src.slice(src.indexOf(a),src.indexOf(b,src.indexOf(a)));
const cache = new Map();
const {marketAge,defaultSetDays,mt1StaleDays} = new Function('localStorage','thaiToday',
  block('const UX3_CLOSE_MIN','function ux3DataAsOf(')+
  block('function mt1StaleDays(', '\n}')+'\n}\nreturn {marketAge,defaultSetDays,mt1StaleDays}'
)({getItem:k=>cache.get(k)},()=> '2026-12-29');
function check(market,from,time,want){
  assert.equal(marketAge(from,market,Date.parse(time+'Z')),want,market+' '+from+' to '+time);
}
check('TH','2026-04-10','2026-04-15T11:00',0);
check('TH','2026-12-15','2026-12-17T09:39',0);
check('TH','2026-12-15','2026-12-17T09:40',1);
check('TH','2026-12-30','2027-01-03T11:00',0);
check('TH','2026-12-30','2027-01-04T10:00',1);
check('TH','2027-12-30','2028-01-05T12:00',null);
check('US','2026-04-02','2026-04-05T21:00',0);
check('US','2026-07-02','2026-07-06T20:14',0);
check('US','2026-07-02','2026-07-06T20:15',1);
check('US','2026-11-25','2026-11-27T18:14',0);
check('US','2026-11-25','2026-11-27T18:15',1);
check('US','2026-02-30','2026-12-01T12:00',null);
assert.equal(mt1StaleDays('2026-12-11','2026-12-17','ABC.BK'),3);
assert.equal(mt1StaleDays('2026-12-11','2026-12-17','US'),4);
const key='investment.set.closures.v1.2027';
const days=defaultSetDays('2027').replace('01-01 ','01-01 01-05 ');
for(const [raw,age] of [[undefined,1],[JSON.stringify({checked:'2026-12-29',days}),0],['broken',1],[JSON.stringify({checked:'2026-12-29',days:days.replace('01-01 ','')}),1]]){
  cache.set(key,raw);
  check('TH','2027-01-04','2027-01-05T10:00',age);
}
console.log('Market freshness passed');

// Each install reads the public backend directly. Reject rollback and never
// require browser storage to be available for a successful online refresh.
async function isolatedInstall(blocked){
  const storage=new Map();
  let rows={'2027':{days,checked:'2026-12-29'}};
  const local={
    getItem(k){if(blocked)throw Error('disabled');return storage.get(k)},
    setItem(k,v){if(blocked)throw Error('disabled');storage.set(k,v)}
  };
  const transport=async (url,opts)=>{
    if(!url.endsWith('/v1/set-calendar')||opts.credentials!=='omit'||!rows)throw Error('offline');
    return {ok:true,json:async()=>rows};
  };
  const launch=()=>new Function('localStorage','thaiToday','fetch','state',
    block('const UX3_CLOSE_MIN','function ux3DataAsOf(')+
    ';return {sync:()=>{setSyncAt=0;return refreshSetCalendar()},closed:()=>setClosures("2027").has("01-05")}'
  )(local,()=> '2026-12-29',transport,null);
  const app=launch();
  assert.equal(app.closed(),false);
  await app.sync();
  assert.ok(app.closed());
  rows={'2027':{days:defaultSetDays('2027'),checked:'2026-12-28'}};
  await app.sync();
  assert.ok(app.closed());
  rows=null;
  const restart=launch();
  await restart.sync();
  assert.equal(restart.closed(),!blocked);
}
Promise.all([isolatedInstall(false),isolatedInstall(true)]).then(()=>console.log('Independent calendar sync passed')).catch(e=>{console.error(e);process.exitCode=1});
