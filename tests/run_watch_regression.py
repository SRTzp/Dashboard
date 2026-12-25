"""Run all Watch suites against an isolated copy of the current local dashboard."""
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
import os
import shutil
import subprocess
import sys
import tempfile
import time

ROOT = Path(__file__).resolve().parents[1]
# 04-watch engine map, plus Screen, research and touch coverage.
SUITES = """cp1 hf10 hw2 ic1 lr5a lt2 mv1 nt1 nt2 nt2c phase20 phase35 phase363
phase364 phase365 phase370 phase_cg1 qa3f1 rs2d td6a wc1 wc2 wc3 wl2
rs2a rs2a2 rs2a3 rs2b""".split()
BROWSER = [f'run_tests_{s}.py' for s in SUITES] + [
    'watch_export.py', 'watch_industries.py', 'watch_research_browser.py', 'phone_watch_touch.py']
OFFLINE = ['rs2_selftest.py', 'watch_research_test.py', 'watch_industries.cjs',
           'watch_phase2.cjs', 'dashboard_views.cjs', 'idea_rays.cjs', 'what_changed.cjs']


def preflight():
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        for engine in (pw.chromium, pw.webkit):
            browser = engine.launch()
            try:
                page = browser.new_page()
                page.set_content('<h1>Ready</h1>')
                if page.locator('h1').inner_text() != 'Ready':
                    raise RuntimeError(engine.name + ' page failed')
            finally:
                browser.close()
            print(engine.name, 'ready', flush=True)


def main():
    offline = sys.argv[1:] == ['--offline']
    if sys.argv[1:] and not offline:
        sys.exit('Usage: python3 tests/run_watch_regression.py [--offline]')
    suites = OFFLINE if offline else OFFLINE + BROWSER
    for name in suites:
        if not (ROOT / 'tests' / name).is_file():
            sys.exit('Missing suite: ' + name)
    if not shutil.which('node'):
        sys.exit('Node.js not found on PATH')
    out = Path(tempfile.mkdtemp(prefix='Dashboard-Watch-'))
    print('Results:', out, flush=True)
    if not offline:
        try:
            preflight()
        except Exception as error:
            (out / 'preflight.log').write_text(str(error))
            sys.exit(f'Browser startup blocked. No suites started. See {out}/preflight.log')
    env = os.environ.copy()
    for key in 'E2E1_ONLY HW2_ONLY HF3_PARTS HF5_PARTS LR3_PARTS PV1_PARTS UX3_PARTS FS3_SIZES WL1W TW1W IPH1_NOAUDIT ENGINES INDEX_HTML_V3ON'.split():
        env.pop(key, None)
    for key in ('WATCH_SHOTS', 'PHONE_SHOTS'):
        (out / key).mkdir()
        env[key] = str(out / key)
    (out / 'logs').mkdir()
    with tempfile.TemporaryDirectory(prefix='watch-copy-') as temp:
        app = Path(temp) / 'app'
        shutil.copytree(ROOT, app, ignore=shutil.ignore_patterns('.git', '__pycache__', '.env*', '.venv'))
        def run(name):
            log = out / 'logs' / (name + '.log')
            start = time.monotonic()
            cmd = ['node' if name.endswith('.cjs') else sys.executable, name]
            with log.open('w') as stream:
                try:
                    rc = subprocess.run(cmd, cwd=app / 'tests', env=env, timeout=900,
                                        stdout=stream, stderr=subprocess.STDOUT).returncode
                except subprocess.TimeoutExpired:
                    stream.write('FAIL timeout after 900 seconds\n')
                    rc = 124
            if not rc and any(line.startswith('FAIL') for line in log.read_text(errors='replace').splitlines()):
                rc = 1
            return name, rc, round(time.monotonic() - start)

        failed = []
        with (out / 'summary.tsv').open('w') as report, ThreadPoolExecutor(max_workers=3) as pool:
            jobs = [pool.submit(run, name) for name in suites]
            for job in as_completed(jobs):
                name, rc, seconds = job.result()
                print(name, rc, seconds, sep='\t', file=report, flush=True)
                print('FAIL' if rc else 'PASS', name, str(seconds)+'s', flush=True)
                if rc:
                    failed.append(name)
    print(f'Watch {"offline" if offline else "regression"}: {len(suites)-len(failed)}/{len(suites)} passed')
    if failed:
        print('Failed:', ', '.join(failed))
    print('Results:', out)
    return int(bool(failed))


if __name__ == '__main__':
    sys.exit(main())
