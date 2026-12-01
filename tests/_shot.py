import sys, os
sys.path.insert(0, os.path.expanduser("~/Dashboard-vs1/tests"))
from playwright.sync_api import sync_playwright
from re1d_common import js, launch
import lrf_side as S_
import run_tests_lrf as LF
import lr5b_common as JC
OUT = os.environ["OUT"]
with sync_playwright() as pw:
    b, page, ce, pe = launch(pw, 1440, 900, c=LF.cards_today())
    LF.today(page); page.screenshot(path=OUT+"/today.png"); b.close()
    import lr5_common as C
    b, page, pe = C.open_watch(pw, 1440, 900)
    js(page, "()=>{ switchTab('watch'); wlSetView('wl'); }"); page.wait_for_timeout(700); page.screenshot(path=OUT+"/mom.png")
    b.close()
    import rs2a_common as R
    b, page, pe, ce = R.open_screen(pw, 1440, 900); page.screenshot(path=OUT+"/screen.png"); b.close()
