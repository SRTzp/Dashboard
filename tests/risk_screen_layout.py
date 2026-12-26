"""Offline Mac and iPhone layout smoke tests. No account or network access."""
import json
import re
import subprocess
from pathlib import Path
from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parents[1]
source = (root / 'index.html').read_text()
styles = '\n'.join(re.findall(r'<style(?:\s[^>]*)?>.*?</style>', source, re.S|re.I))

def section(start, end):
    pos = source.index('function '+start+'(')
    return source[pos:source.index('function '+end+'(', pos)]

close_form = source[source.index('<div class="overlay" id="closePosOverlay">'):source.index('<!-- ===== Settings modal')].replace('class="overlay"','class="overlay show"')
close_code = source[source.index('const PRODUCTS ='):source.index('function sat7dBrokerOpts')] + '\n'.join(
    section(*pair) for pair in [('lr5cIsFut','portLeg'),('tradeCur','portCapTHB'),
        ('realizedPnlOf','re1CostsRecorded'),('re1CloseCostsRead','re1Toast')])
close_code += source[source.index('let closePosId ='):source.index('/* ── 7E-2b-2',source.index('let closePosId ='))]
close_code += """
const trade={id:1,status:'open',port:'satB',sym:'GOZ26',entry:900,qty:4,mult:1,bias:'Long',openedAt:'2026-12-20'},
      book={trades:[trade],settings:{}}, getBook=()=>book, coreCardsList=[],satAssetCfg=()=>({}),tdSettings=()=>({}),
      thaiToday=()=>'2026-12-25',re1CostsOn=()=>false,fmt2=String,fmtPnl0=String,pnlCls=()=>'',
      lr5CaptureFx=()=>{},bdTradeSnap=()=>{},saveBook=()=>{},render=()=>{};
closePosId=1;closePosAcct='main';cpOpened=cpSignature(trade,null);
"""

code = '\n'.join(section(*pair) for pair in [
    ('lr2Mood','lr2Moves'), ('v491FlowTape','bdMacroHtml'),
    ('wrPrice','wrData'), ('screenLine','screenWeeks'), ('screenBusiness','v491WatchScreenCard')])
code += """
const escHtml=val=>String(val).replaceAll('&','&amp;').replaceAll('"','&quot;'),bdE=escHtml;
const rm1Eff=()=>({r:{known:true,equity:'red',credit:'red'},pc:60,sma:'SMA 20/50'});
const RiskEngine={compFactor:()=>.75},Calc={pbQuarterOf:()=>'2026Q4'};
const uid='mock', rs2={asOf:'2026-12-24',at:1},wlItemOf=()=>null,rs2Px=String;
const dates=Array.from({length:260},(_,i)=>new Date(Date.parse(rs2.asOf)-(259-i)*86400000).toISOString().slice(0,10));
const history={dates,closes:dates.map((_,i)=>100+i),volumes:dates.map((_,i)=>i===156?null:1000000)};
const row={t:'TEST',c:359,cl20:history.closes.slice(-20),chartPart:0},db={};
const output=[];
for(const w of [1440,390,430]){
  globalThis.innerWidth=w;
  const key=screenPackKey(row);
  screenPacks.set(key,null);
  const loading=screenClose(row),quickLoading=screenQuick(row);
  screenPacks.set(key,{TEST:history});
  const snapshot=screenBusiness(row,{profile:{description:'Software and infrastructure. '.repeat(12)},
    financial:{quarters:[{end:'2026-09-30',epsYoY:25,salesYoY:-10,margin:55.6}]}});
  const gapCloses=dates.map((_,i)=>i<130?10:100+i%2);
  const gap=wrPrice({ticker:'GAP',market:'US',screenLineOnly:true,
    screenMarket:{...history,asOf:rs2.asOf,closes:gapCloses}},false,130,true);
  output.push({w,gap,snapshot,loading,quickLoading,quick:screenQuick(row),chart:screenClose(row),
      today:tdRegimeVerdict({mockHeading:true}),flow:v491FlowTape()});
}
console.log(JSON.stringify(output));
"""
# Exercise the form handlers even on hosts where browser launch is unavailable.
subprocess.run(['node'],input=close_code+'''
const elements={cpExitDate:{value:'2026-12-25',setAttribute(){}},cpExitPrice:{value:930,setAttribute(){}},cpQty:{setAttribute(){}},cpConfirmBtn:{style:{}},cpPreview:{}};
const document={getElementById:id=>elements[id]};
cpSetFraction(.5);
if(elements.cpQty.value!==2||!elements.cpPreview.innerHTML.includes('฿18000'))throw Error('GOZ26 preview');
elements.cpQty.value=5;cpRefresh();
if(!elements.cpConfirmBtn.disabled)throw Error('oversell');
''',text=True,check=True)
print('PASS close form preview and oversell guard',flush=True)
cases=json.loads(subprocess.check_output(['node'],input=code,text=True))
for case in cases:
    assert 'data-rg-label="Risk-off"' in case['today']
    assert 'lr4-dot r"' in case['flow']
    assert all('Loading 6M' in case[k] and '20D' not in case[k] for k in ['loading','quickLoading'])
    assert 'data-sessions="130"' in case['quick']
    assert 'Estimated · 129/130 sessions' in case['chart'] and '≈ POC' in case['chart']
    assert 100<=float(re.search(r'POC \$([0-9.]+)',case['gap']).group(1))<=101
    assert 'data-price-style="close"' in case['chart']
    assert all(k in case['snapshot'] for k in ['<details>', '2026-09-30','+25%', '-10%', '55.6%'])
    print('PASS rendered markup',case['w'],flush=True)

