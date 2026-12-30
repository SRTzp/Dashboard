"""Exercise the real Focus renderer with a mix of short, long and stale quotes."""
from plan_handoff import webkit_fixture, fixture, doc_c, sync_playwright


def check(pw, width):
    b,_,page,_,errors,_=fixture.launch(webkit_fixture(pw,width<760),width,844 if width<760 else 960,
                                     doc=doc_c(),cards={},clean=True)
    try:
        page.set_default_timeout(5000)
        page.evaluate("""()=>{
          switchTab('today');td3SetMode('d');
          const host=document.createElement('div');
          host.id='focusFixture';
          host.style.cssText='position:fixed;bottom:65px;left:10px;width:min(355px,calc(100% - 20px));z-index:9000';
          document.body.append(host);
          const rows=[
            {symbol:'GOOGL',stage:'holding',status:'normal',sl:250,entry:279,last:285.55},
            {symbol:'TIGHT',stage:'holding',status:'normal',sl:278.99,entry:279,last:285.55,target:279.01},
            {symbol:'NVDA',stage:'holding',status:'near',last:46},
            {symbol:'AMD',stage:'ready',status:'normal',closeToEntry:true,last:49},
            {symbol:'SHORT',stage:'holding',status:'near',short:true,sl:55,last:54,target:40},
            {symbol:'STALE',stage:'ready',status:'review',last:null,asOf:'ตรวจราคา · 2026-10-02'},
            {symbol:'BLOCK',stage:'ready',status:'review',last:49,blocked:true,closeToEntry:true}
          ].map((x,id)=>({id,account:'Main',strategy:'Momentum Stock',entry:50,sl:45,qty:10,size:500,
            currency:'$',time:'09:42',asOf:'2026-12-29',action:{label:'Review Plan'},...x}));
          function draw(selected){
            renderTodayFocus(host,{rows,queue:rows,selected,phone:innerWidth<760,onSelect:draw});
          }
          draw(rows[0]);
        }""")
        page.wait_for_timeout(250)
        card=page.locator('#focusFixture .tfCard')
        slide=card.locator('.tfPage').nth(1)
        baseline=card.bounding_box()
        for wanted in ['quiet','quiet','stop','entry','stop','quiet','quiet','quiet']:
            assert slide.evaluate("""el=>{
              const box=e=>e.getBoundingClientRect(), mid=e=>box(e).left+box(e).width/2;
              const labels=[...el.querySelectorAll('.tfLevels span')];
              const ticks=el.querySelectorAll('.tfRail i:not(.tfNow)');
              if(el.querySelector('.tfSymbol').textContent.includes('GOOGL')){
                const fill=labels.find(e=>e.textContent.includes('Fill 279'));
                if(!fill||Math.abs(mid(fill)-mid(ticks[1]))>1||box(fill).right>=mid(el.querySelector('.tfNow')))return false;
              }
              return labels.every((e,i)=>box(e).left>=box(el).left && box(e).right<=box(el).right &&
                (!i||box(e).left>=box(labels[i-1]).right+5));
            }""")
            assert slide.get_attribute('data-emphasis')==wanted
            assert abs(card.bounding_box()['y']-baseline['y'])<0.5
            assert abs(card.bounding_box()['height']-baseline['height'])<0.5
            if wanted!='quiet':
                assert slide.locator('.tfRail em').bounding_box()['width']>0
            else:
                assert not slide.locator('.tfRail em').count()
            if width<760:
                card.evaluate('''c=>{
                  for(const [name,x] of [['touchstart',250],['touchmove',180],['touchend',90]]){
                    const point={clientX:x,clientY:320,identifier:1}
                    c.dispatchEvent(Object.assign(new Event(name,{cancelable:true,bubbles:true}),
                      {touches:name==='touchend'?[]:[point],changedTouches:[point]}))
                  }
                }''')
                page.wait_for_timeout(240)
            else:
                card.locator('.tfNav button').last.click()
        assert not errors,errors
        print('PASS',width,'shift < 0.5 px',flush=True)
    finally:
        b.close()


if __name__=='__main__':
    with sync_playwright() as pw:
        for width in (390,1440,375,1024):
            check(pw,width)
