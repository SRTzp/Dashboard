"""Offline WebKit test for the shared Today event inbox and highlight cards."""
from plan_handoff import webkit_fixture, fixture, doc_c, plan_card, sync_playwright


def check(pw, width):
    cards = {"p": plan_card("ABC", 70, 64, px=71, pxDate="2020-01-01", ready=True, track="ladder")}
    browser, _, page, _, errors, _ = fixture.launch(
        webkit_fixture(pw, width < 760), width, 844 if width < 760 else 960,
        doc=doc_c(), cards=cards, clean=True)
    try:
        page.set_default_timeout(4500)
        page.evaluate("""()=>{
          wcMarketData=()=>['AAA','BBB','CCC','DDD','XLK'].map((sym,i)=>({
            id:'test|'+sym,day:'2026-12-29',sym,name:sym,kind:i===4?'flow':'b',
            title:'Test '+sym,why:'Reason '+sym,values:i===4?[[99,99],[101,102]]:[80,91]}));
          switchTab('today');td3SetMode('d');
        }""")
        page.wait_for_timeout(650)
        page.evaluate("todayChanges.sync()")
        find = page.locator
        events = find('.tm-event')
        badge = find('.wcTrigger b')
        dialog = find('#todayChangesDialog')
        assert events.count() == 3 and badge.inner_text() == '5'
        events.first.click()
        assert dialog.is_visible() and 'Reason AAA' in dialog.inner_text()
        assert dialog.locator('.wcChart svg').count() == 1
        assert badge.inner_text() == '4'
        dialog.locator('.x').click()
        find('.wcTrigger').click()
        assert 'AAA' not in dialog.inner_text()
        dialog.locator('[data-group="Watchlist"]').click()
        assert dialog.locator('[data-id]').count() == 3
        dialog.locator('[data-id]').first.click()
        assert 'Reason BBB' in dialog.inner_text()
        assert find('.tm-event.seen').count() == 2
        dialog.locator('[data-read]').click()
        assert dialog.locator('[data-id]').count() == 2
        dialog.locator('[data-inbox]').click()
        dialog.locator('[data-clear]').click()
        dialog.locator('[data-done]').click()
        page.evaluate('()=>{todayChanges.reset();todayChanges.sync()}')
        assert badge.count() == 0 and find('.tm-event.seen').count() == 3
        find('.tm-more').click()
        dialog.locator('[data-id]').filter(has_text='XLK').click()
        assert 'Reason XLK' in dialog.inner_text() and 'Open Flow' in dialog.inner_text()
        assert dialog.locator('.wcChart svg').count() == 1
        assert dialog.evaluate('el=>el.scrollWidth<=el.clientWidth+1')
        dialog.locator('.x').click()
        page.evaluate("""()=>{
          myLoaded=true;myErr=null;myUnsubUid=uid;
          myList=['AMD','SHOP','NOC','ZETA','STALE','ABC','SNOOZE'].map((key,i)=>({
            subject:{key,type:'stock'},id:'my'+i,title:key+' idea',snoozeTo:i===6?'2099-01-01':null,
            scenarios:[{id:'A',kind:'pullback',lo:95,hi:100}]}));
          nt1bLevelPx=m=>({v:[99,97,101,102,98,99,99][+m.id.slice(2)],at:thaiToday(),src:'close',old:m.subject.key==='STALE'});
          wcMarketData=()=>['CRWD','META','AVGO','KYMR','NTAP','PLTR','CNC','VEON','ABC'].map((sym,i)=>({
            id:'lite|'+sym,day:thaiToday(),sym,name:sym,kind:i===0?'c':i<3?'cross':'d',
            title:'Test '+sym,why:'Reason '+sym,values:[80,91]}));
          todayChanges.sync();
        }""")
        assert badge.inner_text()=='12', (badge.inner_text(),events.all_text_contents())
        assert events.count()==3 and [t.split(' ·')[0] for t in events.all_text_contents()]==['AMD','SHOP','CRWD']
        assert find('.tm-level.hit').count()==2
        host=find('[data-tm-highlights]')
        before=host.bounding_box()
        find('.tm-more').click()
        assert dialog.locator('[data-id]').count()==12
        assert dialog.evaluate('el=>el.scrollWidth<=el.clientWidth+1')
        rect=dialog.bounding_box()
        assert abs((rect['x']+rect['width']-width) if width>=760 else (rect['y']+rect['height']-844))<3,rect
        dialog.locator('[data-id]').last.click()
        assert 'Reason VEON' in dialog.inner_text() and badge.inner_text()=='11'
        dialog.locator('.x').click()
        assert abs(host.bounding_box()['height']-before['height'])<1
        find('.wcTrigger').click()
        dialog.locator('[data-group="My Ideas"]').click()
        assert dialog.locator('[data-id]').count()==4
        dialog.locator('[data-id]').first.click()
        assert 'AMD idea' in dialog.inner_text() and badge.inner_text()=='10'
        dialog.locator('.x').click()
        page.evaluate('todayChanges.sync()')
        assert 'AMD' in find('.tm-event.seen').first.inner_text()
        assert badge.inner_text()=='10'
        page.evaluate("""()=>{
          nt1bLevelPx=m=>({v:98,at:thaiToday(),src:'close',old:m.subject.key==='STALE'});
          rs2.asOf=thaiToday();rs2.rows=[{t:'AMD',c:98,cl20:[105,104,101,98]}];
          todayChanges.sync();
        }""")
        assert find('.tm-level.hit').count()==3
        assert 'สำคัญอีก 1' in find('.tm-more').inner_text()
        events.first.click()
        assert 'Closing price' in dialog.inner_text(), dialog.inner_text()
        dialog.locator('.x').click()
        page.evaluate("""()=>{
          myList[0].invLevel=99;
          todayChanges.sync();
        }""")
        assert 'ผิดเงื่อนไข' in events.first.inner_text()
        page.evaluate("""()=>{
          myList=[];wcMarketData=()=>['AAA','BBB'].map(sym=>({
            id:sym,day:thaiToday(),sym,name:sym,kind:'d',title:'New Leader',why:sym}));
          todayChanges.sync();
        }""")
        assert events.count()==2 and find('.tm-more').count()==0
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
        assert not errors, errors
        print('PASS',width,'12 events · 3 preview · shared inbox · height',before['height'],flush=True)
    finally:
        browser.close()


if __name__ == '__main__':
    with sync_playwright() as pw:
        for width in (390, 1440, 375, 1024):
            check(pw, width)
