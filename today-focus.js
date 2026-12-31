// Daily portfolio inspection only. No writes to orders or account state.
(function () {
  'use strict';
  const selectors = new WeakMap();
  const statuses = { stop:'ถึง SL', near:'ใกล้ SL', fill:'รอ Fill', entry:'ถึง Entry', normal:'ติดตาม', review:'ตรวจสอบ' };
  const stages = { setup:'Setup', ready:'เตรียมเข้า', holding:'Holding' };
  const esc = value => String(value ?? '').replace(/[&<>"']/g, c => ({
    '&':'&amp;', '<':'&lt;', '>':'&gt;', '"':'&quot;', "'":'&#39;'
  })[c]);
  const valid = x => Number.isFinite(x) && x > 0;
  const fmt = (x, digits=2) => Number.isFinite(x)
    ? x.toLocaleString('en-US', {minimumFractionDigits:digits, maximumFractionDigits:Math.max(digits, 4)}) : '—';

  // Navigation depends on row identity (not ticker), independently of the selected symbol.
  function navigation(rows, queue, row) {
    const list = queue.length ? queue : rows;
    const at = list.findIndex(item => item.id === row.id);
    function step(delta) {
      if (!list.length) return null;
      const start = at < 0 && delta < 0 ? 0 : at;
      return list[(start + delta + list.length) % list.length];
    }
    return {list, at, step, canStep:list.length > 1 || at < 0};
  }

  function styles() {
    if (document.getElementById('todayFocusStyle')) return;
    const style = document.createElement('style');
    style.id = 'todayFocusStyle';
    style.textContent = `
    .tfCard{font:13px/1.4 -apple-system,BlinkMacSystemFont,"Thonburi",sans-serif;color:#182d46;background:white;overflow:hidden;
      font-variant-numeric:tabular-nums;border:1px solid #d3e1ef;border-radius:15px;box-shadow:0 3px 14px #1c3a6110;min-width:0}
    .tfCard *{box-sizing:border-box;min-width:0}
    .tfCard button{cursor:pointer;box-shadow:none;min-height:0;margin:0;padding:0;background:none;border:0;color:#195aa7;
      font:inherit;font-weight:650;letter-spacing:normal;-webkit-tap-highlight-color:transparent}
    .tfCard button:focus-visible{outline:2px solid #2062bd;outline-offset:-2px}
    .tfCard button:hover{background:#e9f3ff}
    .tfCard button:disabled{color:#9ba7b7;cursor:default}
    .tfCard .tfHead,.tfCard .tfPair{display:flex;gap:6px;align-items:center;justify-content:space-between}
    .tfCard .tfHead{background:#edf5ff;padding:0 10px;color:#1b5699;font-weight:650}
    .tfCard .tfNav{display:flex;align-items:center;gap:1px;font-size:12px;white-space:nowrap}
    .tfCard .tfNav button{width:40px;height:40px;font-size:22px;line-height:1;border-radius:8px}
    .tfCard .tfTag{color:#245ca3;background:#ebf3ff}
    .tfCard .tfTag[data-level=review]{color:#765126;background:#fff4df}
    .tfCard .tfTag{padding:4px 7px;border-radius:7px;font-size:12px;font-weight:650;white-space:nowrap}
    .tfCard [data-level=near].tfTag,.tfCard [data-level=stop].tfTag{color:#ab3326;background:#ffece6}
    .tfCard [data-level=fill].tfTag{color:#875000;background:#fff1d6}
    .tfCard .tfTrack{display:flex;transform:translateX(-100%)}
    .tfCard .tfPage{flex:0 0 100%;width:100%;padding:13px;overflow-wrap:anywhere}
    .tfCard .tfSymbol{font-size:18px;text-align:left;overflow-wrap:anywhere;border-radius:5px}
    .tfCard .tfDim{color:#536983;font-size:12px}
    .tfCard .tfQuote{display:flex;align-items:baseline;gap:6px;flex-wrap:wrap;margin-top:7px}
    .tfCard .tfQuote b{font-size:18px}
    .tfCard .tfPage{--level:#536983;--dot:8px;--tick:10px;--line:2px}
    .tfCard .tfPage[data-emphasis=stop]{--level:#b3382e}
    .tfCard .tfPage[data-emphasis=entry]{--level:#1666ce}
    .tfCard .tfPage:not([data-emphasis=quiet]){--dot:12px;--tick:14px;--line:3px}
    .tfCard .tfPage:not([data-emphasis=quiet]) .tfQuote span{font-weight:650;color:var(--level)}
    .tfCard .tfRail{position:relative;height:6px;margin:14px 4px 12px}
    .tfCard .tfRail:before,.tfCard .tfRail em,.tfCard .tfRail i{position:absolute;top:50%;transform:translateY(-50%);border-radius:9px}
    .tfCard .tfRail:before{content:"";left:0;right:0;height:var(--line);background:#d7e4f1}
    .tfCard .tfRail em{height:5px;background:var(--level)}
    .tfCard .tfRail i{height:var(--tick);width:var(--line);transform:translate(-50%,-50%)}
    .tfCard .tfRail .tfNow{height:var(--dot);width:var(--dot);background:var(--level);box-shadow:0 0 0 2px white}
    .tfCard .tfRail .tfStale{height:10px;width:10px;border:2px solid #808b99;background:white;box-shadow:0 0 0 2px white}
    .tfCard .tfRail:empty{visibility:hidden}
    .tfCard .tfLevels,.tfCard .tfStats{display:flex;justify-content:space-between;gap:6px;flex-wrap:wrap}
    .tfCard .tfLevels{font-size:12px;font-weight:600;margin:0 4px;justify-content:flex-start}
    .tfCard .tfLevels span{flex:none;max-width:100%;overflow-wrap:anywhere}
    .tfCard .tfStats{padding-top:10px;margin-top:10px;border-top:1px solid #e2eaf4}
    #tabToday .tfCard button.tfAction{display:block;width:100%;margin-top:8px;min-height:44px;border-radius:10px;background:#145798;color:white;font-size:14px}
    #tabToday .tfCard button.tfAction:hover{background:#104575}
    .tfCard .tfStats b{display:block;font-size:14px}
    @media(max-width:759px){
      html body:has(#tabBtnToday.on):has(.ftZone.ftActive .tfPhone .tfAction) #scrollTopBtn.show{bottom:calc(310px + env(safe-area-inset-bottom,0px))}
    }
    .tfCard.tfPhone{touch-action:pan-y pinch-zoom;user-select:none;-webkit-user-select:none;box-shadow:0 -4px 14px #112c4912}
    .tfCard.tfPhone .tfPage{padding:6px 11px 9px}
    .tfCard.tfPhone .tfSymbol,.tfCard.tfPhone .tfQuote b{font-size:15px}
    .tfCard.tfPhone .tfNav button{width:44px;height:44px}
    .tfCard.tfPhone .tfStats{margin-top:6px;padding-top:4px}
    .tfCard.tfPhone .tfStats b{font-size:13px}
    .tfCard.tfPhone .tfRail{margin:10px 4px 8px}
    .tfCard.tfPhone .tfQuote{margin-top:2px}
    .tfCard.tfPhone .tfDim,.tfCard.tfPhone .tfLevels{font-size:11px}
    `;
    document.head.appendChild(style);
  }

  function emphasis(row){
    if(!valid(row.last))return 'quiet';
    if(row.stage==='holding'&&valid(row.sl)&&['near','stop'].includes(row.status))return 'stop';
    if(row.stage==='ready'&&valid(row.entry)&&!row.blocked&&(row.closeToEntry||row.status==='entry'))return 'entry';
    return 'quiet';
  }
  function visual(row) {
    const {sl, entry, last, target, stage} = row;
    const tone=emphasis(row);
    const levels = [['SL', sl, tone==='stop'?'var(--level)':'#536983'],
      [stage==='holding'?'Fill':'Entry', entry, tone==='entry'?'var(--level)':'#435a77']];
    if(row.zone&&valid(row.zone.lo)&&valid(row.zone.hi)){
      levels.length=0;
      levels.push(['Zone',row.zone.lo,'#1666ce']);
      if(row.zone.hi!==row.zone.lo)levels.push(['Zone',row.zone.hi,'#1666ce']);
    }else if (valid(target)) levels.push(['Target',target,'#00755f']);
    // Prices increase left to right, even if the stop has moved above cost.
    levels.sort((a,b)=>(valid(a[1])?a[1]:Infinity)-(valid(b[1])?b[1]:Infinity));
    // A reference affects only the scale and hollow marker, never the signal.
    const reference=!valid(last)&&valid(row.reference)?row.reference:null;
    const values = levels.map(l=>l[1]).concat(last,reference).filter(valid);
    const low = Math.min(...values), high = Math.max(...values);
    const position = v => high===low ? 50 : 3 + 94*(v-low)/(high-low);
    const mark = ([name,value,color]) => valid(value)
      ? '<i class="'+(name==='Now'?'tfNow':'')+'" style="background:'+color+';left:'+position(value)+'%"></i>' : '';
    const endpoint=tone==='stop'?sl:tone==='entry'?entry:null;
    let segment='';
    if(valid(endpoint)){
      const from=position(last),to=position(endpoint);
      segment='<em style="left:'+Math.min(from,to)+'%;width:'+Math.abs(from-to)+'%"></em>';
    }
    // Reserve the same space for every slide, including incomplete plans.
    const dot=reference?'<i class="tfStale" style="left:'+position(reference)+'%"></i>':mark(['Now',last,'var(--level)']);
    const marks=values.length>1?segment+levels.map(mark).join('')+dot:'';
    const rail='<div class="tfRail" aria-hidden="true">'+marks+'</div>';
    return rail+'<div class="tfLevels">'+levels.map(([name,value,color])=>
      '<span data-at="'+(valid(value)?position(value):100)+'" style="color:'+color+'">'+name+' '+(valid(value)?fmt(value):'—')+'</span>').join('')+'</div>';
  }
  // Centre captions on ticks, leaving space for neighbours at both edges.
  function alignLevels(card){
    for(const line of card.querySelectorAll('.tfLevels')){
      const labels=Array.from(line.children);
      const width=line.getBoundingClientRect().width;
      const sizes=labels.map(el=>el.getBoundingClientRect().width);
      const gap=parseFloat(getComputedStyle(line).columnGap)||0;
      const spare=width-sizes.reduce((a,b)=>a+b,0)-gap*(labels.length-1);
      let origin=0, shift=0;
      labels.forEach((el,i)=>{
        const ideal=width*Number(el.dataset.at)/100-sizes[i]/2;
        shift=Math.max(shift,Math.min(spare,ideal-origin));
        el.style.transform=shift?'translateX('+shift+'px)':'';
        origin+=sizes[i]+gap;
      });
    }
  }
  function detail(row) {
    const holding=row.stage==='holding';
    const cur=esc(row.currency), price=value=>valid(value)?cur+fmt(value):'—';
    const amount=Object.prototype.hasOwnProperty.call(row,'size')?price(row.size):
      valid(row.qty)&&valid(row.entry)?price(row.qty*row.entry):'—';
    const qty=valid(row.qty)?row.qty.toLocaleString('en-US',{maximumFractionDigits:12}):'—';
    let distance='';
    if (valid(row.last) && valid(row.sl) && holding) {
      const passed=(row.short?row.last>row.sl:row.last<row.sl);
      distance=(passed?'เลย SL ':'ห่าง SL ')+(Math.abs(row.last-row.sl)/row.last*100).toFixed(2)+'%';
    } else if (valid(row.last)&&valid(row.entry)) {
      distance=(row.last>row.entry?'เหนือ Entry ':'ห่าง Entry ')+(Math.abs(row.last-row.entry)/row.last*100).toFixed(2)+'%';
    }
    const ready=row.readyOrder&&valid(row.qty)&&valid(row.entry)&&valid(row.sl)&&row.entry!==row.sl;
    const context = [row.account,row.strategy,stages[row.stage],row.short?'Short':''].filter(Boolean).map(esc).join(' · ');
    const stat = (name,value)=>'<div><span class="tfDim">'+name+'</span><b>'+value+'</b></div>';
    const display=valid(row.last)?'● '+price(row.last):valid(row.reference)?'○ '+price(row.reference):'รอยืนยันราคา';
    return '<div class="tfPair"><button type="button" class="tfSymbol" aria-label="เปิดรายละเอียดแผน '+esc(row.symbol)+' '+esc(row.account)+'">'+esc(row.symbol)+' ↗</button>'+
      '<span class="tfTag" data-level="'+esc(row.status)+'">'+esc(statuses[row.status]||row.status)+'</span></div>'+
      '<div class="tfDim">'+context+'</div><div class="tfQuote"><b style="color:'+(valid(row.last)?'#1666ce':'#536983')+'">'+display+'</b><span>'+distance+'</span></div>'+
      (row.asOf?'<div class="tfDim">'+esc(row.asOf)+'</div>':'')+
      visual(row)+'<div class="tfStats">'+stat('Qty',qty)+stat('Size',amount)+
      (ready?stat('Risk',price(Math.abs(row.entry-row.sl)*row.qty)):stat(holding?'เวลาเข้า':row.status==='fill'?'เวลาส่งคำสั่ง':'เวลา',esc(row.time||'—')))+'</div>'+
      (row.action?'<button class="tfAction" type="button">'+esc(row.action.label)+' ›</button>':'');
  }

  function swipe(card,track,go) {
    let drag;
    const start=e=>{
      e.stopPropagation();
      if(e.touches.length!==1){reset();return;}
      const t=e.touches[0];
      drag={x:t.clientX,y:t.clientY,id:t.identifier,start:e.timeStamp};
    };
    function reset(){
      drag=null;
      track.style.transition='transform 140ms ease-out';
      track.style.transform='';
    }
    card.addEventListener('touchstart',start,{passive:true});
    card.addEventListener('touchmove',e=>{
      if(!drag)return;
      const t=e.touches[0];
      if(!t||t.identifier!==drag.id||e.touches.length!==1)return reset();
      const x=t.clientX-drag.x,y=t.clientY-drag.y;
      if(Math.abs(y)>8&&Math.abs(y)>=Math.abs(x))return reset();
      if(!e.cancelable||Math.abs(x)<Math.max(5,Math.abs(y)*1.3))return;
      e.preventDefault();
      track.style.transition='none';
      track.style.transform='translateX(calc(-100% + '+Math.max(-track.clientWidth,Math.min(x,track.clientWidth))+'px))';
    },{passive:false});
    card.addEventListener('touchend',e=>{
      if(!drag)return;
      const t=e.changedTouches[0],d=drag;
      if(!t||t.identifier!==d.id||e.touches.length)return reset();
      const x=t.clientX-d.x,y=t.clientY-d.y;
      if(Math.abs(x)<Math.max(20,Math.abs(y)*1.5)||(Math.abs(x)<45&&e.timeStamp-d.start>250))return reset();
      drag=null;
      if(e.cancelable)e.preventDefault();
      const step=x<0?1:-1;
      if(matchMedia('(prefers-reduced-motion: reduce)').matches)return go(step);
      track.style.transition='transform 125ms ease-out';
      track.style.transform='translateX('+(-100-step*100)+'%)';
      setTimeout(()=>{if(card.isConnected)go(step);},130);
    },{passive:false});
    card.addEventListener('touchcancel',reset,{passive:true});
  }

  window.renderTodayFocus=function(host,{rows=[],queue=[],selected,onSelect,onOpen,onAction,phone}) {
    host._levelObserver?.disconnect();
    styles();
    const current=selected||queue[0]||rows[0];
    if(!current){host.replaceChildren();return;}
    const nav=navigation(rows,queue,current);
    const card=document.createElement('section');
    card.className='tfCard'+(phone?' tfPhone':'');
    card.tabIndex=-1;card.setAttribute('aria-label','Focus');
    const go=delta=>{if(nav.canStep)onSelect(nav.step(delta));};
    selectors.set(card,go);
    const arrow=(dir,title)=>'<button type="button" aria-label="'+title+'" '+(nav.canStep?'':'disabled')+'>'+dir+'</button>';
    card.innerHTML='<div class="tfHead"><span>Focus'+(queue.length&&nav.at>=0?' · Do Now':'')+'</span><div class="tfNav">'+
      arrow('‹','หุ้นก่อนหน้า')+'<span aria-live="polite">'+(nav.at<0?'Do Now '+nav.list.length:(nav.at+1)+' / '+nav.list.length)+'</span>'+arrow('›','หุ้นถัดไป')+'</div></div>';
    card.querySelectorAll('.tfNav button').forEach((b,i)=>b.onclick=()=>go(i?1:-1));
    const track=document.createElement('div');
    track.className='tfTrack';
    for(const row of [nav.step(-1),current,nav.step(1)]){
      const page=document.createElement('div');
      page.className='tfPage';
      page.dataset.emphasis=emphasis(row||current);
      if(track.childElementCount!==1)page.inert=true;
      const item=row||current;
      page.innerHTML=detail(item);
      if(item.focusPrice){
        page.dataset.levFocus=item.asset;
        let previous;
        page.refreshLev=()=>{
          const price=item.focusPrice();
          const key=JSON.stringify(price);
          if(key===previous)return;
          previous=key;
          const view={...item,...price},tmp=document.createElement('div');
          tmp.innerHTML=detail(view);
          page.dataset.emphasis=emphasis(view);
          for(const selector of ['.tfQuote','.tfQuote + .tfDim','.tfRail','.tfLevels']){
            page.querySelector(selector).replaceWith(tmp.querySelector(selector).cloneNode(true));
          }
          if(page.isConnected)alignLevels(card);
        };
        page.refreshLev();
      }
      page.querySelector('.tfSymbol').onclick=()=>onOpen(row||current);
      const action=page.querySelector('.tfAction');
      if(action)action.onclick=()=>onAction(row||current);
      track.append(page);
    }
    card.append(track);
    host.replaceChildren(card);
    if(track.querySelector('[data-lev-focus]'))levLive.schedule();
    // Measure longer labels once per queue and width so a later slide cannot move the card.
    const candidates=rows;
    if(candidates.length>3||candidates.length!==nav.list.length){
      const width=track.clientWidth;
      if(width&&(!host._focusFit||host._focusFit.rows!==rows||host._focusFit.width!==width)){
        const probe=document.createElement('div');
        probe.className='tfTrack';
        probe.inert=true;
        probe.style.cssText='position:absolute;visibility:hidden;transform:none;width:'+width+'px';
        for(const r of candidates){
          const item=document.createElement('div');
          item.className='tfPage';item.dataset.emphasis=emphasis(r);item.innerHTML=detail(r);
          probe.append(item);
        }
        card.append(probe);
        host._focusFit={rows,width,height:probe.getBoundingClientRect().height};
        probe.remove();
      }
      if(width)track.style.minHeight=host._focusFit.height+'px';
    }
    alignLevels(card);
    host._levelObserver=new ResizeObserver(()=>alignLevels(card));
    host._levelObserver.observe(card);
    if(phone&&nav.canStep)swipe(card,track,go);
    else if(phone)card.addEventListener('touchstart',e=>e.stopPropagation(),{passive:true});
  };

  document.addEventListener('keydown', e=>{
    if(e.defaultPrevented||e.isComposing||e.ctrlKey||e.altKey||e.metaKey||e.shiftKey||
       !['ArrowLeft','ArrowRight'].includes(e.key))return;
    if(!e.target.closest?.('.tfCard:not(.tfPhone)'))return;
    if(e.target.isContentEditable||e.target.matches?.('input,textarea,select,[role=slider]')||
       document.querySelector('dialog[open],.overlay.show,#bdPop,#bdDrawer,details.dePageMenu[open]'))return;
    const card=document.querySelector('.tfCard:not(.tfPhone)');
    if(!card||!card.getClientRects().length)return;
    const rect=card.getBoundingClientRect();
    if(rect.top>=innerHeight||rect.bottom<=0)return;
    const go=selectors.get(card);
    if(go){e.preventDefault();go(e.key==='ArrowRight'?1:-1);}
  });
})();
