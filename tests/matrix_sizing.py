"""Offline WebKit resize checks with 7 setups, 5 ready and 18 holdings."""
from plan_handoff import webkit_fixture, fixture, doc_c, plan_card, no_overflow, sync_playwright


def run(pw):
    cards,doc={},doc_c()
    for i in range(30):
        acct='main' if i%2 else 'fam'
        key=f'matrix{i}'
        sym=f'S{i:02}.BK'
        card=plan_card(sym,125,110,acct=acct,market='TH',track='ladder',ready=True,px=130)
        if i<7:
            card.update(s1=True,plan={},track='winner',sx1_zone='120-125')
        elif i>=12:
            lot=dict(n=1,qty=200,px=125,stop=110,date='2026-09-22')
            card.update(status='open',trade_id=key,stop=110,lots=[lot])
            doc['books'][acct]['trades'].append(dict(id=key,date=lot['date'],sym=sym,port='core',
                status='open',cur='THB',bias='Long',entry=125,qty=200,sl=110,sl0=110,mult=1))
        cards[key]=card
    browser,_,p,_,errors,_=fixture.launch(webkit_fixture(pw,False),1440,960,doc=doc,cards=cards,clean=True)
    try:
        p.evaluate("()=>{switchTab('today');td3SetMode('d')}")
        p.wait_for_timeout(650)
        for width in [1440,1051,1050,760,759,390,375,320,1440]:
            p.set_viewport_size(dict(width=width,height=900))
            p.wait_for_timeout(1200)
            if width<760:
                expand=p.get_by_text('Expand All',exact=True)
                if expand.is_visible():expand.click()
            m=p.locator('.ftActive .matrix')
            data=m.evaluate("""m=>{
                const rect=e=>e.getBoundingClientRect();
                const heads=[...m.querySelectorAll('.phasehead')].map(rect);
                const cells=[...m.querySelectorAll('.day-stage')];
                const focus=rect(document.querySelector('.tfCard'));
                return {labels:[...m.querySelectorAll('.phasehead small')].map(s=>+s.textContent),
                    widths:heads.map(h=>h.width),height:m.offsetHeight,
                    focusHeight:focus.height, fitsHeight:m.scrollHeight<=m.clientHeight+1,
                    right:focus.left>=rect(m).right-1,
                    aligned:cells.every((c,i)=>Math.abs(rect(c).left-heads[1+i%3].left)<1),
                    fits:[m,...cells,...m.querySelectorAll('.ftPick')].every(c=>c.scrollWidth<=c.clientWidth+1)}
            }""")
            print(width,data,flush=True)
            assert data['labels']==[7,5,18] and data['aligned'] and data['fits'] and no_overflow(p)
            if width in [375,390]:
                assert data['widths'][3]>=137
            assert data['right']==(width>=760)
            assert p.locator('.ftPick:visible').count()==30
            assert data['fitsHeight']
            if width>=760:
                assert data['height']>=data['focusHeight']-1
            if width==760:
                assert data['height']>data['focusHeight']
        assert not errors,errors
    finally:
        browser.close()


def sparse(pw):
    cards={'one':plan_card('ABC',70,64,px=70,ready=True,acct='main',track='ladder')}
    browser,_,p,_,errors,_=fixture.launch(webkit_fixture(pw,False),1440,960,doc=doc_c(),cards=cards,clean=True)
    try:
        p.evaluate("()=>{switchTab('today');td3SetMode('d')}")
        for width in [1440,760,390,1440]:
            p.set_viewport_size(dict(width=width,height=900))
            p.wait_for_timeout(750)
            m=p.locator('.ftActive .matrix')
            dims=m.evaluate('''m=>{
                const f=document.querySelector('.tfCard');
                if(!f)return [m.offsetHeight,0];
                return [m.offsetHeight,f.offsetHeight];
            }''')
            print('Sparse',width,dims,flush=True)
            if width>=760:
                assert dims[1]>0 and abs(dims[0]-dims[1])<=1
            assert no_overflow(p)
        assert not errors,errors
    finally:
        browser.close()


if __name__=='__main__':
    with sync_playwright() as pw:
        sparse(pw)
        run(pw)
