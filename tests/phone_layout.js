// Executed inside the offline fixture. Test the current UI, not the legacy TD6 view.
async function auditPhone(phoneInset){
  const failures=[], rect=e=>e.getBoundingClientRect(), q=s=>document.querySelector(s);
  const pause=()=>new Promise(resolve=>setTimeout(resolve,220));
  const check=(ok,name)=>{if(!ok)failures.push(name)};
  const dots=(sel,name)=>{
    const list=[...document.querySelectorAll(sel)];
    check(list.length===3,name+' count '+list.length);
    for(const el of list){
      const {width:w,height:h}=rect(el);
      check(w===7 && h===7,name+' '+el.className+' '+w+'x'+h);
    }
  };
  const pages=[];
  for(const name of ['Today','Plan','Flow','Watch','Journal','Mix']){
    q('#tabBtn'+name).click();
    await pause();
    window.scrollTo(0,0);
    await pause();
    const top=rect(q('#mainWrap > .topbar')), tab=q('#tab'+name);
    const nav=rect(q('#tabsMain'));
    const label=name==='Mix'?'Port':name;
    check(tab.offsetWidth>0 && tab.offsetHeight>0,label+' content');
    check(top.top>=phoneInset-1,label+' unsafe top');
    check(top.top<=phoneInset+16,label+' extra top gap '+top.top);
    check(top.bottom<=rect(tab).top+1,label+' overlap '+Math.round(top.bottom-rect(tab).top));
    check(document.documentElement.scrollWidth<=innerWidth+1,label+' page width');
    check(Math.abs(nav.bottom-innerHeight)<2,label+' nav');
    check(rect(q('#tabBtn'+name)).top>=nav.top-1,label+' nav buttons');
    const brand=rect(q('.topbar .brand')), accounts=rect(q('#acSw'));
    check(brand.right<=accounts.left+1,label+' account overlap');
    for(const btn of document.querySelectorAll('#tabsMain .tabbtn')){
      const r=rect(btn);
      check(r.left>=-1 && r.right<=innerWidth+1 && r.height>=44,label+' '+btn.id);
    }
    if(window.savePhoneView) await window.savePhoneView(label);
    if(name==='Today'){
      const key='button.entryDots[data-entry-id="held"]';
      if(!q(key)){q('[data-td6d-head="comp"]')?.click();await pause()}
      const b=q(key);
      dots(key+' i','Today');
      if(b){
        check(rect(b).width>=44 && rect(b).height>=44,'entry touch');
        if(window.savePhoneView){
          b.scrollIntoView({block:'center'});await pause();
          await window.savePhoneView('entries');
        }
        b.click();await pause();
        dots('.entrySheet[open] .entryLine i','sheet');
        q('.entrySheet[open]')?.close();
      }
    }
    pages.push(label);
  }
  q('#tabBtnToday').click();
  return {pages,failures};
}
