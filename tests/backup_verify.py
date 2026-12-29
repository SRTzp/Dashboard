"""Focused offline Backup settings and login isolation tests."""
import json
from playwright.sync_api import sync_playwright
from run_tests_phase19 import launch, flagged_doc
import backup_v4


def exercise(pw, width):
    browser, _, p, _, errors, dialogs = launch(pw, width, 844, flagged_doc(), webkit=True)
    p.set_default_timeout(5000)
    ev = p.evaluate
    try:
        ev("""()=>{
          window.bkIsMac=()=>false;
          localStorage.removeItem(bkStatusKey('request'));
          localStorage.setItem('bkLastBackupAt',Date.now());
          localStorage.setItem('bkSnoozeUntil',Date.now()+1e6);
          openSystemSettings();
          document.querySelector('#bkVerify').closest('details').open=true
        }""")
        assert ev('bkDue()&&!bkSnoozed()&&!bkStatus("verified")')
        ev('bkCheck()')
        assert ev('__dl.length===0')
        if width==1440:
            ev('window.bkIsMac=()=>true')
            ev('bkCheck()')
            ev('bkCheck()')
            assert ev('__dl.length===1')
        else:
            assert ev('exportBackupNow(true)')
        raw = ev('__dl.at(-1).json')
        assert ev('!bkDue() && !bkStatus("verified")')
        assert 'Unverified' in p.inner_text('#bkLastHint')
        ev('window.beforeOps=__ops.length; window.beforeDb=JSON.stringify(firebase.__mockDb.__dump())')

        def choose(text, expected):
            with p.expect_file_chooser() as fc:
                p.click('#bkVerify')
            fc.value.set_files(dict(name='backup.json', mimeType='application/json', buffer=text.encode()))
            p.wait_for_function("s=>document.getElementById('bkVerifyResult').textContent.includes(s)", arg=expected)

        choose(raw, 'File verified')
        saved = ev('bkStatus("verified")')
        assert saved['digest'] == json.loads(raw)['_meta']['sha256']
        assert ev("""()=>{const b=document.querySelector('#bkVerify').closest('details')
                      return b.scrollWidth<=b.clientWidth+1 && !bkRs}""")
        choose('{"private":"secret"', 'Invalid')
        assert 'secret' not in p.inner_text('#bkVerifyResult')
        for key, value, expected in [('uid','another','login'),('partial',['prices'],'incomplete'),
                                     ('sha256','0'*64,'integrity'),('schema',3,'Older formats')]:
            obj = json.loads(raw)
            obj['_meta'][key] = value
            choose(json.dumps(obj), expected)
        assert ev('bkStatus("verified")') == saved
        assert ev('!bkRs && __ops.length===beforeOps && JSON.stringify(firebase.__mockDb.__dump())===beforeDb')
        assert ev('exportBackupNow(true)')
        assert 'Unverified' in p.inner_text('#bkLastHint')
        ev('bkDismiss()')
        assert ev('bkSnoozed()')
        ev("""()=>{ window.__oldDigest=bkStatus("verified").digest; window.realChecksum=bkChecksum; bkChecksum=()=>new Promise(resolve=>window.finishCheck=resolve) }""")
        choose(raw,'Checking file')
        p.wait_for_function('!!window.finishCheck')
        ev("""async doc=>{
          await auth.signOut()
          window.__MOCK_UID='other'
          firebase.__mockDb.__seedDoc(['users','other'],doc)
          await auth.signInWithEmailAndPassword('other@example.com','mock')
          window.finishCheck(window.__oldDigest)
          bkChecksum=window.realChecksum
        }""", flagged_doc())
        p.wait_for_function('uid==="other" && stateFromServer')
        assert ev('bkDue()&&!bkSnoozed()&&!bkStatus("verified")')
        assert ev("['bkSummary','bkVerifyResult','bkLastHint'].every(id=>!document.getElementById(id).textContent)")
        ev("openSystemSettings();document.querySelector('#bkVerify').closest('details').open=true")
        choose(raw,'login')
        assert ev('!bkStatus("verified")')
        if width==1440:
            ev('bkCheck()')
            assert ev('__dl.length===3 && !bkDue() && !bkSnoozed()')
            assert json.loads(ev('__dl.at(-1).json'))['_meta']['uid']=='other'
        ev("async()=>{await auth.signOut();window.__MOCK_UID='testuid';await auth.signInWithEmailAndPassword('test@example.com','mock')}")
        p.wait_for_function('uid==="testuid" && stateFromServer')
        assert ev('!bkDue()&&bkSnoozed()')
        assert ev('bkStatus("verified")')==saved
        assert not errors and not dialogs,(errors,dialogs)
        print('PASS WebKit',width,'file integrity, read only, login switch, status')
    finally:
        browser.close()


if __name__ == '__main__':
    with sync_playwright() as pw:
        for w in [390,1440,320,430]:
            exercise(pw,w)
        def check(name,ok,detail=''):
            assert ok,(name,detail)
            print('PASS',name)
        backup_v4.exercise(pw,launch,flagged_doc,check)
