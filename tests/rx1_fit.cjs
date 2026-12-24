// Exercise the dashboard's fit decisions with controlled geometry.
// Actual browser font metrics and row dimensions are covered by run_tests_rx1.py.
const fs = require('node:fs'), vm = require('node:vm'), assert = require('node:assert/strict');
const html = fs.readFileSync(__dirname + '/../index.html', 'utf8');
const ctx = {document:{}, rxNum:String};
vm.runInNewContext(html.slice(html.indexOf('function rxHtml('),html.indexOf('function rxFit(){')),ctx);
const levels = [{n:2,px:2609},{n:3,px:2592}];
assert.equal(ctx.rxHtml([],null,false,true),'');
const held = ctx.rxHtml(levels,{dir:'short',price:2605},true,true);
assert.doesNotMatch(held,/hidden|data-rx-fit/);
assert.match(held,/2R ✓/);
let mobile=true, grow=true, overflow=false;
const row={getClientRects:()=>[{}],getBoundingClientRect:()=>({height:136.6+(grow && shown()?19.8:0)})};
const line={clientWidth:310,get scrollWidth(){return overflow && shown()?340:310},
  getBoundingClientRect:()=>({height:19.8+(grow && shown()?19.8:0)})};
const make=phone=>({hidden:true,parentElement:{getClientRects:()=>mobile===phone?[{}]:[]},
  getClientRects:()=>[{},{}],closest:q=>q==='.re2-row'?row:line});
const wide=make(false),narrow=make(true),shown=()=>!(mobile?narrow:wide).hidden;
const root={querySelectorAll:()=>[wide,narrow]};
function fit(w,n){ctx.rxFitMarks(root);assert.equal(!wide.hidden,w);assert.equal(!narrow.hidden,n);}
fit(false,false);
grow=false; fit(false,true);
overflow=true; fit(false,false);
overflow=false; mobile=false; fit(true,false);
mobile=true; fit(false,true);
grow=true; fit(false,false);
console.log('PASS RX1 simulated row geometry');
