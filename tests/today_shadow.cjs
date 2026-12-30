// Pure, synthetic cases. No cloud, UI or private data.
const fs=require('node:fs'),assert=require('node:assert/strict');
const html=fs.readFileSync(__dirname+'/../index.html','utf8');
const block=(a,b)=>html.slice(html.indexOf(a),html.indexOf(b,html.indexOf(a)));
const audit=new Function(block('function todayAudit(', 'const todayShadow=')+block('function wcSymbol(', 'function wcLeaderReason(')+'return todayAudit')();
const card={id:'P',status:'plan',acct:'A',ticker:'TEST',market:'US',px:20,pxDate:'current'};
const row={kind:'core',acct:'A',id:'P',state:'plan'};
const source={accounts:['A','B'],books:{A:{trades:[]},B:{trades:[{id:'T',status:'open'}]}},
 cards:[card,{...card,acct:'B',status:'open',trade_id:'T'}],ideas:[],watch:[{ticker:'TEST',market:'US'},{ticker:'TEST.BK',market:'TH'}],
 rows:[row,{...row,acct:'B',state:'hold'}],age:d=>d==='current'?0:1,day:'current',missed:()=>false,
 research:{date:'current',complete:true,feed:['US:TEST','TH:TEST'],changes:['news','news']},
 gaps:[],signals:[{day:'current',sym:'TEST',id:'leader'},{day:'old',sym:'TEST',id:'old'},{day:'current',sym:'IGNORE',id:'other'}]};
const good=audit(source);
assert.equal(good.status,'checked');
assert.deepEqual(good.changes,['leader','news']);
assert.deepEqual(good.mandatory,{expected:2,matched:2});
const bad=audit({...source,rows:[row,row],research:{...source.research,feed:['US:TEST','US:TEST']}});
assert.deepEqual(bad.coverage.map(x=>x.reason).sort(),['duplicate-feed','duplicate-row','missing-feed','missing-row']);
const stale=audit({...source,research:{...source.research,date:'old'},cards:[{...card,pxDate:'old'},source.cards[1]]});
assert.equal(stale.status,'partial');
assert.equal(stale.freshness.prices.length,1);
assert.deepEqual(stale.changes,['leader']);
const lev={id:'L',v3:true,accts:{B:{trade_id:'T'}}};
assert.equal(audit({...source,cards:[card],ideas:[lev],rows:[row,{id:'L',kind:'sat',acct:'B',state:'hold'}]}).status,'checked');
assert.equal(audit({...source,gaps:['sync']}).status,'partial');
const highlights=new Function(block('function wcSymbol(','function wcMarketData(')+'return wcHighlights')();
const rows=['A','B','C','D'].map(sym=>({sym,k:'d'}));
const params=[{asOf:'current'},rows,[],[],null,()=>true,null,[]];
assert.equal(highlights(...params).length,3);
assert.equal(highlights(...params,Infinity).length,4);
console.log('PASS independent coverage, account overlap, Lev, changes before cap, duplicate and stale sources');
