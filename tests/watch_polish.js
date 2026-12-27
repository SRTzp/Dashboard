// Run inside an isolated Dashboard page with mock Firebase and a seeded COST Watch item.
async () => {
  if(!window.__mockFirebaseInstalled)throw Error('Requires mock Firebase');
  const results=[], ok=(x,msg)=>{if(!x)throw Error(msg);results.push(msg)};
  const key=(code,options={})=>document.activeElement.dispatchEvent(new KeyboardEvent('keydown',{code,key:code==='Escape'?'Escape':code,bubbles:true,cancelable:true,...options}));
  // Yield a browser task without relying on timers throttled in background WebKit tabs.
  const tick=()=>new Promise(resolve=>{
    const {port1,port2}=new MessageChannel();
    port1.onmessage=()=>{port1.close();port2.close();resolve()};
    port2.postMessage(null);
  });
  const el=q=>document.querySelector(q);
  const example=k=>JSON.parse(researchPrompt(k,'COST','compounder').split('\n').slice(2).join('\n'));
  for(const k of ['idea','trade','facts','thesis','wi','stk','pb']){
    const x=example(k);
    const r=k==='idea'||k==='trade'?ideaParse(JSON.stringify(x)):k==='facts'||k==='thesis'?ltParse(JSON.stringify(x),'COST'):k==='wi'?Calc.wiValidate(x,wiAssetCtx()):k==='stk'?Calc.stkValidate(x):Calc.pbValidate(x);
    ok(!r.err&&!r.errors?.length,k+' '+(r.err||r.errors?.join(',')||'schema'));
  }
  const icon=el('link[rel="apple-touch-icon"]');
  ok(icon?.sizes.contains('180x180')&&icon.href.endsWith('/apple-touch-icon.png'),'home icon');
  const status=wl1Status;
  try{
    for(const k of ['none','plan','hold','addon']){
      wl1Status=()=>({k});
      const it=wlItemOf('COST');
      ok(v491WatchFocus(it).includes('wlFocusToggle')&&wl5Match({...it,focus:true},'focus')&&!wl5Match({...it,focus:false},'focus'),'star '+k);
    }
  }finally{wl1Status=status}
  switchTab('watch');wlSetView('wl');wl1TrkSet('ladder');wlMobOpen=false;renderWatchlist();await tick();
  const star=()=>el('[data-v491-watch-stock][data-sym="COST"] button.star');
  star().scrollIntoView({block:'center',behavior:'instant'});await tick();
  const b=star();
  const box=b.getBoundingClientRect();
  ok(getComputedStyle(b).opacity==='1'&&b.contains(document.elementFromPoint(box.x+box.width/2,box.y+box.height/2)),'star hit '+(document.elementFromPoint(box.x+box.width/2,box.y+box.height/2)?.className||'missing'));
  const old=!!wlItemOf('COST').focus;b.click();await tick();
  ok(!!wlItemOf('COST').focus!==old,'focus toggle');
  key('KeyS');key('KeyF',{repeat:true});key('KeyF',{ctrlKey:true});key('KeyF',{isComposing:true});
  ok(!!wlItemOf('COST').focus!==old,'no repeat, modifier, IME or old S');
  key('KeyF');await tick();ok(!!wlItemOf('COST').focus===old&&!wlFull,'F Focus only');
  key('Slash',{shiftKey:true,key:'?'});
  const help=el('#kbHelpOverlay.show');
  ok(help&&['New Plan','New Idea','Next account','Focus','Expand','AI Business Review','Copy AI Prompt','Import JSON','Volume Profile','Horizontal Ray','Undo ray'].every(t=>help.textContent.includes(t))&&help.querySelector('.modal').getBoundingClientRect().width<=innerWidth,'help');
  key('KeyA');key('KeyF');ok(!el('.br-modal')&&!!wlItemOf('COST').focus===old,'help guard');
  key('Escape');await tick();
  if(!wlNarrow()){
    key('KeyE');await tick();
    const full=el('#tabWatch aside.desktop').getBoundingClientRect();
    ok(wlFull&&full.width>=innerWidth-2&&full.height>=innerHeight-2,'E expand '+full.width+'x'+full.height);
    key('KeyE',{repeat:true});ok(wlFull,'E repeat');
    key('KeyE');ok(!wlFull,'E collapse');
  }
  key('KeyA',{metaKey:true});ok(!el('.br-modal'),'native select all');
  if(wlNarrow()){v491WatchStockOpen('COST');await tick()}
  key('KeyA');await tick();
  const modal=el('.br-modal[open]');
  ok(modal?.textContent.includes('COST'),'A selected stock');
  key('KeyA');key('KeyF');ok(document.querySelectorAll('.br-modal').length===1&&!!wlItemOf('COST').focus===old,'review isolation');
  modal.close();await tick();
  if(wlNarrow()){wlBack();await tick()}
  document.activeElement.blur();
  key('Slash');await tick();ok(el('dialog[open] [data-lr5-q]'),'search');
  for(const code of ['KeyP','KeyN','KeyA','KeyI','KeyC','KeyE','KeyF','KeyV'])ok(key(code),'typing '+code);
  ok(!bdPopOpen()&&!nt1Form&&!wlFull&&!el('.br-modal')&&!!wlItemOf('COST').focus===old,'typing guard');v491WatchCloseFind();
  document.activeElement.blur();key('KeyN');ok(nt1Form,'new idea');key('Escape');ok(!nt1Form,'escape idea');await tick();
  key('KeyP');ok(bdPopOpen(),'new plan');key('Escape');ok(!bdPopOpen(),'escape plan');
  wlSetView('idea');nt1SegSet('my');await tick();
  key('Slash');await tick();ok(document.activeElement?.matches('.idea-key-search input,[data-nt1-q]')&&document.activeElement.offsetWidth,'my search '+document.activeElement.tagName);
  key('Escape');await tick();ok(!myFindOpen,'close search');
  nt1SegSet('ai');await tick();
  const btn=el('#tabWatch [data-ai-copy="idea"]');
  ok(btn?.offsetWidth&&btn.getBoundingClientRect().right<=innerWidth+1,'idea prompt fits');
  const original=Object.getOwnPropertyDescriptor(navigator,'clipboard');
  let captured;
  try{
    Object.defineProperty(navigator,'clipboard',{configurable:true,value:{writeText:async t=>{captured=t}}});
    btn.click();await tick();ok(captured===researchPrompt('idea'),'one-click prompt');
    const launcher=document.createElement('div');
    launcher.innerHTML=wrReviewHeader(wlItemOf('COST'));
    wrReviewOpen(launcher.querySelector('button'));
    const review=el('.br-modal[open]');
    const beforeCopy=captured;
    key('KeyC',{metaKey:true});key('KeyC',{repeat:true});
    ok(beforeCopy===captured,'C modifier and repeat guard');
    key('KeyC');await tick();ok(wlView==='idea','C keeps underlying view');
    ok(captured.includes('COST')&&captured.includes('snapshot')&&!captured.includes('testuid'),'business prompt');
    key('KeyI');ok(review.querySelector('textarea')&&!wlItemOf('COST').businessReviewJson,'I import only');
    const area=review.querySelector('textarea');
    const view={headline:'Headline',analysis:'Analysis',snapshot:Array(4).fill(['a','b','c'])};
    area.focus();ok(key('KeyI')&&key('KeyC')&&key('KeyV'),'import typing guard');
    area.value=JSON.stringify({ticker:'COST',asOf:thaiToday(),period:'Q3',momentum:view,core:view,sections:Array(6).fill(['a','b']),sources:[['Source','https://example.org']]});
    area.dispatchEvent(new Event('input'));
    ok(review.querySelector('[role=status]').textContent.includes('COST · Q3'),'review preview');
    area.value='';review.dispatchEvent(new Event('cancel',{cancelable:true}));
    ok(review.open&&review.querySelector('#brCopy'),'review back');
    review.dispatchEvent(new Event('cancel',{cancelable:true}));await tick();
    ok(!review.open,'review close');
    navigator.clipboard.writeText=async()=>{throw Error('Denied')};
    await copyResearchText('demo only');
    const manual=el('dialog[open] textarea[readonly]');
    ok(manual?.value==='demo only','manual copy');
    manual.closest('dialog').close();await tick();
  }finally{if(original)Object.defineProperty(navigator,'clipboard',original);else delete navigator.clipboard}
  ideaImportOpen();key('Escape');ok(!ideaImp&&!el('#ltOverlay.show'),'escape import');
  for(const [open,closed] of [[wiOpenPaste,()=>!wiPaste],[stkOpenPaste,()=>!stkPaste],[pbOpenPaste,()=>!pbPaste]]){
    open();ok(!closed(),'open '+open.name);key('Escape');ok(closed(),'close '+open.name);
  }
  const holder=document.createElement('aside');holder.style.width='min(90vw, 670px)';el('#tabWatch').prepend(holder);
  const item=wlItemOf('COST'),oldData=item.watchResearch;
  try{
    item.watchResearch={version:1,symbol:'COST',market:{asOf:'2026-01-06',closes:[100,110,120],dates:['2026-01-02','2026-01-05','2026-01-06'],volumes:[100,110,120]}};
    holder.innerHTML=ideaA.render({id:'demo27',chartA:{lines:[{symbol:'COST',x:1,level:120}]}},false,'COST');
    const tag=holder.querySelector('.ray b').getBoundingClientRect(),plot=holder.querySelector('.rayPlot svg').getBoundingClientRect();
    ok(plot.width>0&&tag.width>0&&tag.left>plot.right&&tag.right<=holder.getBoundingClientRect().right+1,'ray clear');
    const profile=()=>holder.querySelector('.iaVP').getAttribute('aria-pressed');
    const before=profile();
    key('KeyV',{ctrlKey:true});key('KeyV',{repeat:true});ok(profile()===before,'V modifier and repeat guard');
    key('KeyV');ok(profile()!==before,'V toggles volume profile');
    key('KeyV');ok(profile()===before,'V restores volume profile');
    holder.querySelector('.iaVP').disabled=true;
    ok(key('KeyV')&&profile()===before,'V unavailable');
    let hits=0;
    for(const selector of ['.rayTool','.rayUndo'])holder.querySelector(selector).onclick=()=>hits++;
    key('KeyR');key('KeyZ',{metaKey:true});key('KeyZ',{ctrlKey:true});key('KeyR',{repeat:true});
    ok(hits===3,'ray shortcuts');
  }finally{holder.remove();item.watchResearch=oldData}
  key('KeyC');ok(wlView==='wl','global C Watchlist');
  if(acctList.length===2){
    const before=acctActive;
    key('Quote');await tick();ok(acctActive!==before,'account');
    key('Quote',{repeat:true});ok(acctActive!==before,'account repeat guard');
    key('Quote');await tick();ok(acctActive===before,'account back');
    wlSetView('wl');wl1TrkSet('ladder');wlMobOpen=false;renderWatchlist();await tick();
  }
  return results;
}
