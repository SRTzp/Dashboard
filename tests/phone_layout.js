// One measurement per call. Keep screenshots and navigation in the host runner.
({name,topInset,bottomInset,phone,stage})=>{
  const failures=[], rect=e=>e.getBoundingClientRect(), q=s=>document.querySelector(s);
  const check=(ok,msg)=>{if(!ok) failures.push(name+' '+msg)};
  if(stage){
    // Ignore hidden copies of the row, but always measure every dot inside the displayed button.
    let list;
    if(stage==='entries'){
      const buttons=[...document.querySelectorAll('#tabToday button.entryDots[data-entry-id="held"]')].filter(el=>{
        const box=rect(el);
        return box.width>0 && box.height>0 && getComputedStyle(el).visibility==='visible';
      });
      check(buttons.length===1,'visible entry targets '+buttons.length);
      if(!buttons.length) return failures;
      const box=rect(buttons[0]), min=phone?44:25;
      check(box.width>=min && box.height>=min,'entry target '+box.width+'x'+box.height);
      list=[...buttons[0].querySelectorAll('i')];
    }else{
      list=[...document.querySelectorAll('.entrySheet[open] .entryLine i')];
    }
    check(list.filter(x=>x.classList.contains('filled')).length===1,stage+' filled dots');
    check(list.length===3,stage+' count '+list.length);
    check(list.filter(x=>x.classList.contains('empty')).length===2,stage+' unfilled dots');
    for(const el of list){
      const {width:w,height:h}=rect(el);
      check(w===7 && h===7,stage+' '+el.className+' '+w+'x'+h);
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
  // Desktop keeps the account group visible. Phones retain page-specific headers.
  const compactHeader=!matchMedia('(min-width:960px) and (pointer:fine)').matches && ['Today','Flow','Watch'].includes(name);
  check((accounts.width>0)===!compactHeader,'account visibility');
  if(!compactHeader) check(brand.right<=accounts.left+1,'account overlap');
  if(phone){
    check(Math.abs(nav.bottom-innerHeight)<2,'nav');
    check(rect(q('#tabBtn'+name)).top>=nav.top-1,'nav buttons');
  }else{
    check(nav.top>=top.top-1 && nav.bottom<=top.bottom+1,'desktop navigation');
    check(brand.right<=nav.left+1 && nav.right<=(compactHeader?top.right:accounts.left)+1,'desktop header controls');
  }
  for(const btn of document.querySelectorAll('#tabsMain .tabbtn')){
    const r=rect(btn);
    check(r.left>=-1 && r.right<=innerWidth+1 && r.height>0,btn.id);
    if(phone) check(r.height>=44 && r.bottom<=innerHeight-bottomInset+1,btn.id+' safe area');
  }
  return failures;
}
