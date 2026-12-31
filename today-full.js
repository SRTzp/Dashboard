// Read-only Daily presentation. Preserve the original rows and account-guarded actions.
(() => {
'use strict';
const ports={comp:'Core',mom:'Momentum Stock',sat:'Momentum Lev'};
const labels={stop:'ถึง SL',near:'ใกล้ SL',fill:'รอ Fill',entry:'ถึง Entry',review:'ตรวจสอบ',normal:''};
const order=Object.keys(labels);
const mobile=matchMedia('(max-width:759px)');
let model,current,owner,filter='',expanded=false,extra=new Set(),manage=false;
let signature='',revision=0;
// Only remember explicit selections in this tab. Never retain order terms.
const focusKey='dash.today.focus.v1';
function rememberFocus(row){
  try{
    if(!row){sessionStorage.removeItem(focusKey);return}
    sessionStorage.setItem(focusKey,JSON.stringify({owner,day:thaiToday(),book:row.book,kind:row.kind,plan:row.planId,symbol:row.symbol}));
  }catch{}
}
function recalledFocus(rows){
  try{
    const saved=JSON.parse(sessionStorage.getItem(focusKey));
    if(!saved||!owner||saved.owner!==owner||saved.day!==thaiToday())return;
    return rows.find(r=>r.book===saved.book&&r.kind===saved.kind&&r.planId===saved.plan&&r.symbol===saved.symbol);
  }catch{}
}
function clear(){
  if(owner)rememberFocus(null);
  signature='';
  model=current=owner=null;filter='';manage=false;extra.clear();expanded=false;
}
function prepare(m){
  if(owner!==uid){
    clear(); owner=uid;
    try{expanded=localStorage.getItem('dash.fullToday.expand')==='1'}catch{}
  }
  model=m;
  try{
    const urgent=new Set([...m.actions,...m.pins].map(x=>x.key));
    const next=JSON.stringify((m.portfolio||m.items).filter(x=>x.it&&x.sec!=='ideas').map(x=>describe(x,urgent.has(x.key))));
    if(signature!==next){signature=next;revision++}
  }catch{revision++}
}
const positive=v=>Number.isFinite(+v)&&+v>0?+v:null;
function describe(x,urgent){
  const it=x.it,ref=it.ref||{},sat=it.kind==='sat',account=lr2AcctOf(it);
  const tradeId=sat?ref.accts?.[account]?.trade_id:ref.trade_id;
  const trade=tradeId?getBookSafe(account)?.trades?.find(t=>t.id===tradeId):null;
  const hold=x.sec==='hold',stage=hold?'holding':bdSetup(it)?'setup':'ready';
  const a=td6cAct(x),pv=x._vs2Pv||{},legs=pv.legs||[];
  const leg=it.levels?.[it.firstPlaced]||legs.find(l=>!l.out&&!l.done)||ref.ladder?.levels?.find(l=>l.status==='wait');
  const entry=positive(hold?pv.avgEntry||trade?.entry:leg?.px||it.entry||ref.plan?.entry);
  const sl=positive(pv.stop||it.sl||(hold?trade?.sl:ref.ladder?.sl||ref.plan?.stop));
  const sold=sat?0:legs.reduce((s,l)=>s+(l.out&&l.done?+l.qty||0:0),0);
  const readyOrder=!sat&&stage==='ready'&&it.status==='plan'&&!a.blocked&&!it.blocked&&!x.coverage;
  const qty=positive(hold?(pv.heldQty!=null?pv.heldQty-sold:trade?.qty):leg?.qty||it.qty||(readyOrder?wl1LevelQty(ref,0):null));
  const quote=sat?null:it.displayQuote===undefined?dashboardQuote(ref):it.displayQuote;
  const stamp=sat?pv.priceAt:quote?.date;
  const last=sat?(stamp&&Date.parse(stamp)<=Date.now()?positive(pv.price):null):quote?.value;
  const market=ref.market||coreMarketOf(ref.ticker||it.sym);
  const recent=!!last&&(sat?pv.stale===false:!quote.stale);
  const short=pv.dir==='short'||ref.bias==='Short';
  const target=positive(legs.find(l=>l.out&&!l.done)?.px);
  const at=hold?ref.lots?.[0]?.date||trade?.date:x.sec==='ord'?ref.ln4?.placedAt:null;
  const time=at?(String(at).includes('T')?ex2Hm(at):String(at).slice(0,10)):'';
  let status='normal';
  if(x.coverage==='ตรวจสอบ Sync')status='review';
  else if(x.sec==='ord'||a.k==='fill')status='fill';
  else if(recent&&hold&&sl&&(short?last>=sl:last<=sl))status='stop';
  else if(recent&&a.k==='stop-near')status='near';
  else if(recent&&!sat&&!a.blocked&&stage==='ready'&&entry&&ex2Reached(it)&&
          (x.port==='comp'?last<=entry:last>=entry))status='entry';
  else if(urgent)status='review';
  const asOf=quote?.label||(sat&&last?'Manual · '+hf5When(stamp)+(recent?'':' · Stale'):'ไม่มีวันยืนยันราคา');
  // Use the board's threshold for the displayed leg. This is presentation only.
  const closeToEntry=!!(recent&&stage==='ready'&&it.status==='plan'&&entry&&!a.blocked&&!it.blocked&&
    !x.coverage&&a.k==='place'&&nearEntry((entry-last)/last*100));
  const researchKey=sat?'':(market==='TH'||/\.BK$/i.test(x.sym)?'TH:':'US:')+String(x.sym).toUpperCase().replace(/\.BK$/,'');
  const asset=sat?levLive.assetKey(ref.asset):null;
  const zone=asset&&stage==='setup'&&ref.sx1_zone?levLive.zoneBounds(ref):null;
  const focusPrice=asset?()=>{
    const q=levLive.display(asset);
    if(!q||(!q.fresh&&last&&Date.parse(stamp)>q.at))return {last:recent?last:null,reference:!recent&&last?last:null,asOf};
    const when=new Date(q.at).toLocaleString('en-GB',{timeZone:'Asia/Bangkok',day:'2-digit',month:'short',hour:'2-digit',minute:'2-digit'});
    return {last:q.fresh?q.price:null,reference:q.fresh?null:q.price,
      asOf:q.source+' · '+when+' ICT'+(q.fresh?'':' · Stale')};
  }:null;
  return {htf:!!(it.sx1b&&levHtf(it)),asset,zone,focusPrice,researchKey,readyOrder,closeToEntry,planId:it.id,book:account,kind:it.kind,planStatus:it.status,blocked:!!a.blocked,coverage:x.coverage,
    id:JSON.stringify([account,it.kind,it.id,x.key]),symbol:x.sym,account:lr2AcctWord([account]),strategy:ports[x.port],
    stage,status,entry,sl,qty,target,time,short,currency:sat||market==='US'?'$':'฿',last:recent?last:null,reference:!recent&&last?last:null,
    size:!sat&&entry&&qty?entry*qty:null,asOf:x.coverage==='ตรวจสอบ Sync'?[x.detail,asOf].filter(Boolean).join(' · '):asOf,
    detail:x.coverage||(!recent&&last?'ตรวจราคา':labels[status]),key:x.key};
}
function button(title,fn,cls=''){
  const el=document.createElement('button');el.type='button';el.textContent=title;el.className=cls;
  el.addEventListener('click',e=>{e.stopPropagation();fn()});
  return el;
}
// Allocate whole ticker lanes using the unfiltered plan counts. Filters, quotes
// and selection do not participate in sizing. Each portfolio shares one row.
function sizeMatrix(matrix,perCell){
  const counts=[...matrix.querySelectorAll('.portblock')].map(block=>{
    const row=perCell.filter(c=>block.contains(c.slot)).map(c=>c.items.length);
    block.classList.toggle('ftVacant',!row.some(Boolean));
    return row;
  });
  if(!counts.length||counts.some(row=>row.length!==3))return;
  const peak=[0,1,2].map(i=>Math.max(...counts.map(row=>row[i])));
  let previous;
  function fit(){
    const width=matrix.clientWidth,phone=mobile.matches;
    const label=phone?Math.max(72,Math.min(82,Math.floor(width*.21))):innerWidth<=1050?85:105;
    const key=[width,label,phone].join('/');
    if(!width||previous===key)return;
    previous=key;
    const room=width-label,step=phone?69:103;
    const minimum=peak.map((n,i)=>n?(phone?68:106):(phone?[43,55,49]:[72,88,82])[i]);
    const spare=room-minimum.reduce((a,b)=>a+b,0);
    if(spare<0||!peak.some(Boolean)){
      matrix.style.removeProperty('--ft-columns');
      return;
    }
    const budget=Math.floor(spare/step);
    const cap=peak.map(n=>Math.max(0,Math.min(n-1,phone?1:budget)));
    let best=Infinity,lanes;
    for(let a=0;a<=cap[0];a++)for(let b=0;b<=Math.min(cap[1],budget-a);b++)
      for(let c=0;c<=Math.min(cap[2],budget-a-b);c++){
        const trial=[a+1,b+1,c+1];
        const lines=counts.reduce((sum,row)=>sum+Math.max(...row.map((n,i)=>Math.ceil(n/trial[i]))),0);
        // Prefer fewer extra lanes when another column cannot shorten the table.
        const score=lines*(budget+1)+a+b+c;
        if(score<best){best=score;lanes=trial}
      }
    // Fractional tracks can shrink immediately while the next layout is pending.
    const remaining=spare-(lanes[0]+lanes[1]+lanes[2]-3)*step;
    const units=lanes.reduce((sum,n,i)=>sum+(peak[i]?n:0),0);
    const tracks=minimum.map((px,i)=>{
      const weight=px+(lanes[i]-1)*step+remaining*lanes[i]/units;
      return peak[i]?'minmax(0,'+weight+'fr)':px+'px';
    });
    matrix.style.setProperty('--ft-columns',label+'px '+tracks.join(' '));
  }
  fit();
  // A width change can change grid height. Write outside observer delivery.
  matrix._fitColumns=fit;
  const observer=new ResizeObserver(()=>{
    if(matrix.isConnected)setTimeout(fit,0);
  });
  observer.observe(matrix);
}
function render(daily){
  const board=daily.querySelector('.portview'),matrix=board?.querySelector('.matrix');
  if(!matrix||!model||!window.renderTodayFocus)return;
  const source=(model.portfolio||model.items).filter(x=>x.it&&x.sec!=='ideas');
  const urgent=new Set([...model.actions,...model.pins].map(x=>x.key));
  const nodes=[...matrix.querySelectorAll('[data-td6b-it]')];
  const rows=source.map(x=>{
    const row=describe(x,urgent.has(x.key));
    row.el=nodes.find(n=>n.dataset.td6bIt===x.key&&(!n.dataset.todayOwner||n.dataset.todayOwner===lr2AcctOf(x.it)));
    return row;
  });
  if(rows.some(r=>!r.el)||new Set(rows.map(r=>r.el)).size!==nodes.length)return;
  const zone=document.createElement('div'),focus=document.createElement('aside'),bar=document.createElement('div');
  zone.className='ftZone';zone.dataset.todayFocusScope='';
  focus.dataset.fullFocus='';bar.className='ftBar';
  board.before(bar,zone);zone.append(board,focus);
  const perCell=[...matrix.querySelectorAll('.slot')].map(slot=>({
    slot,items:rows.filter(r=>slot.contains(r.el)),more:document.createElement('div')
  }));
  const local={daily,board,zone,rows,bar,focus,perCell};
  daily._full=local;
  for(const row of rows){
    const chip=button('',()=>select(local,row),'ftPick');
    chip.dataset.fullPick='';chip.dataset.level=row.status;
    chip.setAttribute('aria-label',[row.symbol,row.account,row.detail].filter(Boolean).join(' · '));
    for(const [tag,txt] of [['b',row.symbol],['span',row.account],['small',row.detail]]){
      if(!txt)continue;
      const el=document.createElement(tag);el.textContent=txt;
      if(tag==='span'){row.nativeTag=row.el.querySelector('.today-account');row.chipTag=el;}
      chip.append(el);
    }
    row.chip=chip;
    row.el.prepend(chip);
    row.action=actionFor(row);
    row.native=['tabindex','role','onclick'].map(k=>[k,row.el.getAttribute(k)]);
  }
  for(const c of perCell){c.more.className='ftMore';c.slot.append(c.more)}
  update(local);
  sizeMatrix(matrix,perCell);
}
function select(local,row){
  current=row.id;rememberFocus(row);
  drawFocus(local);
  if(!mobile.matches)local.focus.querySelector('.tfCard')?.focus({preventScroll:true});
}
function drawFocus(local){
  const {rows,focus,shown,queue}=local;
  const selected=shown.find(r=>r.id===current)||recalledFocus(shown)||queue[0]||(!mobile.matches&&shown[0]);
  for(const r of rows)r.chip.setAttribute('aria-pressed',String(r===selected));
  if(!selected||manage){focus.replaceChildren();local.zone.classList.add('ftNoFocus');return}
  local.zone.classList.remove('ftNoFocus');
  current=selected.id;
  renderTodayFocus(focus,{rows:shown,queue,selected,phone:mobile.matches,
    onSelect:r=>select(local,r),onOpen:r=>route(r,false),onAction:r=>route(r,true)});
  window.dailyResearch?.focus(focus,selected);
}
function primary(r){
  return r.el.querySelector('.state [data-td6b-act]');
}
function actionFor(r){
  const button=primary(r);
  const native=button?.dataset.re2Btn;
  const review={label:'Review Plan',mode:'detail'};
  if(r.coverage)return review;
  if(r.htf)return {label:'Entry',mode:'entry'};
  if(r.status==='stop')return {label:'Review Exit',mode:button?.dataset.verify?'native':'detail'};
  if(r.status==='near')return {label:'Review Stop',mode:button?.dataset.verify?'native':'detail'};
  if(r.status==='fill')return native==='fill'?{label:'Record Fill',mode:'native'}:review;
  if(r.stage==='holding')return {label:'Manage Position',mode:'detail'};
  if(r.blocked)return button?.hasAttribute('data-focus-ready')?{label:'ดูเหตุผล',mode:'native'}:review;
  if(native==='place')return {label:button.dataset.verify?'Verify Price':'Place Order',mode:'native'};
  if(r.stage==='setup'||native==='edit'||native==='complete')return {label:'Edit Plan',mode:'edit'};
  return review;
}
// Reconciliation rows have no Plan Board item. Read the original card in
// its own account, without switching books or offering a second fill.
function reviewUnlinked(row){
  const card=coreCardsList.find(c=>c.id===row.planId&&c.acct===row.book&&c.ticker===row.symbol);
  if(!card||card.archived||bdMissed(card.id)||!['open','plan'].includes(card.status)||
     (card.status==='open')!==(row.stage==='holding')||!getBookSafe(row.book))return false;
  const currency=card.market==='TH'||/\.BK$/i.test(card.ticker)?'฿':'$';
  const num=n=>positive(n)?Number(n).toLocaleString('en-US',{maximumFractionDigits:4}):'—';
  const cash=n=>positive(n)?currency+Number(n).toLocaleString('en-US',{minimumFractionDigits:2,maximumFractionDigits:2}):'—';
  const lots=Array.isArray(card.lots)?card.lots.filter(Boolean):[];
  const lines=lots.map(l=>'<p>'+escHtml(String(l.date||'—'))+' · Fill '+cash(l.px)+' · Qty '+num(l.qty)+
    ' · Size '+cash(positive(l.px)*positive(l.qty))+'</p>').join('');
  const status=card.status==='open'?'ยังยืนยันสถานะกับ Portfolio ไม่ได้ กรุณาเทียบกับ Broker ก่อนทำรายการ':'ยังยืนยันแผนกับ Portfolio ไม่ได้';
  coreSheet('link-review','<h3>Review Plan · '+escHtml(card.ticker)+'</h3><div class="ccSub">'+
    escHtml(row.account)+' · ข้อมูลจากแผนเดิม</div><p>'+status+'</p>'+
    (lines||'<p>ไม่พบประวัติ Fill ในแผน</p>')+
    '<p>Entry '+cash(card.plan?.entry)+' · SL '+cash(card.stop||card.ladder?.sl||card.plan?.stop)+'</p>'+
    '<div class="ccFoot"><button type="button" class="ccBtn" onclick="coreSheetClose()">ปิด</button></div>');
  return true;
}
function route(row,action){
  const stale=()=>re1Toast('รายการเปลี่ยนแล้ว กรุณาตรวจอีกครั้ง');
  const valid=()=>{
    const it=bdById(row.planId);
    return it&&it.kind===row.kind&&lr2AcctOf(it)===row.book&&it.status===row.planStatus&&it.sym===row.symbol;
  };
  if(owner===uid&&row.el.isConnected&&row.kind==='core'&&row.coverage&&!bdById(row.planId)){
    if(reviewUnlinked(row))return;
  }
  if(owner!==uid||!row.el.isConnected||!valid()){todayRefresh(true);return stale()}
  const original=primary(row);
  if(acctActive!==row.book)acctSwitch(row.book);
  if(acctActive!==row.book)return;
  todayRefresh(true);
  const local=document.querySelector('#tabToday .dailyDE')?._full;
  const fresh=local?.rows.find(r=>r.id===row.id);
  if(!fresh||!valid()||owner!==uid)return stale();
  if(!action)return fresh.htf?sx2Open(row.planId):bdOpen(row.planId);
  if(fresh.status!==row.status||fresh.action.mode!==row.action.mode||
     fresh.action.label!==row.action.label||fresh.entry!==row.entry||fresh.sl!==row.sl||
     fresh.qty!==row.qty||fresh.blocked!==row.blocked)return stale();
  if(fresh.action.mode==='entry')return focusOrder(row.planId);
  if(fresh.action.mode==='native'){
    const button=primary(fresh);
    if(!button||button.disabled||!original||button.dataset.verify!==original.dataset.verify||
       button.getAttribute('onclick')!==original.getAttribute('onclick'))return stale();
    return button.click();
  }
  if(fresh.action.mode==='edit')return bdById(row.planId).sx1b?sx2Edit(row.planId):bdEditLv(row.planId);
  bdOpen(row.planId);
}
function update(local){
  const {zone,rows,bar,perCell}=local;
  const all=rows.filter(r=>r.status!=='normal').sort((a,b)=>order.indexOf(a.status)-order.indexOf(b.status));
  const accepts=r=>!filter||(filter==='urgent'?r.status!=='normal':r.status===filter);
  if(!rows.some(accepts))filter='';
  local.shown=rows.filter(accepts);local.queue=all.filter(accepts);
  bar.replaceChildren();
  const add=(key,title,n)=>{
    const b=button(title+' '+n,()=>{filter=filter===key?'':key;current=null;rememberFocus(null);manage=false;update(local)},'ftFilter');
    b.dataset.level=key;b.setAttribute('aria-pressed',String(filter===key));bar.append(b);
  };
  if(rows.length){
    add('','ทั้งหมด',rows.length);
    if(all.length)add('urgent','Do Now',all.length);
    for(const k of order.slice(0,-1)){
      const n=all.filter(r=>r.status===k).length;if(n)add(k,labels[k],n);
    }
  }
  zone.classList.toggle('ftActive',!manage);
  for(const r of rows){
    r.nativeTag?.classList.toggle("today-account",manage);r.chipTag?.classList.toggle("today-account",!manage);
    r.el.classList.toggle('ftAway',!manage&&!accepts(r));
    for(const [key,val] of r.native)if(val!=null){if(manage)r.el.setAttribute(key,val);else r.el.removeAttribute(key)}
  }
  let canExpand=false;
  perCell.forEach(({slot,items,more},index)=>{
    const pool=items.filter(accepts),limit=Math.max(3,pool.filter(r=>r.status!=='normal').length);
    const full=expanded||extra.has(index);
    more.replaceChildren();
    if(!manage&&mobile.matches&&pool.length>limit){
      canExpand=true;
      if(!full)pool.filter(r=>r.status==='normal').slice(limit-pool.filter(r=>r.status!=='normal').length).forEach(r=>r.el.classList.add('ftAway'));
      if(!expanded)more.append(button(full?'ย่อ':'+'+(pool.length-limit)+' more',()=>{
        if(full)extra.delete(index);else extra.add(index);update(local);
      }));
    }
    slot.classList.toggle('ftEmpty',!pool.length&&!!items.length);
  });
  if(canExpand)bar.append(button(expanded?'Collapse All':'Expand All',()=>{
    expanded=!expanded;extra.clear();try{localStorage.setItem('dash.fullToday.expand',expanded?'1':'0')}catch{}
    update(local);
  }));
  if(rows.length)bar.append(button(manage?'กลับ Matrix':'จัดการแผน',()=>{
    manage=!manage;filter='';update(local);
    if(manage){
      const el=rows.find(r=>r.id===current)?.el;
      el?.closest('.portblock')?.classList.add('open');
      el?.scrollIntoView({block:'center'});
    }
  },'ftManage'));
  drawFocus(local);
}
function market(daily){
  const research=window.dailyResearch;
  if(research){
    research.refresh();
    research.morning(daily);
    const local=daily._full;
    if(local)research.focus(local.focus,local.rows.find(r=>r.id===current));
  }
  if(!window.renderTodayMarket)return;
  let el=daily.querySelector('[data-full-market]');
  if(!el){el=document.createElement('div');el.dataset.fullMarket='';daily.append(el)}
  renderTodayMarket(el);
  window.todayChanges?.paintHighlights?.();
}
function mount(host){
  const daily=host.querySelector('.dailyDE');if(!daily)return;
  try{render(daily)}catch(err){daily.querySelector('.ftZone')?.classList.remove('ftActive');console.warn('Today matrix',err)}
  try{market(daily)}catch(err){console.warn('Today market',err)}
}
function refresh(host){
  const daily=host.querySelector('.dailyDE');
  if(daily)try{market(daily)}catch(err){console.warn('Today market',err)}
}
window.addEventListener('resize',()=>document.querySelector('#tabToday .ftActive .matrix')?._fitColumns?.());
mobile.addEventListener('change',()=>{const l=document.querySelector('#tabToday .dailyDE')?._full;if(l)update(l)});
window.fullToday={get revision(){return revision},prepare,mount,refresh,clear};
})();
