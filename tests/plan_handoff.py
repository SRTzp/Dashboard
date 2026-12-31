"""Offline WebKit lifecycle with a synthetic account pair and mock Firestore."""
from types import SimpleNamespace
from playwright.sync_api import sync_playwright
import lib_phase39 as fixture
from re1c_common import doc_c
from re1d_common import plan_card, no_overflow


def webkit_fixture(pw, mobile):
    # The shared launcher expects a chromium-shaped object. Keep its DB and routes.
    def launch(**_):
        browser = pw.webkit.launch(headless=True)
        new_context = browser.new_context
        browser.new_context = lambda **opts: new_context(
            is_mobile=mobile, has_touch=mobile, **opts)
        return browser
    return SimpleNamespace(chromium=SimpleNamespace(launch=launch))


def seed(page):
    fixture.seed(page, ['users','testuid','watchlist','ABC'], {
        'ticker':'ABC','market':'US','ladder_watch':True,
        'src':{'from':'screen','preset':'leaders','r12':95},
        'my_thesis':{'why':'Initial','exit':'Break'},'hw':{'entry':70,'stop':64}})


def check(pw, width):
    cards = {
        'family': plan_card('ABC',80,74,px=80,ready=True,acct='fam',track='ladder'),
        'old': dict(plan_card('OLD',55,50,acct='fam'),strategy='L',
                    ladder={'levels':[{'px':55,'status':'wait'}],'sl':50})}
    b,_,p,_,errors,dialogs = fixture.launch(webkit_fixture(pw,width<600), width,
        844 if width<600 else 900, doc=doc_c(),cards=cards,clean=True,extra=seed)
    p.set_default_timeout(4500)
    js=p.evaluate
    try:
        assert js("""()=>{
          switchTab('watch');deWatchPlan('ABC');
          const f=document.getElementById('deDraft');
          dePlanSubmit(f);
          return [coreEl('cnEntry').value,coreEl('cnStop').value,coreNew.acct];
        }""")==['70','64','main']
        js("coreNewSave()")
        p.wait_for_function("coreCardsList.some(c=>c.acct==='main'&&c.ticker==='ABC')")
        js("()=>{switchTab('today');td3SetMode('d')}")
        for acct,owners in [('', ['fam','fam','main']),('fam',['fam','fam']),('main',['main'])]:
            js("a=>todayBookSelect(a)",acct)
            got=js("""()=>Array.from(document.querySelectorAll(
              '[data-td6b-cards] [data-today-owner]'),r=>r.dataset.todayOwner).sort()""")
            assert got==owners,(width,acct,got,errors)
            assert no_overflow(p)
        js("""()=>{
          const c=coreCardsList.find(x=>x.acct==='main'&&x.ticker==='ABC');
          wlItemOf('ABC').my_thesis.why='At fill';
          coreBuy1Open(c.id);coreEl('cbPx').value='71';coreEl('cbQty').value='10';
          coreBuy1Save();
        }""")
        p.wait_for_function("coreCardsList.some(c=>c.acct==='main'&&c.status==='open')")
        assert js("""()=>{
          const t=getBook('main').trades.find(t=>t.sym==='ABC');
          return [t.entry,t.plannedEntry,t.qty,t.planOrigin.thesis.why,
            t.planOrigin.fillThesis.why,t.planOrigin.screen.r12];
        }""")==[71,70,10,'Initial','At fill',95]
        for qty,price,total in [(4,75,4),(6,80,10)]:
            got=js("""([qty,price])=>{
              wlItemOf('ABC').my_thesis.why='Later edit';
              const t=getBook('main').trades.find(t=>t.sym==='ABC'&&t.status==='open');
              openClosePos(t.id,'main');
              document.getElementById('cpQty').value=qty;
              document.getElementById('cpExitPrice').value=price;
              confirmClosePos();
              LR5.per='all';LR5.port='all';
              return lr5Collect().filter(x=>x.sym==='ABC').map(x=>
                [x.acct,x.qty,x.thesis?.why,x.plannedEntry,x.entry,x.legs.length]);
            }""",[qty,price])
            assert got==[['main',total,'Initial',70,71,1 if total==4 else 2]],(got,errors,dialogs)
            assert js("""()=>{todayBookSelect('');
              return Array.from(document.querySelectorAll('[data-td6b-cards] [data-today-owner]'),
                r=>[r.dataset.todayOwner,r.dataset.v491State]).sort()
            }""")==([['fam','plan'],['fam','plan']]+([['main','hold']] if total==4 else []))
        assert js("coreEff(coreCardsList.find(c=>c.acct==='main')).kind")=='closed'
        assert js("coreCardsList.find(c=>c.id==='family').status")=='plan'
        # An unentered setup goes to Not Taken, never to realized P&L.
        js("""()=>{
          wlItems.push({ticker:'XYZ',market:'US',my_thesis:{why:'Trend',exit:'Break'}});
          pb2={stock:true,acct:'main',tk:'XYZ',zone:'40 – 45',ema:true,
               acts:[mp3Actions(true)[0][0]],sx1:true};
          mp3StockSave();
        }""")
        p.wait_for_function("coreCardsList.some(c=>c.ticker==='XYZ'&&c.planOrigin?.stage==='setup')")
        js("""()=>{
          const c=coreCardsList.find(c=>c.ticker==='XYZ');
          re4Open(c.id,'plan',null,'missed');
          coreEl('cxNote').value='Unfilled';re4Go();
        }""")
        p.wait_for_function("lr5NotTaken().some(r=>r.sym==='XYZ'&&r.reason==='missed'&&r.acct==='main')")
        assert js("!lr5Collect().some(x=>x.sym==='XYZ')&&!bdItems().some(x=>x.sym==='XYZ')")
        # Cancelling the idea editor must not leak the idea into the next plan.
        # Persist the fixture so a listener refresh cannot erase a local-only idea.
        js("""()=>myCol().doc('local-idea').set({subject:{type:'stock',key:'ABC'},level:71,invLevel:66})""")
        p.wait_for_function("myList.some(m=>m.id==='local-idea')")
        assert js("""()=>{
          nt1bMakePlan('local-idea');
          const id=coreNew.sourceIdea?.id;
          coreSheetClose();
          coreNewOpen('main',{ticker:'ABC'});
          return [id,coreNew.sourceIdea?.id||null];
        }""")==['local-idea',None]
        js("""()=>{
          coreSheetClose();
          nt1bMakePlan('local-idea');
          coreNewSave();
        }""")
        p.wait_for_function("""()=>coreCardsList.some(c=>c.planOrigin?.ideaId==='local-idea' &&
          myList.some(m=>m.id==='local-idea'&&m.planId===c.id))""")
        assert not errors and not dialogs,(errors,dialogs)
        print('PASS WebKit',width,'Watch → Plan → Both/Family/Main → Fill → Partial/Full → Journal')
    finally:
        b.close()


if __name__=='__main__':
    with sync_playwright() as pw:
        for width in (390,1440):
            check(pw,width)
