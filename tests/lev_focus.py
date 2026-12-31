"""Offline WebKit quotes for both Focus layouts. No real accounts or network quotes."""
from plan_handoff import webkit_fixture, fixture, sync_playwright, no_overflow, doc_c
from focus_v2 import open_plan
from playwright.sync_api import expect

def check(pw,width):
    b,_,p,_,errors,_=fixture.launch(webkit_fixture(pw,width<760),width,844 if width<760 else 960,
        doc=doc_c(),cards={},clean=True)
    try:
        p.set_default_timeout(5500)
        js=p.evaluate
        js("""()=>{
          v491Parking.set('plan.fullPicker');v491Parking.set('nav.planTab');
          switchTab('today');td3SetMode('d');
          const orig=window.fetch;
          window.fetch=async(url,...rest)=>{
            const gold=String(url).includes('gold-api');
            if(!gold&&!String(url).includes('coinbase'))return orig(url,...rest);
            if(window.failQuote)return {ok:false};
            const at=new Date(Date.now()-(window.oldQuote?180000:0)).toISOString();
            return {ok:true,json:async()=>gold?{price:2340.1267,symbol:'XAU',currency:'USD',updatedAt:at}:{price:'90000',time:at}};
          };
          window.oldQuote=true;
        }""")
        x=open_plan(p,'XAUUSD','2330-2350')
        btc=open_plan(p,'BTCUSD','89500-90500')
        js("id=>sat7dWrite('satIdeas',id,{pb_acct:'fam',bias:'Short'})",x)
        p.wait_for_timeout(400)
        js("()=>{todayRefresh(true);levLive.schedule()}")
        focus=p.locator('.tfPage').nth(1)
        for key,asset,price in [(x,'XAUUSD','2,340.13'),(btc,'BTCUSD','90,000.00')]:
            p.locator(f'[data-today-id="{key}"] .ftPick').click()
            expect(focus).to_contain_text(price)
            expect(focus).to_contain_text('Stale')
            expect(focus).to_contain_text('Zone')
            expect(focus.locator('.tfStale')).to_have_count(1)
            assert abs(focus.locator('.tfStale').evaluate('el=>parseFloat(el.style.left)')-(50.59549 if key==x else 50))<0.01
            assert not js("asset=>levLive.quoteFresh(asset)",asset)
            assert not js("()=>levLive.priority().length")
        js("()=>{window.oldQuote=false;levLive.reset();levLive.schedule()}")
        expect(focus.locator('.tfNow')).to_have_count(1)
        expect(focus).to_contain_text('Coinbase')
        assert no_overflow(p)
        js("""id=>{window.failQuote=true;levLive.reset();levLive.schedule();
            sat7dWrite('satIdeas',id,{sx1_zone:''})}""",x)
        p.wait_for_timeout(600)
        js("()=>todayRefresh(true)")
        p.locator(f'[data-today-id="{x}"] .ftPick').click()
        expect(focus).to_contain_text('Stale')
        expect(focus).not_to_contain_text('Zone')
        js("()=>{window.failQuote=false;levLive.reset();levLive.schedule()}")
        expect(focus).to_contain_text('Gold API')
        expect(focus).to_contain_text('2,340.13')
        expect(focus).not_to_contain_text('Stale')
        assert js("()=>levLive.quoteFresh('XAU')")
        assert no_overflow(p) and not errors,errors
        print('PASS',width,focus.inner_text())
    finally:
        b.close()

if __name__=='__main__':
    with sync_playwright() as pw:
        for width in [390,1440]:check(pw,width)
