"""Quick checks for the seven Dec 24 failures. Does not replace full regression."""
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
import subprocess
import sys
import tempfile
from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
CASES = ('pv1', 'lr4', 'nt1', 'rx1', 'sx1', 'risk', 'watch-copy')


def watch_copy(pw):
    import run_tests_e2e1 as suite
    import run_tests_phase374 as fixtures
    for w in (390, 1440):
        browser, page, _, errors = suite.crawl_seed(pw, w)
        try:
            suite.restore_features(page, 'orders.legacy', 'nav.planTab', 'flow.sharedCaption')
            fixtures.put_wl(page, {'AAPL': fixtures.wl_doc('AAPL')})
            page.evaluate("""()=>{switchTab('watch');wl1Trk='winner';wl5Filter='all';
                              wl5Q='';wl5FullSym='';hwSym='';wlSetView('wl')}""")
            page.locator('#tabWatch .dePageMenu summary').first.wait_for(state='visible', timeout=5000)
            for query in ('', 'ZZZZZZ'):
                page.evaluate("q=>{wl5Q=q;renderWatchlist()}", query)
                count = page.locator('#tabWatch small.watchHeadingCount').inner_text(timeout=3000)
                suite.check(f'{w} exact stock count',count == ('0 ตัว' if query else '1 ตัว'),count)
                labels = suite.E.thai_scan(page, 'Watch')
                suite.check(f'{w} Watch labels {query!r}', not labels, labels)
            suite.check(f'{w} Watch errors', not errors, errors)
        finally:
            browser.close()


def run_case(case, *, verify_only=False):
    # lib_phase38 reads argv[1] at import time as an optional dashboard path.
    import lib_phase39 as fixture
    expected = HERE.parent / "index.html"
    actual = Path(fixture.INDEX).resolve()
    if actual != expected or not actual.is_file():
        raise RuntimeError(f"{case}: invalid dashboard path {actual}")
    if verify_only:
        print(case, actual)
        return 0
    fixture.TD6B_LEGACY = case in ('pv1','nt1','rx1','watch-copy')
    import re1d_common as harness
    with sync_playwright() as pw:
        if case == 'pv1':
            import run_tests_pv1
            run_tests_pv1.partB(pw,390,844)
        elif case == 'lr4':
            import run_tests_lr4
            for w,h in ((390,844),(360,780),(1440,900)):
                run_tests_lr4.run(pw,w,h)
        elif case == 'nt1':
            import run_tests_nt1
            for w,h in ((390,844),(360,740)):
                run_tests_nt1.run_phone(pw,w,h)
        elif case == 'rx1':
            import run_tests_rx1
            run_tests_rx1.part_a(pw,390)
        elif case == 'sx1':
            import focus_v2
            focus_v2.run(pw,390)
        elif case == 'risk':
            import phone_layout
            errors=phone_layout.run(pw,430,932,59,34)
            harness.check('WebKit 430 layout',not errors,errors)
        elif case == 'watch-copy':
            watch_copy(pw)
        else:
            raise ValueError(case)
    if case != 'sx1' and not harness.results:
        raise RuntimeError('No checks recorded')
    return int(any(not ok for _,ok,_ in harness.results))


def main():
    if len(sys.argv)>1:
        args = sys.argv[1:]
        del sys.argv[1:]
        if args == ['--verify-paths']:
            for case in CASES:
                subprocess.run([sys.executable, str(Path(__file__).resolve()), case, '--path-only'],
                               cwd=HERE, check=True)
            return 0
        if args[0] not in CASES or args[1:] not in ([], ['--path-only']):
            raise SystemExit('Invalid diagnostic arguments')
        return run_case(args[0], verify_only=bool(args[1:]))
    with sync_playwright() as pw:
        for engine in (pw.chromium,pw.webkit):
            try:
                engine.launch().close()
            except Exception as e:
                print(engine.name, 'could not start:',str(e).splitlines()[0])
                return 2
    logs = Path(tempfile.mkdtemp(prefix='dashboard-check.'))
    print('Focused checks only · logs',logs,flush=True)
    def run(name):
        path=logs/(name+'.log')
        with path.open('w') as out:
            try:
                result=subprocess.run([sys.executable,'-u',str(Path(__file__).resolve()),name],
                                      cwd=HERE,stdout=out,stderr=subprocess.STDOUT,timeout=600)
            except subprocess.TimeoutExpired:
                print('TIMEOUT',file=out)
                return False
        return result.returncode==0 and not any(x.startswith('FAIL') for x in path.read_text().splitlines())
    passed=0
    with ThreadPoolExecutor(max_workers=3) as pool:
        tasks={pool.submit(run,n):n for n in CASES}
        for task in as_completed(tasks):
            ok=task.result()
            passed+=int(ok)
            print('PASS' if ok else 'FAIL',tasks[task],flush=True)
    print(f'Focused checks {passed}/{len(CASES)} · logs {logs}')
    return int(passed!=len(CASES))


if __name__=='__main__':
    sys.exit(main())