actions = subprocess.check_output(['node',str(root/'tests/position_changes.js'),'--browser'],text=True)

cancel_form = source.split('<div class="overlay" id="cancelOverlay">',1)[1].split('<script>',1)[0]
cancel_form = '<div class="overlay" id="cancelOverlay">'+cancel_form

conflict_code = source[source.index("const hf6Fails = new Map()"):source.index("function hf6RepairSlots(")] + """
const bookSession={conflict:true};
let reviewCount=0;
function reviewBookConflict(){reviewCount++}
hf6Fail('book',Error('Trades changed on another device'),reviewBookConflict);
"""

def check_actions(browser,w):
    mobile=w<760
    page=browser.new_page(viewport={'width':w,'height':{1440:900,390:844,430:932}[w]},
                          is_mobile=mobile,has_touch=mobile)
    page.route('**/*',lambda route:route.abort())
    page.set_default_timeout(3500)
    errors=[]
    page.on('pageerror',lambda err:errors.append(str(err)))
    page.set_content('<!doctype html><meta name="viewport" content="width=device-width, initial-scale=1">'
                     +styles+cancel_form+'<div id="mainWrap" style="display:block!important"></div>')
    page.add_script_tag(content=actions)
    press=page.tap if mobile else page.click
    for start,update,selector in [("rxExit50Open('i')","trade.qty=.1","[data-rx-save]"),
                                  ("mt1Open('c')","stock.qty=20","[data-mt1-save]")]:
        page.evaluate(start)
        assert page.is_enabled(selector)
        page.evaluate(update)
        press(selector)
        assert page.is_visible('#csErr') and 'Reopen' in page.inner_text('#csErr')
        assert page.is_disabled(selector)
        assert page.evaluate('writes===0 && trade.qty===.1 && trade.sl===90 && stock.sl===90 && main.trades.length===2')
    page.evaluate("document.getElementById('mainWrap').innerHTML='';trade.status='plan';openCancelModal('t','main')")
    page.fill('#cancelNote','test')
    page.evaluate("trade.status='open'")
    press('#cancelSaveBtn')
    assert page.is_disabled('#cancelSaveBtn') and 'Reopen' in page.inner_text('#cancelErr')
    page.evaluate("document.getElementById('cancelOverlay').classList.remove('show')")
    for start,status in [('delTrade','plan'),('restoreCancelled','cancelled')]:
        page.evaluate(f"trade.status='{status}';{start}('t','main')")
        page.evaluate("trade.status='open'")
        press('[data-cl2-yes]')
        assert page.evaluate("writes===0 && main.trades[0]===trade && trade.status==='open'")
    page.evaluate("trade.qty=.4;idea.lastPx={v:120};re1SatStopOpen('i')")
    page.fill('#csStop','110')
    page.evaluate("idea.lastPx.v=105")
    press('#csSave')
    assert page.is_disabled('#csSave') and '105' in page.inner_text('#csErr')
    assert page.evaluate("writes===0 && trade.sl===90")
    page.evaluate("idea.accts.fam={trade_id:'t'};sat.acct='fam';re1SatStopOpen('i')")
    page.fill('#csStop','95')
    press('#csSave')
    assert page.evaluate("writes===1 && trade.sl===90 && fam.trades[0].sl===95")
    page.evaluate("sat.acct='main';idea.lastPx.v=120;window.leg={...trade,id:'leg',sl:108};satV3PyrOpenTrades=()=>[{accId:'main',trade:leg}];re1SatStopOpen('i')")
    page.fill('#csStop','96')
    press('#csSave')
    assert page.evaluate("writes===2 && trade.sl===96 && leg.sl===108")
    page.evaluate("rxExit50Open('i')")
    assert float(page.input_value('#rxQty'))==.2
    press('[data-rx-save]')
    page.evaluate('rxExit50Save()')
    assert page.evaluate('writes===3 && trade.qty===.2 && trade.sl===100 && leg.sl===108 && main.trades.length===3 && fam.trades[0].qty===3')
    page.evaluate("document.getElementById('mainWrap').innerHTML=''")
    page.add_script_tag(content=conflict_code)
    assert 'Trades changed' in page.inner_text('#hf6SaveBar')
    assert 'Review' in page.inner_text('[data-hf6-retry]')
    assert page.eval_on_selector('#hf6SaveBar','el=>el.scrollWidth<=el.clientWidth')
    press('[data-hf6-retry]')
    assert page.evaluate('reviewCount===1')
    assert not errors,errors
    page.close()
    print('PASS position changes and sync warning',w)

