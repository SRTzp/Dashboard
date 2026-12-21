// One measurement per call. Keep screenshots and navigation in the host runner.
({name,topInset,bottomInset,phone,stage})=>{
  const failures=[], rect=e=>e.getBoundingClientRect(), q=s=>document.querySelector(s);
  const check=(ok,msg)=>{if(!ok) failures.push(name+' '+msg)};
  if(stage){
    const button='button.entryDots[data-entry-id="held"]';
    const list=[...document.querySelectorAll(stage==='sheet'?'.entrySheet[open] .entryLine i':button+' i')];
    check(list.length===3,stage+' count '+list.length);
    check(list.filter(x=>x.classList.contains('empty')).length===2,stage+' unfilled dots');
    for(const el of list){
      const {width:w,height:h}=rect(el);
      check(w===7 && h===7,stage+' '+el.className+' '+w+'x'+h);
    }
    if(stage==='entries' && q(button)){
      const box=rect(q(button)), min=phone?44:25;
      check(box.width>=min && box.height>=min,'entry target '+box.width+'x'+box.height);
    }
    if(stage==='sheet'){
      const sheet=q('.entrySheet[open]');
      check(sheet && sheet.scrollWidth<=sheet.clientWidth+1,'sheet width');
    }
    return failures;
  }
  const top=rect(q('#mainWrap > .topbar')), tab=q('#tab'+name), nav=rect(q('#tabsMain'));
  check(tab.offsetWidth>0 && tab.offsetHeight>0,'content');
  check(top.top>=topInset-1,'unsafe top');
  check(top.top<=topInset+16,'extra top gap '+top.top);
  check(top.bottom<=rect(tab).top+1,'overlap '+Math.round(top.bottom-rect(tab).top));
  check(document.documentElement.scrollWidth<=innerWidth+1,'page width');
  const brand=rect(q('.topbar .brand')), accounts=rect(q('#acSw'));
  check(brand.right<=accounts.left+1,'account overlap');
  if(phone){
    check(Math.abs(nav.bottom-innerHeight)<2,'nav');
    check(rect(q('#tabBtn'+name)).top>=nav.top-1,'nav buttons');
  }else{
    check(nav.top>=top.top-1 && nav.bottom<=top.bottom+1,'desktop navigation');
    check(brand.right<=nav.left+1 && nav.right<=accounts.left+1,'desktop header controls');
  }
  for(const btn of document.querySelectorAll('#tabsMain .tabbtn')){
    const r=rect(btn);
    check(r.left>=-1 && r.right<=innerWidth+1 && r.height>0,btn.id);
    if(phone) check(r.height>=44 && r.bottom<=innerHeight-bottomInset+1,btn.id+' safe area');
  }
  return failures;
}
