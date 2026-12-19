"""Exercise both Sony pages in the existing Pages smoke-test browser."""
from pathlib import Path


def assert_pilot(browser, url, root: Path):
    for prefix, lang in (('', 'en'), ('hi/', 'hi')):
        route = prefix + 'tvs/sony-k-55xr35m2/'
        actual_size = (root / route / 'index.html').stat().st_size
        assert actual_size < 60_000, (route, actual_size)
        for width in (390, 768, 1440):
            page = browser.new_page(viewport={'width': width, 'height': 900})
            errors = []
            page.on('pageerror', lambda error: errors.append(str(error)))
            page.set_default_timeout(6000)
            page.goto(url + route, wait_until='domcontentloaded')
            assert page.locator('meta[name=robots]').get_attribute('content') == 'noindex,follow'
            assert page.locator('.tv-home h1').count() == 1
            assert page.locator('.tv-home .more').count() == 8
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
            for image in page.locator('img.diagram').all():
                image.scroll_into_view_if_needed()
                image.evaluate('el => el.decode()')
                assert image.evaluate('el => el.naturalWidth > 0')

            def calculate(name, fields=None):
                f = page.locator(f'[data-plan="{name}"]')
                for field, number in (fields or {}).items():
                    f.locator(f'[name="{field}"]').fill(str(number))
                f.locator('[type=submit]').click()
                return f.locator('output')

            seat = calculate('distance', {'distance': 7})
            assert '7.45' in seat.inner_text(), seat.inner_text()
            assert '2,041.12' in calculate('energy').inner_text()
            cost = calculate('cost', dict(tv=70000, delivery=0, mount=500, labour=0,
                                          cables=0, protect=0, fees=0))
            assert '80,705.6' in cost.inner_text(), cost.inner_text()
            assert calculate('energy', {'hours': 20}).get_attribute('data-status') == 'no'
            assert not cost.inner_text()
            assert calculate('light').inner_text()
            page.locator('[name=flicker]').select_option('y')
            assert calculate('voltage').get_attribute('data-status') == 'no'
            dims = dict(w=1100, d=1400, h=2000, liftDoor=800, liftHigh=1900, door=750, high=1950)
            page.locator('[name=turn]').select_option('no')
            assert calculate('delivery',dims).get_attribute('data-status') == 'yes'
            assert calculate('delivery',{'door':150}).get_attribute('data-status') == 'no'
            page.locator(f'a[href="#{lang}-installed"]').click()
            form = page.locator('.installed-cost')
            for field, n in [('a','60000'), ('f','60800'), ('fx','0')]:
                form.locator(f'[name={field}]').fill(n)
            form.locator('[type=submit]').click()
            assert '₹800' in form.locator('output').inner_text()
            form.locator('[name=ax]').fill('1200')
            form.locator('[type=submit]').click()
            assert '₹400' in form.locator('output').inner_text()
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
            if width == 390:
                page.goto(url + prefix + 'tvs/tools/delivery/', wait_until='domcontentloaded')
                page.locator('[name=box]').select_option(label='K-75XR35M2')
                page.locator('[name=turn]').select_option('no')
                assert calculate('delivery',dims).get_attribute('data-status') == 'no'
                for tool, option, code in [('pc','144','55C6K'), ('gaming','four','K-55XR35M2')]:
                    page.goto(url + prefix + 'tvs/tools/' + tool + '/', wait_until='domcontentloaded')
                    page.locator('[name=need]').select_option(option)
                    visible = page.locator('tr[data-checks]:visible')
                    assert visible.count() == 1 and code in visible.inner_text()
            assert not errors, errors
            print('PASS Sony home checks', lang, width, actual_size, 'bytes')
            page.close()

        static = browser.new_page(java_script_enabled=False, viewport={'width':390,'height':844})
        for slug in ('delivery','distance','energy','gaming','install','light','pc','voltage'):
            static.goto(url + prefix + 'tvs/tools/' + slug + '/', wait_until='domcontentloaded')
            assert static.locator('tbody tr:visible').count(), slug
            assert static.evaluate('document.documentElement.scrollWidth <= innerWidth'), slug
            assert not static.locator('.plan:visible').count()
        static.close()
