"""Offline recovery rehearsal. Optional schema-4 input stays in the isolated mock."""
import copy
import json
import os
from pathlib import Path
from playwright.sync_api import sync_playwright
from run_tests_phase19 import launch, flagged_doc


def rehearsal(pw, width, backup=None, first=False):
    browser, context, page, _, errors, _ = launch(pw, width, 844, flagged_doc(), webkit=True)
    context.set_offline(True)
    page.set_default_timeout(6000)
    ev = page.evaluate
    try:
        ev('window.bkIsMac=()=>false')
        if backup:
            text = Path(backup).read_text()
        else:
            text = ev('(async()=> (await bkBuild()).json)()')
        source = json.loads(text)
        uid = source['_meta']['uid']
        doc = copy.deepcopy(source['doc'])
        assert len(doc['accounts']) == 2
        lost = doc['accounts'].pop(0 if first else 1)
        key = lost['id']
        keep = doc['accounts'][0]['id']
        del doc['books'][key]
        doc['activeAccount'] = keep
        doc['books'][keep]['settings']['testPreserve'] = 'newer'
        ev("""async ([owner, doc])=>{
          await auth.signOut()
          window.__MOCK_UID=owner
          firebase.__mockDb.__seedDoc(['users',owner],doc)
          await auth.signInWithEmailAndPassword('mock@example.com','mock')
        }""",[uid,doc])
        page.wait_for_function('stateFromServer && acctList.length===1 && !pendingLocalWrite')
        # Allow normal sign-in migrations (e.g. flowShared) to settle BEFORE the snapshot.
        page.wait_for_timeout(1500)
        page.wait_for_function('!pendingLocalWrite && !bookSession.saving && !dirtyBooks.size')
        ev("""()=>{window.readMock=()=>firebase.__mockDb.__getDoc(['users',uid])
             window.original=readMock();window.__dl=[]}""")
        def preview(raw):
            return ev("""async ([text,key])=>{
              bkRsClose();bkRestoreLast=null
              if(!await bkRestoreLoad(text,'offline.json'))return 'rejected'
              window.row=Array.from(bkRs.el.querySelectorAll('[data-bk]')).find(i=>i.dataset.bk==='acct:'+key)
              return row.disabled?'disabled':row.checked?'selected':'available'
            }""",[raw,key])
        def confirm():
            ev("""async()=>{row.checked=true;document.querySelector('#bkRsConfirm').value=BK_RS_WORD;await bkRestoreRun()}""")
        if not backup:
            other=ev("""async s=>{const o=JSON.parse(s);o._meta.uid='other'
                    o._meta.sha256=await bkChecksum(o);return JSON.stringify(o)}""",text)
            assert preview(other)=='disabled'
            assert preview(text)=='available'
            ev("row.checked=true;bkRestoreRun()")
            assert ev("!bkRestoreLast && !__dl.length")
            ev("firebase.__mockDb.__denyPath(['users',uid,'stockNotes'])")
            confirm()
            assert ev('!bkRestoreLast && !__dl.length && acctList.length===1')
            ev("firebase.__mockDb.__allowPath(['users',uid,'stockNotes'])")
            ev("firebase.__mockDb.__denyPath(['users',uid])")
            confirm()
            assert ev('!bkRestoreLast && acctList.length===1 && JSON.stringify(readMock())===JSON.stringify(original)')
            ev("firebase.__mockDb.__allowPath(['users',uid])")
            ev("""key=>{const d=readMock();d.books[key]={settings:{},trades:[]}
                 firebase.__mockDb.__seedDoc(['users',uid],d)}""",key)
            confirm()
            assert ev("!bkRestoreLast && acctList.length===1")
            ev("firebase.__mockDb.__seedDoc(['users',uid],original);window.__dl=[]")
        assert preview(text)=='available'
        assert ev('JSON.stringify(readMock())===JSON.stringify(original)')
        assert ev("row.closest('label').innerText.includes('สร้างบัญชี') && row.closest('.bkRs').scrollWidth<=row.closest('.bkRs').clientWidth+1")
        page.locator('.bkRsRow input').nth(0 if first else 1).check()
        page.fill('#bkRsConfirm','กู้คืน')
        page.click('#bkRsGo')
        page.wait_for_function('!!bkRestoreLast || !!document.querySelector("#bkRsMsg")?.textContent.includes("ไม่สำเร็จ")')
        assert ev("!!bkRestoreLast"),ev("document.querySelector('#bkRsMsg')?.textContent.slice(0,60)")
        page.wait_for_function("acctList.length===2 && !pendingLocalWrite")
        assert ev("""async ([key,keep,text])=>{
          const b=JSON.parse(text), d=readMock()
          const safety=JSON.parse(__dl[0].json)
          const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b)
          return bkRestoreLast['acct:'+key]?.ok===1 && __dl.length===1 &&
            safety._meta.sha256===await bkChecksum(safety) && !safety.doc.books[key] &&
            same(d.books[keep],original.books[keep]) && same(d.accounts[0],original.accounts[0]) &&
            d.activeAccount===keep && acctActive===keep && d.accounts.length===2 &&
            d.accounts[1].id===key && d.accounts[1].name===b.doc.accounts.find(a=>a.id===key).name &&
            same(d.books[key],cl2aStripLegacy(b.doc.books[key])) &&
            getBook(key).trades.length===d.books[key].trades.length
        }""",[key,keep,text])
        assert preview(text)=='available'
        assert ev("row.closest('label').innerText.includes('เขียนทับ') && acctList.length===2")
        ev("""async()=>{bkRsClose();await auth.signOut();await auth.signInWithEmailAndPassword('mock@example.com','mock')}""")
        page.wait_for_function('stateFromServer && acctList.length===2')
        assert ev("([key,keep])=>acctActive===keep && getBook(keep).settings.testPreserve==='newer' && getBook(key).trades.length===readMock().books[key].trades.length",[key,keep])
        assert not errors
        print('PASS',width,'local copy' if backup else 'synthetic','first' if first else 'second')
    finally:
        browser.close()


if __name__=='__main__':
    with sync_playwright() as pw:
        for width in [390,1440,320,430]:
            rehearsal(pw,width,first=width in [320,1440])
        if os.getenv('REHEARSAL_FILE'):
            for width in [390,1440]:
                rehearsal(pw,width,os.environ['REHEARSAL_FILE'])
                rehearsal(pw,width,os.environ['REHEARSAL_FILE'],first=True)
