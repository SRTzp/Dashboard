// Daily, read only. Keep the projection in memory for the signed-in owner.
(() => {
'use strict';
let owner='',digest=null,attempt=0,pending=false,version=0,dialog;
const endpoint='https://rb-delivery-7hf42.srtp.chatgpt.site/v1/today';
const current=()=>uid&&owner===uid&&auth.currentUser?.uid===owner?digest:null;
function clear(){
  version++;owner='';digest=null;attempt=0;pending=false;
  dialog?.close();dialog?.remove();dialog=null;
  document.querySelectorAll('[data-rb-today]').forEach(el=>el.remove());
}
const make=(tag,text)=>{
  const el=document.createElement(tag);if(text)el.textContent=text;return el;
};
const valid=d=>typeof d==='string'&&/^\d{4}-\d\d-\d\d$/.test(d)&&Number.isFinite(Date.parse(d))&&new Date(d).toISOString().slice(0,10)===d;
function refresh(){
  if(!uid||auth.currentUser?.uid!==uid)return;
  if(owner!==uid){clear();owner=uid}
  if(pending||Date.now()-attempt<(digest?300000:60000))return;
  const id=owner,seq=version;
  pending=true;attempt=Date.now();
  const controller=new AbortController(),timer=setTimeout(()=>controller.abort(),12000);
  const same=()=>seq===version&&id===uid&&auth.currentUser?.uid===id;
  (async()=>{
    try{
      const token=await auth.currentUser.getIdToken();
      if(!token||!same())return;
      const res=await fetch(endpoint,{cache:'no-store',redirect:'error',credentials:'omit',referrerPolicy:'no-referrer',
        signal:controller.signal,headers:{Authorization:'Bearer '+token}});
      if(!same())return;
      if(!res.ok){if(res.status===401||res.status===403)clear();return}
      const next=await res.json();
      if(!same()||!valid(next.date)||next.date>thaiToday()||!Number.isFinite(Date.parse(next.saved))||
        typeof next.headline!=='string'||!next.stocks||!next.flows||Date.parse(next.saved)<Date.parse(digest?.saved))return;
      digest=next;
      const daily=document.querySelector('#tabToday .dailyDE');
      if(daily&&activeTab==='today')window.fullToday?.refresh(document.getElementById('tabToday'));
    }catch{/* The trading view stays usable without Research. */}
    finally{clearTimeout(timer);if(seq===version)pending=false}
  })();
}
function evening(d){
  const e=d?.evening;
  return e?.date===thaiToday()&&e.baseline===d.saved&&Array.isArray(e.events)&&e.events.length&&valid(e.date)&&Number.isFinite(Date.parse(e.checked))?e:null;
}
function sourceLinks(box,links){
  for(const link of links||[]){
    try{
      const u=new URL(link);if(u.protocol!=='https:'||u.username||u.password)continue;
      const a=make('a',u.hostname);a.href=u.href;a.target='_blank';a.rel='noopener noreferrer';box.append(a);
    }catch{}
  }
}
function preview(symbol,item){
  const d=current();if(!d)return;
  dialog?.remove();
  const box=dialog=make('dialog');box.id='rbTodayPreview';
  box.setAttribute('aria-label',symbol+' Research');
  const close=make('button','ปิด');close.type='button';close.onclick=()=>box.close();box.append(close);
  const extra=!item&&evening(d);
  if(extra){
    const at=new Date(extra.checked).toLocaleTimeString('en-GB',{timeZone:'Asia/Bangkok',hour:'2-digit',minute:'2-digit'});
    box.append(make('strong','Pre-Market Update'),make('small',extra.date+' · '+at+' น. ไทย'+(extra.coverage==='partial'?' · ตรวจได้บางส่วน':'')));
    for(const event of extra.events){
      box.append(make('b',event.title),make('p',event.impact),make('p','ติดตาม · '+event.watch));
      sourceLinks(box,[event.url]);
    }
    box.append(make('hr'));
  }
  box.append(make('strong',item?symbol+' · Research':'Morning Brief'),make('small','Research Base · '+d.date+(d.date===thaiToday()?'':' · ฉบับก่อนหน้า')));
  if(item){
    box.append(make('b','My Feed'),make('p',item.body));sourceLinks(box,item.links);
  }else{
    box.append(make('b',/SET|หุ้นไทย|ตลาดไทย/i.test(d.morning)?'SET · ไทย':'ภาพรวมตลาด'),make('p',d.morning||'ยังไม่มีข้อมูล SET ที่ยืนยันได้'));
    box.append(make('b','US Overnight'),make('p',d.overnight||'ยังไม่มีรายงานตลาดสหรัฐฯ ที่ยืนยันได้'));
    sourceLinks(box,d.overnightLinks);
    const used=new Set([d.morning,d.overnight]);
    for(const [title,body] of [['What Changed',d.change],['Watch Next',d.watch]]){
      if(typeof body!=='string'||!body||used.has(body))continue;
      used.add(body);box.append(make('b',title),make('p',body));
    }
    sourceLinks(box,d.links);
  }
  box.onclick=e=>{if(e.target===box&&e.clientX<box.getBoundingClientRect().left)box.close()};
  box.onclose=()=>box.remove();
  document.body.append(box);box.showModal();
}
function morning(daily){
  const d=current();let b=daily.querySelector('.rbMorning');
  if(!d){b?.remove();return}
  if(!b){
    b=make('button');b.type='button';b.dataset.rbToday='';b.className='rbMorning';
    b.setAttribute('aria-haspopup','dialog');b.onclick=()=>preview('Today');daily.prepend(b);
  }
  const extra=evening(d),old=d.date!==thaiToday(),label=extra?extra.events[0].title:old?'ฉบับก่อนหน้า · '+d.date:d.significant?d.headline:d.date;
  const title=extra?'Pre-Market Update':'Morning Brief';
  if(b.dataset.label===label&&b.firstElementChild?.textContent===title)return;
  b.dataset.label=label;
  b.replaceChildren(make('b',title),make('span',label),make('b','›'));
}
function focus(host,row){
  const head=host.querySelector('.tfHead');if(!head)return;
  const d=current(),key=row?.researchKey;
  const item=d?.stocks?.[key];
  let b=head.querySelector('.rbStock');
  if(!item?.flagged||!item.body||!item.links?.length){b?.remove();return}
  if(!b){
    b=make('button','Research');b.type='button';b.className='rbStock';b.dataset.rbToday='';
    b.setAttribute('aria-haspopup','dialog');head.firstElementChild.after(b);
  }
  b.setAttribute('aria-label','Research '+row.symbol+' · '+d.date);
  b.onclick=e=>{e.stopPropagation();if(current()===d)preview(row.symbol,item)};
}
function flows(snapshot){
  const d=current();if(!d)return snapshot;
  for(const name of ['SET','Gold ETF','US Equity','BTC ETF']){
    const f=d.flows[name],rows=f?.rows;
    if(!Array.isArray(rows)||!rows.length||!rows.every((r,i)=>Array.isArray(r)&&valid(r[0])&&r[0]<=d.date&&Number.isFinite(r[1])&&(!i||rows[i-1][0]<r[0])))continue;
    if(!snapshot[name]||snapshot[name].rows.at(-1)[0]<rows.at(-1)[0])snapshot[name]={rows};
  }
  return snapshot;
}
document.addEventListener('visibilitychange',()=>{if(!document.hidden&&activeTab==='today')refresh()});
setInterval(()=>{if(!document.hidden&&activeTab==='today')refresh()},300000);
window.dailyResearch={clear,refresh,morning,focus,flows};
})();
