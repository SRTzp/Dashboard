"""Compact Screen browser journey with mocked Firestore only."""
from playwright.sync_api import sync_playwright, expect
import rs2a_common as C


def check(pw, width):
    rows = C.rows()
    for k in range(7):
        rows.append(dict(rows[0], t='SLAB' if not k else 'CHIP%d' % k,
                         r=98-k, cl20=[176, 180, 182.4]))
    browser, page, errors, _ = C.open_screen(pw, width, 844, data=rows)
    try:
        page.set_default_timeout(6000)
        watch = page.locator('#tabWatch .v491-watch-reference')
        mobile = width < 1024
        detail = watch.locator('dialog[open]' if mobile else 'aside')
        def fits():
            assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
            assert watch.locator('section').evaluate('e=>e.scrollWidth<=e.clientWidth+1')
        watch.get_by_role('button', name='Industries', exact=True).click()
        fits()
        watch.locator('[data-industry][data-key="Semiconductors"]').click()
        expect(detail).to_contain_text('Semiconductors')
        expect(detail).to_contain_text('9 / 9')
        detail.get_by_role('button', name='ดูหุ้นที่ผ่านทั้ง', exact=False).click()
        expect(watch.locator('[data-rs2-row]')).to_have_count(9)
        fits()
        watch.locator('[data-rs2-row][data-sym="SLAB"]').click()
        expect(detail).to_contain_text('SLAB')
        expect(detail.locator('svg.breadthLine')).to_have_count(1)
        expect(detail).not_to_contain_text('ดูหุ้นที่ผ่านทั้ง')
        detail.get_by_role('button', name='Semiconductors ›').click()
        expect(watch.locator('[data-industry][aria-current=true]')).to_have_attribute('data-key','Semiconductors')
        for name in ['Emerging','Pullback','RS ≥ 90','Leaders']:
            watch.get_by_role('button',name=name,exact=True).click()
            fits()
        assert not errors, errors
        print('PASS Watch industry drilldown', width)
    finally:
        browser.close()


if __name__ == '__main__':
    with sync_playwright() as pw:
        for width in (1440, 390, 1024, 360):
            check(pw, width)
