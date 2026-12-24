"""Choose stocks in Screen, then download exactly those rows in display order."""
from playwright.sync_api import sync_playwright, expect
import rs2a_common as C


def check(pw, width):
    browser, page, errors, _ = C.open_screen(pw, width, 844)
    try:
        page.set_default_timeout(4000)
        export = page.locator("[data-rs2-export]")
        all_rows = page.locator("[data-rs2-tick-all]")
        checks = page.locator("[data-rs2-tick]")
        page.get_by_role("button", name="Pullback", exact=True).click()
        if width < 760:
            toggle = page.locator("#tabWatch .screenModeToggle")
            expect(toggle).to_have_attribute("aria-expanded", "false")
            expect(checks.first).to_be_hidden()
            toggle.click()
            expect(toggle).to_have_attribute("aria-expanded", "true")
        expect(checks.first).to_be_visible()
        expect(export).to_be_disabled()
        first_y = checks.first.bounding_box()["y"]
        selected = page.evaluate("rs2.sel")
        checks.nth(2).check()
        checks.first.check()
        expect(export).to_have_text("↓ TradingView (2)")
        assert page.evaluate("rs2.sel") == selected
        assert page.locator("dialog[open]").count() == 0
        assert all_rows.evaluate("el=>el.indeterminate")
        page.locator('[data-rs2-th="rs"]').click()
        assert abs(checks.first.bounding_box()["y"] - first_y) < 1
        data = {r["t"]: r for r in C.rows()}
        for subset in (True, False):
            if not subset:
                all_rows.check()
                expect(all_rows).to_be_checked()
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
            tickers = page.locator("[data-rs2-tick]:checked").evaluate_all(
                "nodes=>nodes.map(n=>n.dataset.rs2Tick)")
            assert len(tickers) == (2 if subset else checks.count())
            assert checks.count() > 2
            with page.expect_download() as event:
                export.click()
            file = event.value
            assert file.suggested_filename.endswith(".txt")
            expected = [data[t]["e"] + ":" + t.replace("-", ".") for t in tickers]
            assert file.path().read_text() == ",".join(expected)
            assert page.locator("[data-rs2-exported]").evaluate(
                "el=>el.getBoundingClientRect().right <= innerWidth && el.scrollWidth <= el.clientWidth + 1")
        all_rows.uncheck()
        expect(export).to_be_disabled()
        checks.first.check()
        page.get_by_role("button", name="Emerging", exact=True).click()
        expect(export).to_be_disabled()
        assert not errors, errors
        print("PASS", width)
    finally:
        browser.close()


if __name__ == "__main__":
    with sync_playwright() as pw:
        for width in (1440, 390, 320):
            check(pw, width)