def check(browser,case):
    w=case['w']
    mobile=w<760
    page=browser.new_page(viewport={'width':w,'height':{1440:900,390:844,430:932}[w]},
                          is_mobile=mobile,has_touch=mobile)
    page.route('**/*',lambda route:route.abort())
    page.set_default_timeout(3500)
    def show(body):
        page.set_content('<!doctype html><meta name="viewport" content="width=device-width, initial-scale=1">'
                         +styles+'<div id="mainWrap" style="display:block!important">'+body+'</div>')
    show(close_form)
    page.add_script_tag(content=close_code)
    page.locator('#cpExitDate').fill('2026-12-25')
    page.locator('#cpExitPrice').fill('930')
    half=page.get_by_role('button',name='50%',exact=True)
    if mobile:half.tap()
    else:half.click()
    assert page.locator('#cpQty').input_value()=='2'
    preview=page.locator('#cpPreview')
    assert '฿18000' in preview.inner_text() and preview.evaluate('e=>e.scrollWidth<=e.clientWidth+1')
    page.locator('#cpQty').fill('5')
    assert page.locator('#cpConfirmBtn').is_disabled()
    for qty in ['1.5','2']:
        page.locator('#cpQty').fill(qty)
        assert page.locator('#cpConfirmBtn').is_disabled()==(qty=='1.5')
    for d in ['2026-12-19','2026-12-26','2026-12-25']:
        page.locator('#cpExitDate').fill(d)
        assert page.locator('#cpConfirmBtn').is_disabled()==(d!='2026-12-25')
    page.evaluate('confirmClosePos(); confirmClosePos()')
    assert page.evaluate('[trade.qty,book.trades.length]')==[2,2]
    page.evaluate('''() => {
        Object.assign(trade,{port:'core',sym:'ABC',qty:3,cur:'USD'});
        book.trades=[trade,{...trade,id:3,qty:7,entry:910}];
        coreCardsList.push({acct:'main',trade_id:1,acc_trade_id:3});
        cpOpened=cpSignature(trade,cpLinked(trade));
        document.getElementById('closePosOverlay').classList.add('show');
    }''')
    page.locator('#cpQty').fill('3')
    assert '3 base + 7 linked = 10 total' in preview.inner_text() and '$230' in preview.inner_text()
    assert preview.evaluate('e=>e.scrollWidth<=e.clientWidth+1')
    show('<div id="tabToday"><div class="v491-today page"><header class="dailyTools">'+case['today']+
         '</header></div></div><div id="tabFlow" class="flowAdaptive">'+case['flow']+'</div>')
    for sel in ('.market46 .d','[data-lr4-mood] .lr4-dot'):
        el=page.locator(sel)
        assert el.is_visible() and el.evaluate('e=>getComputedStyle(e).backgroundColor')=='rgb(255, 87, 87)',sel
    for sel in ('.v491-flow-size b','.v491-flow-size + button b'):
        assert page.locator(sel).evaluate('e=>getComputedStyle(e).color')=='rgb(255, 255, 255)',sel
    for key,q in [('loading','quickLoading'),('chart','quick')]:
        detail=('<dialog open class="v491-watch-dialog">'+case[key]+case['snapshot']+'</dialog>' if mobile else
                '<aside class="card desktop">'+case[key]+case['snapshot']+'</aside>')
        show('<div id="tabWatch"><div class="v491-watch-reference" data-rs2 data-rs2-view-on="stocks">'
             '<div class="grid g2"><section class="card"><div class="screen-entry"><button class="screenrow" data-rs2-row>'
             '<b>TEST</b><span class="screenQuick">'+case[q]+'</span><span class="screenPhoneQuote">$359</span>'
             '</button></div></section>'+detail+'</div></div></div>')
        for sel in ['.screenQuick', '.screenMetrics', '[data-screen-chart] .screenLoading' if key=='loading' else '.watchChart .vp']:
            el=page.locator(sel)
            assert el.is_visible() and el.evaluate('e=>e.scrollWidth<=e.clientWidth+1 && e.getBoundingClientRect().right<=innerWidth+1'),(w,sel)
        for opened in [True,False]:
            page.locator('.screenBusiness summary').click()
            assert page.locator('.screenBusiness details').evaluate('e=>e.open') == opened
            assert page.locator('.screenBusiness').evaluate('e=>e.scrollWidth<=e.clientWidth+1')
    show('<div id="tabWatch"><div class="v491-watch-reference"><div class="wr screenChart">'+case['gap']+'</div></div></div>')
    poc=page.locator('.pocInfo')
    assert poc.is_visible() and 100<=float(poc.inner_text().split('$')[1])<=101
    page.close()
    print('PASS browser layout',w)
    check_actions(browser,w)

failed=[]
with sync_playwright() as pw:
    for engine,group in [(pw.chromium,cases[:1]),(pw.webkit,cases[1:])]:
        try:
            browser=engine.launch()
            try:
                for case in group:check(browser,case)
            finally:browser.close()
        except Exception as exc:
            failed.append(engine.name+' '+str(exc).splitlines()[0])
if failed:raise SystemExit('\n'.join(failed))
