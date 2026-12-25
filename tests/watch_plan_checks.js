// Run only with mock-firebase and a seeded two-account Watch preview.
async function watchPlanChecks(){
  if(!window.firebase?.__mockDb)throw Error('Requires mock Firebase');
  const passed=[];
  const check=(v,msg)=>{if(!v)throw Error(msg);passed.push(msg)};
  const draft=()=>document.getElementById('deDraft');
  const input=(el,v,evt='input')=>{el.value=v;el.dispatchEvent(new Event(evt,{bubbles:true}))};
  const button=f=>f.querySelector('.primary');
  const waitCard=async ticker=>{
    for(let i=0;i<50;i++){
      const c=deWatchPosition(ticker,'main');
      if(c)return c;
      await new Promise(r=>setTimeout(r,20));
    }
    throw Error('Missing '+ticker);
  };
  const f=draft(), el=f.elements;
  check(f.scrollWidth<=f.clientWidth+1,'form fits');
  check(el.entry.value==='176'&&el.stop.value==='168'&&el.symbol.value==='NVDA','entry & stop');
  check(f.querySelector('summary').textContent.includes('170–178'),'zone');
  check(!deWatchPosition('nvda','main')&&deWatchPosition('NVDA','fam')?.plan.entry===174,'isolation');
  const auto=()=>!f.querySelector('.watchAuto').hidden;
  const size=el.shares.valueAsNumber;
  check(size>0&&auto(),'auto number');
  input(el.stop,'150');
  check(el.shares.valueAsNumber<size&&auto(),'auto resized');
  input(el.stop,'168');
  input(el.shares,'30');
  input(el.stop,'167');
  check(!auto()&&el.shares.value==='30','manual retained');
  input(el.stop,'168');
  input(el.shares,'');
  check(auto()&&el.shares.valueAsNumber===size,'clear restores auto');
  input(el.shares,'999999');
  check(button(f).disabled,'size blocked');
  input(el.account,'fam','change');
  check(button(f).textContent.includes('Open existing')&&f.querySelector('.deCore').hidden,'family duplicate');
  input(el.account,'main','change');
  check(!button(f).disabled&&el.strategy.value==='D'&&el.shares.valueAsNumber===size&&auto(),'return main');
  input(el.shares,'50');
  check(f.textContent.includes('13,200'),'preview risk');
  button(f).click();
  check(coreNew.ps1Last?.qty===50&&coreNew.ps1Last.riskMoney===13200,'review size');
  const shares=coreEl('cnShares');
  input(shares,'');
  check(shares.valueAsNumber===size||+shares.value===size,'review auto restored');
  check(!coreNew.ps1Last.watchShares,'auto is not a manual lock');
  input(shares,'50');
  const extra={...deWatchPosition('NVDA','fam'),id:'mock-remote',acct:'main'};
  coreCardsList.push(extra);
  try{
    coreNewSave();
    check(coreEl('cnSave')?.disabled&&coreEl('cnGoto'),'late duplicate');
    bdDraftSave();
    check(coreEl('cnDraft')?.disabled&&coreNew,'draft blocked');
  }finally{coreCardsList.splice(coreCardsList.indexOf(extra),1)}
  coreNewIn();
  coreNewSave();
  const card=await waitCard('NVDA');
  check(card.plan.ps1.qty===50&&card.plan.ps1.riskMoney===13200,'saved size');
  coreNewOpen('main',{id:card.id,mode:'editw'});
  check(coreNew.ps1Last?.qty===50,'edit size');
  coreSheetClose();
  const zoneOnly=deWatchSeed({ticker:'NONE',buyZone:{lo:10,hi:12},hw:{trigger:'EMA 50'},my_thesis:{exit:'Down 8%'}});
  check(!zoneOnly.entry&&!zoneOnly.stop,'no inferred prices');
  switchTab('watch');wlSetView('wl');wl1TrkSet('winner');
  deWatchPlan('APP');
  const g=draft(), a=g.elements;
  check(a.strategy.value==='S'&&a.low.value==='85'&&a.high.value==='90'&&a.reason.value==='range','stock setup');
  input(a.account,'fam','change');input(a.account,'main','change');
  check(a.reason.value==='range'&&a.strategy.value==='S','setup retained');
  button(g).click();
  const saved=await waitCard('APP');
  check(saved.s1&&saved.sx1_zone==='85 – 90'&&!saved.plan.entry,'stage one');
  check(coreCardsList.filter(c=>c.acct==='main'&&c.ticker==='NVDA').length===1,'single main');
  return passed;
}
