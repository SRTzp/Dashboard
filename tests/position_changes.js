// Run with node tests/position_changes.js. Exercise the shipped dialogs with mock books only.
'use strict';
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const src=fs.readFileSync(__dirname+'/../index.html','utf8');
function fn(name){
  const i=src.indexOf('function '+name+'(');
  assert(i>=0,name);
  const end=src.indexOf('\n}',i);
  return src.slice(i,end+2);
}
const names=`actionTrade actionCore actionSat actionChanged actionCoreCurrent tradeRevision reviewedTrade
openCancelModal confirmCancel delTrade delTradeDo restoreCancelled coreLinkAsk coreLinkGo cl2Ask rxStopDone
re1SatStopOpen re1SatStopIn re1SatStopApply re1SatStopSave
satV3EffectiveTrades rxSatState rxExit50Open rxExit50In rxExit50Save
mt1Open mt1In mt1Save cpPartialLeg cl2FillOpen cl2FillIn cl2FillSave
coreStopOpen coreStopSave lfStopOpen lfStopSave coreBuyAddOpen coreBuyAddSave
coreBuy1Open coreBuy1Save saveTradeEdit`.split(/\s+/);
const source=names.map(fn).join('\n')+'\n'+src.match(/function cl2AskYes\([^\n]+/)[0]+'\n'+src.match(/function re1SatStopRows\([^\n]+/)[0]+'\n'+src.match(/const satV2Fl = [^\n]+/)[0];
function fixtures(){
  const trade={id:'t',qty:.4,entry:100,status:'open',port:'satB',sym:'XAUUSD',sl:90,bias:'Long'};
  const main={trades:[trade],settings:{}},fam={trades:[{...trade,qty:3}],settings:{}};
  const stock={...trade,id:'stock',qty:30,sym:'XYZ',port:'core'};
  main.trades.push(stock);
  const card={id:'c',trade_id:'stock',acct:'main',market:'US',ticker:'XYZ',status:'open',strategy:'L',plan:{entry:100,stop:90,ps1:{rows:[{qty:30}]}}};
  const idea={id:'i',asset:'XAUUSD',accts:{main:{trade_id:'t'}}};
  const sat={id:'i',kind:'sat',ref:idea,acct:'main',sym:trade.sym};
  const core={id:'c',kind:'core',ref:card,acct:'main',sym:stock.sym};
  const controls={},noop=()=>{},field=id=>controls[id]??={style:{},value:'',setAttribute:noop,classList:{add:noop,remove:noop}};
  const pv={avgEntry:100,dir:'long',price:120,legs:[]};
  const state={c:card,t:stock,held:30,part:10,px:120,reached:true,next:{n:3},pv,stopTo:100,canMove:true,dir:'long',mt:{sales:[]},n:0,qty0:30};
  const x={trade,stock,idea,main,fam,sat,card,state,controls,pv,writes:0,logs:0,coreDlg:null,teCtx:null,cl2Fill:null,
    document:{getElementById:field},cancelRevision:null,cancelAcct:null,cancelTradeId:null,cl2AskCb:null,
    PORTS:{satB:{name:'Momentum'}},withAccount:(a,f)=>f(),populateReasonSelect:noop,updateCancelImagePreview:noop,
    reasonTagById:noop,coreCloseCardOfTrade:noop,coreCardOfTrade:noop,ln4Toast:noop,hf5StopPrev:noop,
    coreCardsList:[card],acctList:[{id:'main'},{id:'fam'}],getBook:a=>({main,fam})[a],
    coreEl:field,coreNum:Number,coreSheetClose(){x.coreDlg=null},coreSheet(kind,html){
      for(const m of html.matchAll(/<input [^>]*id="([^"]+)"[^>]*>/g)){
        const f=field(m[1]);f.value=m[0].match(/value="([^"]+)"/)?.[1]||'';f.checked=m[0].includes('checked');
      }
    },saveBook(a){if(a!=='main')throw Error(a);x.writes++},bdWriteWithLog(){x.logs++},
    coreView:()=>({kind:'open',stop:90}),coreCtxC:noop,coreAddRe1:()=>({ok:true,blocked:[],r:{qty:5},px:110,stop:95}),
    coreBuyAddIn:noop,coreBuy1In:noop,tePrev:()=>trade,mt1State:()=>state,mt1StopLbl:String,
    mt1Mn:()=>String,sat7dIdea:()=>idea,satV3PyrOpenTrades:()=>[],satV2Tps:()=>({tp1:115,tp2:130}),
    lr2AcctOf:it=>it.acct,bdById:id=>id==='i'?sat:core,posView:()=>pv,rxStepOf:()=>.01,
    hf5Risk:()=>null,pvMoney:(_,v)=>String(v),escHtml:String,rxQ:String,td3Num:String,fmt0:String,fmt2:String,
    setTimeout:noop,re1StopMark:noop,lr5CaptureFx:noop,re1CostsOn:()=>false,thaiToday:()=>'2026-12-26',
    posThaiToday:()=>'2026-12-26',render:noop,bdRender:noop,bdDrawerRender:noop,todayRefresh:noop,
    re1Cache:{},console};
  return x;
}
if(require.main===module&&process.argv.includes('--browser')){
  // Browser test receives the same isolated inputs but uses actual form elements.
  process.stdout.write(`(()=>{const x=(${fixtures.toString()})();delete x.document;delete x.setTimeout;delete x.console;Object.assign(window,x,{coreEl:id=>document.getElementById(id),
    coreSheet:(kind,html)=>document.getElementById('mainWrap').innerHTML='<div class="ui-sheet-backdrop core-sheet"><div class="ui-sheet"><div class="ccSh" data-core-sheet="'+kind+'">'+html+'</div></div></div>',
    coreSheetClose:()=>{window.coreDlg=null},saveBook:()=>window.writes++});})();\n`+source);
}else{
  function setup(){const e=fixtures();vm.runInNewContext(source,e);return e}
  function blocked(e,save,err='csErr',button='csSave'){
    const before=JSON.stringify([e.main,e.fam,e.idea,e.card]);
    e[save]();
    assert.equal(e.writes,0,save);assert.equal(e.logs,0);
    assert.equal(JSON.stringify([e.main,e.fam,e.idea,e.card]),before,save);
    assert.match(e.coreEl(err).textContent,/Reopen/,save);
    assert(e.coreEl(button).disabled,save);
  }
  for(const change of [e=>e.trade.qty=.1,e=>e.trade.qty=.6,e=>e.trade.status='closed',e=>e.trade.sl=101,
    e=>e.trade.entry=105,e=>e.sat.acct='fam',e=>e.main.trades.shift(),e=>e.idea.accts.main.trade_id='replacement',
    e=>e.idea.tp1x={tid:'t',qty:.2},e=>e.rxStepOf=()=>1]){
    const e=setup();e.rxExit50Open('i');assert(!e.controls.csSave.disabled);change(e);blocked(e,'rxExit50Save');
  }
  const e=setup();e.rxExit50Open('i');e.fam.trades[0].qty=7;
  e.main.trades[0]={...e.trade};e.rxExit50Save();e.rxExit50Save();
  assert.equal(e.writes,1);assert.equal(e.logs,1);assert.equal(e.main.trades[0].qty,.2);
  assert.equal(e.main.trades[0].sl,100);assert.equal(e.fam.trades[0].qty,7);
  for(const q of [0,-1,NaN,Infinity,.4,.5]){
    const x=setup();assert.equal(x.cpPartialLeg(x.trade,'main',q,120,'2026-12-26'),null);
    assert.equal(x.main.trades.length,2);assert.equal(x.trade.posGroup,undefined);
  }
  const both=setup();both.idea.accts.fam={trade_id:'t'};
  assert.equal(both.re1SatStopRows(both.idea).length,2);
  both.re1SatStopApply(both.idea,'fam',99,false);
  assert.equal(both.trade.sl,90);assert.equal(both.fam.trades[0].sl,99);
  for(const price of [0,-1,NaN,Infinity]){
    const x=setup();assert.equal(x.cpPartialLeg(x.trade,'main',.2,price,'2026-12-26'),null);
    assert.equal(x.trade.qty,.4);assert.equal(x.main.trades.length,2);
  }
  const a=setup();assert.equal(a.cpPartialLeg(a.trade,'fam',.2,120,'2026-12-26'),null);
  for(const change of [x=>x.stock.qty=20,x=>x.stock.sl=95,x=>x.card.trade_id='new',x=>x.state.reached=false,
    x=>x.state.next.px=125,x=>x.state.next=null,x=>x.card.acct='fam',x=>x.card.mt1={sales:[{qty:10}]}]){
    const x=setup();x.mt1Open('c');change(x);blocked(x,'mt1Save');
  }
  const m=setup();m.mt1Open('c');m.mt1Save();m.mt1Save();assert.equal(m.writes,1);assert.equal(m.stock.qty,20);
  const stop=setup();stop.state.part=0;stop.mt1Open('c');stop.stock.sl=110;blocked(stop,'mt1Save');
  const sat=setup();sat.re1SatStopOpen('i');sat.trade.sl=110;blocked(sat,'re1SatStopSave');
  for(const strategy of ['L','W']){
    const x=setup();x.card.strategy=strategy;x.coreStopOpen('c');x.stock.sl=110;blocked(x,'coreStopSave');
    if(strategy==='W')blocked(x,'lfStopSave');
  }
  const add=setup();add.coreBuyAddOpen('c');add.stock.qty=25;blocked(add,'coreBuyAddSave','caErr','caSave');
  const buy=setup();buy.card.status='plan';buy.card.trade_id=null;buy.coreBuy1Open('c');buy.card.plan.stop=80;blocked(buy,'coreBuy1Save','cbErr','cbSave');
  for(const change of [x=>x.trade.status='cancelled',x=>x.trade.status='open',x=>x.idea.accts.main.trade_id='new']){
    const x=setup();x.trade.status='plan';x.cl2FillOpen('i','main',x.trade);change(x);blocked(x,'cl2FillSave');
  }
  for(const change of [x=>x.trade.qty=.1,x=>x.trade.exitNote='new note']){
    const edit=setup();edit.teCtx={id:'t',acct:'main',revision:JSON.stringify(edit.actionTrade(edit.trade))};
    change(edit);blocked(edit,'saveTradeEdit','teErr','teSaveBtn');
  }
  for(const [start,status,expected] of [['openCancelModal','plan','cancelled'],['delTrade','plan',undefined],['restoreCancelled','cancelled','plan']]){
    for(const mode of ['changed','filled','normal']){
      const x=setup();x.trade.status=status;x[start]('t','main');
      x.coreEl('cancelNote').value='test';
      const replacement={...x.trade};
      if(mode==='changed')replacement.qty=.7;
      if(mode==='filled')replacement.status='open';
      x.main.trades[0]=replacement;
      const save=start==='openCancelModal'?x.confirmCancel:x.cl2AskYes;
      save();save();
      assert.equal(x.writes,mode==='normal'?1:0,start+mode);
      assert.equal(x.main.trades.find(t=>t.id==='t')?.status,mode==='normal'?expected:mode==='filled'?'open':status);
      assert.equal(x.fam.trades[0].status,'open');
    }
  }
  const linked=setup();linked.coreCardOfTrade=()=>linked.card;linked.delTrade('t','main');
  linked.trade.qty=.1;linked.coreLinkGo();assert.equal(linked.writes,0);assert.equal(linked.main.trades.length,2);
  const f=setup();f.idea.accts.fam={trade_id:'t'};f.sat.acct='fam';f.saveBook=a=>{assert.equal(a,'fam');f.writes++};
  f.re1SatStopOpen('i');f.coreEl('csStop').value='95';f.re1SatStopSave();
  assert.equal(f.writes,1);assert.equal(f.trade.sl,90);assert.equal(f.fam.trades[0].sl,95);
  f.re1SatStopOpen('i');f.sat.acct='main';f.coreEl('csStop').value='98';f.re1SatStopSave();assert.equal(f.writes,1);
  for(const short of [false,true]){
    for(const exit of [false,true]){
      const x=setup();if(short){x.trade.bias='Short';x.trade.sl=110;x.pv.dir='short';x.pv.price=80;x.satV2Tps=()=>({tp1:85,tp2:70})}
      const leg={...x.trade,id:'leg',sl:short?92:108};
      x.satV3PyrOpenTrades=()=>[{accId:'main',trade:leg}];
      x.re1StopMark=(t,n,c)=>{t.stopConfirmed=c};
      if(exit){x.rxExit50Open('i');x.rxExit50Save();x.rxStopDone('i')}
      else{x.re1SatStopOpen('i');x.coreEl('csStop').value=short?'105':'95';x.re1SatStopSave()}
      assert.equal(x.trade.sl,exit?100:short?105:95);assert.equal(leg.sl,short?92:108);
      assert.equal(leg.stopConfirmed,undefined);assert.equal(x.trade.qty,exit?.2:.4);
    }
    for(const price of [null,short?115:105,110]){
      const x=setup();x.idea.lastPx={v:short?90:120};
      if(short){x.trade.sl=120;x.trade.bias='Short'}
      x.re1SatStopOpen('i');x.coreEl('csStop').value='110';x.idea.lastPx.v=price;
      x.re1SatStopSave();assert.equal(x.writes,0);assert(x.coreEl('csSave').disabled);
    }
  }
  console.log('PASS cancel, delete, restore, account switch, tighter stops and updated quotes');
  console.log('PASS stale exit, scale-out, stop, fill, add-on and edit guards, repeated saves and account isolation');
}
