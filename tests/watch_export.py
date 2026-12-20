"""Export the filtered, sorted Screen or a subset using offline data."""
from playwright.sync_api import sync_playwright, expect
import rs2a_common as C


def check(pw, width):
    browser, page, errors, _ = C.open_screen(pw, width, 844)
    try:
        page.set_default_timeout(4000)
        export = page.locator("[data-rs2-export]")
        dialog = page.locator(".tv-export")
        page.get_by_role("button", name="Pullback", exact=True).click()
        page.locator('[data-rs2-th="rs"]').click()
        tickers = page.locator("[data-rs2-row]").evaluate_all("nodes=>nodes.map(n=>n.dataset.sym)")
        assert len(tickers) >= 3
        data = {r["t"]: r for r in C.rows()}
        symbols = [data[t]["e"] + ":" + t.replace("-", ".") for t in tickers]
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        for subset in (False, True):
            export.click()
            expect(dialog).to_be_visible()
            items = dialog.locator("[data-tv-symbol]")
            expect(items).to_have_count(len(symbols))
            save = dialog.locator("[data-rs2-dl]")
            if subset:
                dialog.locator("[data-tv-all]").uncheck()
                expect(save).to_be_disabled()
                items.nth(2).check()
                items.first.check()
            with page.expect_download() as event:
                save.click()
            file = event.value
            assert file.suggested_filename.endswith(".txt")
            expected = [symbols[0], symbols[2]] if subset else symbols
            assert file.path().read_text() == ",".join(expected)
            expect(dialog).to_have_count(0)
            assert page.locator("[data-rs2-exported]").evaluate(
                "el=>el.getBoundingClientRect().right <= innerWidth && el.scrollWidth <= el.clientWidth + 1")
        export.click()
        page.keyboard.press("Escape")
        expect(dialog).to_have_count(0)
        assert not errors, errors
        print("PASS", width)
    finally:
        browser.close()


if __name__ == "__main__":
    with sync_playwright() as pw:
        for width in (1440, 390, 320):
            check(pw, width)
