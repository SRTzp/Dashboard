// Daily Today, read only. Never load the paired device key or the private report here.
(() => {
'use strict';
const dayMs = 86400000;
const markets = ['SET','US Equity','BTC ETF','Gold ETF'];
const months = 'ม.ค. ก.พ. มี.ค. เม.ย. พ.ค. มิ.ย. ก.ค. ส.ค. ก.ย. ต.ค. พ.ย. ธ.ค.'.split(' ');
// Research Base web/index.html flowSeed, public observation dates and amounts
// published 2026-12-29. The standalone/offline fallback is always labeled.
const publicRows = {
  "SET": [["2026-11-27",-38.71],["2026-11-30",5497.81],["2026-12-01",-192.07],["2026-12-02",-3345.39],["2026-12-03",1117.03],["2026-12-04",-1961.07],["2026-12-08",1726.95],["2026-12-09",-2297.69],["2026-12-11",-2387.89],["2026-12-14",368.38],["2026-12-15",-4374.49],["2026-12-17",-3746.78],["2026-12-18",-10.24],["2026-12-21",1260.54],["2026-12-22",117.54],["2026-12-23",501.06],["2026-12-24",1047.02],["2026-12-25",-1654.11],["2026-12-28",-10.39],["2026-12-29",5633.42]],
  "BTC ETF": [["2026-11-30",-423.5],["2026-12-01",-314.4],["2026-12-02",190.2],["2026-12-03",-715.6],["2026-12-04",-535.7],["2026-12-07",214],["2026-12-08",418.2],["2026-12-09",177.1],["2026-12-10",-40.8],["2026-12-11",-197.2],["2026-12-14",-293.2],["2026-12-15",-250.8],["2026-12-16",-281.6],["2026-12-17",-89.4],["2026-12-18",12.6],["2026-12-21",-216.6],["2026-12-22",-77.3],["2026-12-23",19.8],["2026-12-24",281.7],["2026-12-28",147.8]],
  "Gold ETF": [["2026-10-02",1818.4],["2026-10-09",592.8],["2026-10-16",1916],["2026-10-23",-1199.2],["2026-10-30",215.2],["2026-11-06",-1209.9],["2026-11-13",673.3],["2026-11-20",-2149],["2026-11-27",-1084.6],["2026-12-11",727.5],["2026-12-18",535.9]],
  "US Equity": [["2026-11-18",38004],["2026-11-24",-639],["2026-12-02",7038],["2026-12-09",1800],["2026-12-16",-3586]],
};
const iso = t => new Date(t).toISOString().slice(0,10);
const day = d => /^\d{4}-\d\d-\d\d$/.test(d) && Number.isFinite(Date.parse(d)) && iso(Date.parse(d))===d;
const short = d => Number(d.slice(8))+' '+months[Number(d.slice(5,7))-1];
const amount = n => n.toLocaleString('en-US',{signDisplay:'exceptZero',maximumFractionDigits:6});
const cls = n => n>0?'tm-in':n<0?'tm-out':'';
const esc = s => escHtml(String(s));
const weekly = name => name==='Gold ETF'||name==='US Equity';

// Gaps belong to the time axis, never to the sum. A missing/unknown
// trading calendar breaks a rolling window just like a missing observation.
function periods(input,isWeek,session){
  const ordered=input.filter(([date])=>day(date)).slice().sort((a,b)=>a[0].localeCompare(b[0]));
  const byDate=new Map();
  for(const [date,value] of ordered){
    if(!isWeek && session(date)===false)continue;
    byDate.set(date,Number.isFinite(value)&&(!byDate.has(date)||byDate.get(date)===value)?value:null);
  }
  let last=null;
  const out=[];
  for(const [date,value] of byDate){
    if(last){
      const gap=(Date.parse(date)-Date.parse(last))/dayMs;
      if(gap>70) out.push({date:'',value:null});
      else if(isWeek){
        for(let i=7;i<gap-2;i+=7)out.push({date:iso(Date.parse(last)+i*dayMs),value:null});
      }else for(let i=1;i<gap;i++){
        const d=iso(Date.parse(last)+i*dayMs);
        if(session(d)!==false)out.push({date:d,value:null});
      }
    }
    out.push({date,value,verified:isWeek||session(date)===true});
    last=date;
  }
  return out;
}
function rolling(series,n){
  const rows=series.slice(-n);
  if(rows.length!==n||rows.some(r=>!r.verified||!Number.isFinite(r.value)))return null;
  return Number(rows.reduce((a,r)=>a+r.value,0).toFixed(6));
}
function session(name,d){
  if(name==='BTC ETF')return ux3IsSession(d);
  const dates=setClosures(d.slice(0,4));
  if(!dates)return null;
  return ![0,6].includes(new Date(d).getUTCDay())&&!dates.has(d.slice(5));
}

// In the paired same-origin workspace consume only the dated, displayed
// market figures. Parse inert markup, never insert the parent's HTML.
function paired(){
  try{
    if(window===parent||!parent.todayResearchSnapshot?.(window)?.complete)return {};
    const tpl=document.createElement('template');
    tpl.innerHTML=parent.flowLatestView();
    const result={};
    for(const tile of tpl.content.querySelectorAll('[data-market]')){
      const name=tile.dataset.market;
      if(!markets.includes(name))continue;
      const graph=[...tile.querySelectorAll('.ffGraph')].find(g=>
        g.querySelector('small')?.textContent.includes(weekly(name)?'สัปดาห์':'วันซื้อขาย'));
      if(!graph)continue;
      const rows=[];
      for(const bar of graph.querySelectorAll('[data-ff-index]')){
        const parts=bar.getAttribute('aria-label').trim().split(/\s+/);
        const date=parts[2]+'-'+String(months.indexOf(parts[1])+1).padStart(2,'0')+'-'+parts[0];
        const value=Number(parts[3].replaceAll(',',''));
        if(day(date)&&Number.isFinite(value)&&parts[5]===(name==='SET'?'THB':'USD'))rows.push([date,value]);
      }
      if(rows.length && rows.length===graph.querySelectorAll('[data-ff-index]').length){
        const note=tile.querySelector('.ffNote b')?.textContent;
        // Reject malformed future observations rather than rolling them into the totals.
        if(rows.some(([date])=>date>thaiToday()))continue;
        result[name]={rows,note:graph===tile.querySelector('.ffGraph')?note:''};
      }
    }
    return result;
  }catch{return {}}
}
function flowResearch(name,series){
  const prev=series.at(-2),last=series.at(-1);
  if(!prev?.verified||!last?.verified||!Number.isFinite(prev.value)||!Number.isFinite(last.value))
    return '<div class="tm-note">Research · ยังเทียบแนวโน้มไม่ได้ ข้อมูลงวดติดกันไม่ครบ</div>';
  const a=prev.value,b=last.value;
  const delta=a===b?'ไม่เปลี่ยนแปลง':!b?'ยอดสุทธิเป็นศูนย์':!a?(b>0?'เริ่มไหลเข้า':'เริ่มไหลออก'):
    a*b<0?(b>0?'พลิกเป็นซื้อสุทธิ':'พลิกเป็นขายสุทธิ'):
    (b>0?'เงินไหลเข้า':'เงินไหลออก')+(Math.abs(b)>Math.abs(a)?'เร่งขึ้น':'ชะลอลง');
  const test={
    'SET':'เทียบกับทิศทาง SET และยอดต่างชาติวันถัดไป แรงซื้อหุ้นใหญ่ระยะสั้นอาจทำให้ภาพคลาดเคลื่อน',
    'US Equity':'ยอด ICI เป็นประมาณการของกองทุนหุ้นในประเทศ รอดูการปรับยอดและงวดถัดไปก่อนสรุปภาพตลาดสหรัฐฯ',
    'BTC ETF':'เป็นกระแสเงินผ่าน Spot ETF สหรัฐฯ เท่านั้น รอรายงานครบงวดถัดไปแล้วเทียบกับราคา Bitcoin',
    'Gold ETF':'ยอด ETF รายสัปดาห์ไม่ครอบคลุมความต้องการทองทั้งหมด เทียบงวดถัดไปกับดอลลาร์และผลตอบแทนพันธบัตรจริง'
  };
  return '<div class="tm-note"><b>Research · '+delta+'</b><small>'+short(prev.date)+' → '+short(last.date)+' · '+amount(a)+' → '+amount(b)+'</small>'+test[name]+'</div>';
}
function flowCard(name,index,live){
  const weeklyRow=weekly(name),unit=name==='SET'?'ล้านบาท':'ล้าน USD';
  const data=live?.rows?.at(-1)?.[0]>=publicRows[name].at(-1)[0]?live:null;
  const series=periods(data?.rows||publicRows[name],weeklyRow,d=>session(name,d));
  const last=series.at(-1);
  if(!Number.isFinite(last?.value))return '<p>'+name+' · ตรวจสอบข้อมูล</p>';
  const mini=series.slice(-5);
  const max=rows=>Math.max(0,...rows.map(r=>Math.abs(r.value)))||1;
  const peak=max(mini),high=max(series);
  const bars=mini.map(({value:v})=>v===null?'<i class="tm-gap">×</i>':
    '<i><b style="'+(v>=0?'bottom:50%;background:#00765e':'top:50%;background:#b44242')+';height:'+Math.abs(v)/peak*46+'%;min-height:'+(v?1:0)+'px"></b></i>').join('');
  const history=series.map(({date,value:v})=>'<div class="tm-hist"><small>'+(date?short(date)+' '+date.slice(0,4):'…')+'</small>'+
    (v===null?'<i></i><small>ไม่มีข้อมูล</small>':'<i><b style="'+(v>=0?'left:50%;background:#00765e':'right:50%;background:#b44242')+';width:'+Math.abs(v)/high*49+'%;min-width:'+(v?1:0)+'px"></b></i><strong class="'+cls(v)+'">'+amount(v)+'</strong>')+'</div>').join('');
  const totals=weeklyRow?'':'<div class="tm-sum">'+[5,20].map(n=>{
    const value=rolling(series,n);
    return '<span>'+n+'D · '+(value===null?'ข้อมูลไม่ครบ':'<b class="'+cls(value)+'">'+amount(value)+'</b>')+'</span>';
  }).join('')+'</div>';
  const before=series.at(-2)?.value;
  const flip=Number.isFinite(before)&&before*last.value<0;
  // Suppress tiny sign changes. The parent supplies its own material-change note.
  const baseline=[];
  for(const row of series.slice(-11,-1).reverse()){
    if(!row.verified||row.value===null)break;
    baseline.push(Math.abs(row.value));
  }
  baseline.sort((a,b)=>a-b);
  const mid=Math.floor(baseline.length/2);
  const median=(baseline[mid]+baseline[Math.floor((baseline.length-1)/2)])/2;
  const significant=flip&&last.verified&&baseline.length>=3&&median>0&&Math.abs(last.value)>=median;
  const caption=data?.note?esc(data.note):significant?(last.value>0?'จากไหลออกเป็นไหลเข้า':'จากไหลเข้าเป็นไหลออก'):'';
  return '<details data-tm-id="flow'+index+'"><summary><span>'+name+'<small>'+short(last.date)+' '+last.date.slice(0,4)+'</small><small>'+
    (weeklyRow?'สัปดาห์ · ประมาณการ':'รายวัน')+(data?'':' · สำรอง')+'</small></span><span class="tm-bars" role="img" aria-label="'+mini.map(x=>x.value===null?'ไม่มีข้อมูล':short(x.date)+' '+amount(x.value)).join(', ')+'">'+bars+
    '</span><span class="'+cls(last.value)+'">'+amount(last.value)+'<small>'+unit+'</small></span></summary>'+
    '<small>'+['SET ต่างชาติ · InfoQuest','ICI Domestic','Farside','World Gold Council'][index]+' · '+(weeklyRow?'สัปดาห์สิ้นสุด':'วันซื้อขาย')+' · '+unit+'</small>'+flowResearch(name,series)+totals+history+'</details>'+
    (caption?'<div class="tm-note">'+caption+(flip?' · รอยืนยันความต่อเนื่อง':'')+'</div>':'');
}

const style=`
.today-market{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,300px),1fr));gap:12px;margin:14px 0;align-items:start;text-align:left;color:#193049;font:14px/1.5 var(--sans,system-ui);font-variant-numeric:tabular-nums;min-width:0}
.today-market>section{min-width:0;padding:13px;background:white;border:1px solid #dce6ed;border-radius:15px}
.today-market h3{font:bold 16px/1.4 var(--sans,system-ui);margin:0 0 6px;color:#143354}
.today-market small{display:block;color:#52687a;font-size:12px;font-weight:400}
.today-market .tm-in{color:#00765e}.today-market .tm-out{color:#b44242}
.today-market details{border-top:1px solid #e1eaf1;margin-top:6px}
.today-market summary{cursor:pointer;list-style:none;display:flex;align-items:center;gap:5px;min-height:44px;font-weight:600;padding:7px 0}
.today-market summary::-webkit-details-marker{display:none}
.today-market summary:after{content:'⌄';color:#1466aa;margin-left:auto}.today-market details[open]>summary:after{content:'⌃'}
.today-market .tm-flow summary{display:grid;grid-template-columns:1fr 25% 1fr 10px;font-size:13px;line-height:1.4}
.today-market .tm-flow summary small{font-size:11px}
.today-market .tm-flow summary>span:last-child,.today-market .tm-hist>:last-child{text-align:right}
.today-market .tm-bars{display:flex;height:45px;gap:3px;background:linear-gradient(transparent 49%,#a3b1bf 49% 51%,transparent 51%)}
.today-market .tm-bars i{position:relative;flex:1}
.today-market .tm-bars i.tm-gap{display:grid;place-items:center;background:white;color:#72879a;font-style:normal}
.today-market .tm-bars b,.today-market .tm-hist b{position:absolute;display:block;border-radius:2px}
.today-market .tm-bars b{width:100%}
.today-market .tm-hist{display:grid;grid-template-columns:auto 1fr 84px;align-items:center;gap:6px;padding:4px 0;font-size:12px}
.today-market .tm-hist i{position:relative;display:block;height:12px;background:linear-gradient(90deg,transparent 49.5%,#a3b1bf 49.5% 50.5%,transparent 50.5%)}
.today-market .tm-hist b{height:100%}
.today-market .tm-sum,.today-market .tm-note{display:flex;flex-wrap:wrap;gap:8px;justify-content:space-between;background:#edf6ff;font-size:12px;border-radius:8px;padding:8px;margin-top:4px}
.today-market .tm-rank{display:grid;grid-template-columns:minmax(0,1.1fr) repeat(2,minmax(0,1fr));gap:5px;align-items:center;margin:9px 0}
.today-market .tm-rank>span{text-align:center;padding:5px 2px;border-radius:7px;background:#f3f7fa}
.today-market .tm-rank small{font-size:11px}
.today-market .tm-rank>b{min-width:0;overflow-wrap:anywhere}
#tabToday .today-market .tm-rank button{min-height:44px;padding:4px;border:0;border-radius:9px;background:#edf3f8;color:#164e85;font:600 13px system-ui;cursor:pointer}
#tabToday .today-market .tm-rank button[aria-pressed=true]{background:#1767ad;color:white}
.today-market [data-today-rrg]{touch-action:pan-y pinch-zoom}
.today-market .tm-tabs{display:flex;gap:5px;margin-bottom:6px}
.today-market .tm-tabs button{padding:7px 16px;min-height:44px;border:none;border-radius:9px;background:#edf3f8;color:#153354;font:600 13px var(--sans,system-ui)}
.today-market .tm-tabs button[aria-pressed=true]{background:#1767ad;color:white}
.today-market .lr4-fig .box{width:100%;padding:0}
.today-market .tm-event{display:flex;align-items:center;gap:8px;width:100%;min-height:44px;text-align:left;white-space:normal;overflow-wrap:anywhere;color:#125da6;background:none;border:0;border-top:1px solid #e1eaf1;padding:8px 0;font:600 13px/1.45 system-ui;cursor:pointer}
.today-market .tm-event:before{content:"";width:7px;height:7px;border-radius:50%;background:currentColor;flex:none}
.today-market .tm-event:after{content:"›";margin-left:auto}
.today-market .tm-event.seen{color:#52687a;font-weight:400}
.today-market .tm-event.seen:before{background:transparent}
.today-market .tm-event>span{flex:1;min-width:0}
.today-market .tm-event .tm-level{display:block;position:relative;height:3px;margin:8px 4px 4px;background:#dde6ed;border-radius:4px}
.tm-level i,.tm-level b{position:absolute;top:50%;transform:translateY(-50%);border-radius:4px;background:#99abbe;height:7px;min-width:2px}
.tm-level b{width:8px;height:8px;margin-left:-4px;background:#597287}
.tm-level.hit i{background:#edcb8b}.tm-level.hit b{background:#9a5600}
.today-market .tm-more{width:100%;min-height:44px;border:0;border-radius:9px;color:#105ea2;background:#edf5fd;font:600 13px system-ui;white-space:normal;cursor:pointer}
.today-market .tm-count{float:right;color:#536c82;font-size:12px;font-weight:400}

@media(max-width:560px){.today-market{display:block}.today-market>section{margin:10px 0;padding:11px}}
`;
const labels={lead:'Leading',imp:'Improving',lag:'Lagging',weak:'Weakening',flat:'Neutral'};
let period='D', owner, open=new Set();
let sortBy='D', descending=true, expanded=false;

function rotation(){
  const r=ffState().rrg||{};
  const views={D:flowRrgView(r,'D'),W:flowRrgView(r,'W')};
  const universe=new Map((typeof RRG_SYMS==='undefined'?[]:RRG_SYMS).map(x=>[x.s,{sym:x.s,name:x.n}]));
  for(const k of ['D','W'])for(const row of views[k].rows){
    if(!universe.has(row.sym))universe.set(row.sym,{sym:row.sym,name:row.name});
    universe.get(row.sym)[k]=row;
  }
  const ranked=[...universe.values()].filter(x=>Number.isFinite(x[sortBy]?.relative5))
    .sort((a,b)=>(descending?-1:1)*(a[sortBy].relative5-b[sortBy].relative5)||a.sym.localeCompare(b.sym));
  const missing=[...universe.values()].filter(x=>!Number.isFinite(x[sortBy]?.relative5));
  const top=expanded?ranked.concat(missing):ranked.slice(0,3);
  function cell(x){
    if(!Number.isFinite(x?.relative5))return '<span>—</span>';
    return '<span class="'+cls(x.relative5)+'">'+rrgSgn(x.relative5,2)+'<small>'+esc(labels[x.quad]||'')+'</small></span>';
  }
  const toggle=universe.size>3||missing.length?'<button type="button" data-tm-expand aria-expanded="'+expanded+'">'+
    (expanded?'ย่อ':'ดูทั้งหมด '+universe.size)+'</button>':'<small>Sector</small>';
  const head='<div class="tm-rank">'+toggle+['D','W'].map(k=>
    '<button type="button" data-tm-sort="'+k+'" aria-pressed="'+(sortBy===k)+'">5'+k+
    (sortBy===k?(descending?' ↓':' ↑'):' ↕')+'</button>').join('')+'</div>';
  const list=top.map(x=>'<div class="tm-rank" data-tm-sector="'+esc(x.sym)+'"><b>'+esc(x.sym)+'<small>'+esc(x.name||lr4Name(x.sym))+'</small></b>'+cell(x.D)+cell(x.W)+'</div>').join('');
  const info=['D','W'].map(k=>{
    const v=views[k], date=v.rows.map(x=>x.date).filter(Boolean).sort()[0]||r.lastBar;
    return '5'+k+' '+(v.cached?'Cached · ':'')+(v.rows.length&&day(date)?esc(date):'—');
  }).join(' / ');
  const graph=views[period].rows;
  const title=expanded?'All':descending?'Top 3':'Bottom 3';
  return '<h3>RRG · '+title+' by 5'+sortBy+'</h3><small>เทียบ SPY · pp · '+info+'</small>'+head+
    (list||'<small>รอข้อมูล 5'+sortBy+' จาก Flow</small>')+
    '<details data-tm-id="rrg"><summary>Preview · '+(period==='D'?'Day':'Week')+'</summary><div class="tm-tabs">'+['D','W'].map(k=>
      '<button type="button" data-tm-period="'+k+'" aria-pressed="'+(period===k)+'">'+(k==='D'?'Day':'Week')+'</button>').join('')+'</div>'+
    (graph.length?lr4ChartHtml(graph,true,{w:335,h:240},false,period):'<small>ยังไม่มีข้อมูลช่วงนี้</small>')+'</details>';
}
function highlights(items,read,select){
  const host=document.querySelector('#tabToday [data-tm-highlights]');
  if(!host)return;
  const top=items.slice(0,3),rest=items.slice(3);
  const hidden=rest.filter(x=>x.priority<=1);
  function level(x){
    if(!x.level)return '';
    const [lo,hi,px]=x.level,span=Math.max(hi-lo,Math.abs(px-hi),Math.abs(px-lo),px*.01);
    const start=Math.min(lo,px)-span*.15,end=Math.max(hi,px)+span*.15;
    const pct=v=>100*(v-start)/(end-start);
    return '<span class="tm-level'+(x.state==='hit'?' hit':'')+'" aria-hidden="true"><i style="left:'+pct(lo)+'%;width:'+(pct(hi)-pct(lo))+'%"></i><b style="left:'+pct(px)+'%"></b></span>';
  }
  const html=items.length?'<h3><span class="tm-count">'+items.filter(x=>!read.has(x.id)).length+' ใหม่</span>Watch Highlights</h3>'+
    top.map(x=>'<button type="button" class="tm-event'+(read.has(x.id)?' seen':'')+'" data-event="'+esc(x.id)+'" aria-haspopup="dialog"><span>'+
      esc(x.sym)+' · '+esc(x.title)+'<small>'+esc(x.day)+(read.has(x.id)?' · อ่านแล้ว':' · ใหม่')+
      (x.rs!=null&&!x.title.includes('RS ')?' · RS '+esc(x.rs):'')+'</small>'+level(x)+'</span></button>').join('')+
    (rest.length?'<button type="button" class="tm-more" aria-haspopup="dialog">'+
      (hidden.length?'สำคัญอีก '+hidden.length+' · ':'')+'ดูทั้งหมด '+items.length+' ›</button>':''):'';
  host.hidden=!html;
  if(host._events!==html){host.innerHTML=html;host._events=html}
  host.onclick=e=>{
    const button=e.target.closest('[data-event]');
    if(button)select(button.dataset.event);
    else if(e.target.closest('.tm-more'))select(null);
  };
}

function renderTodayMarket(host){
  if(!host)return;
  const user=typeof uid==='string'?uid:'';
  if(owner!==user){open.clear();period=sortBy='D';descending=true;expanded=false;owner=user}
  if(!document.getElementById('today-market-style')){
    const css=document.createElement('style');css.id='today-market-style';css.textContent=style;document.head.append(css);
  }
  const snapshot=paired();
  window.dailyResearch?.flows(snapshot);
  const flows=markets.map((name,i)=>flowCard(name,i,snapshot[name])).join('');
  let rrg='';
  try{rrg=rotation()}catch{rrg='<h3>RRG</h3><small>รอข้อมูลจาก Flow</small>'}
  host.classList.add('today-market');
  const markup='<section data-today-rrg>'+rrg+'</section><section class="tm-flow"><h3>Fund Flow · 5 งวด</h3>'+
    '<small>เก่า → ใหม่ · สเกลแยกตลาด · × ข้อมูลขาด</small>'+flows+
    (flows.includes('สำรอง')?'<small>สำรองจาก Research Base · 29 ธ.ค. 2026</small>':'')+'</section><section data-tm-highlights hidden></section>';
  if(host._markup===markup)return;
  host._markup=markup;host.innerHTML=markup;
  for(const el of host.querySelectorAll('[data-tm-id]')){
    el.open=open.has(el.dataset.tmId);
    el.ontoggle=()=>{if(el.isConnected)el.open?open.add(el.dataset.tmId):open.delete(el.dataset.tmId)};
  }
  const box=host.querySelector('[data-today-rrg]');
  function set(k){
    const preview=!!k||box.querySelector('details')?.open;
    if(k)period=k;
    host._markup=null;
    if(preview)open.add('rrg');else open.delete('rrg');
    box.innerHTML=rotation();
    const detail=box.querySelector('details');
    detail.open=!!preview;
    detail.ontoggle=()=>{if(detail.isConnected)detail.open?open.add('rrg'):open.delete('rrg')};
  }
  box.onclick=e=>{
    const sort=e.target.closest('[data-tm-sort]')?.dataset.tmSort;
    if(sort||e.target.closest('[data-tm-expand]')){
      if(sort){
        descending=sort!==sortBy||!descending;
        sortBy=sort;
      }else expanded=!expanded;
      set();
      box.querySelector(sort?'[data-tm-sort="'+sort+'"]':'[data-tm-expand]')?.focus({preventScroll:true});
      return;
    }
    const b=e.target.closest('[data-tm-period]');
    if(b){set(b.dataset.tmPeriod);box.querySelector('[data-tm-period][aria-pressed=true]')?.focus({preventScroll:true})}
  };
  let start;
  box.onpointerdown=e=>{
    if(!e.isPrimary||e.target.closest('button,summary,a'))return;
    start={x:e.clientX,y:e.clientY,id:e.pointerId};
  };
  box.onpointercancel=()=>{start=null};
  box.onpointerup=e=>{
    if(start?.id!==e.pointerId)return;
    const x=Math.abs(e.clientX-start.x),y=Math.abs(e.clientY-start.y);
    start=null;
    if(x>32&&x>y*1.4)set(period==='D'?'W':'D');
  };
}
if(typeof module!=='undefined'&&module.exports)module.exports={periods,rolling,publicRows,flowCard,rotation};
else {window.renderTodayMarket=renderTodayMarket;window.renderTodayHighlights=highlights}
})();
