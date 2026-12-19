import os
from playwright.sync_api import sync_playwright
from pathlib import Path
import sys
base=Path(sys.argv[1]).resolve()
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path=os.getenv('CHROMIUM_EXECUTABLE'),args=['--no-sandbox'])
    for width in (390,1440):
        for lang in ('en','hi'):
            locale='hi/' if lang=='hi' else ''
            page=browser.new_page(viewport={'width':width,'height':900})
            page.goto((base / locale / 'tvs/sony-k-55xr35m2/index.html').as_uri())
            page.locator(f'a[href="#{lang}-installed"]').click()
            assert page.url.endswith(f'#{lang}-installed')
            form=page.locator('.installed-cost')
            for field,val in [('a','60000'),('f','60800'),('fx','0')]:
                form.locator(f'[name={field}]').fill(val)
            form.locator('[type=submit]').click()
            assert '₹800' in form.locator('output').inner_text()
            assert ('winner' if lang=='en' else 'पक्की नहीं') in form.locator('output').inner_text()
            form.locator('[name=ax]').fill('800')
            form.locator('[type=submit]').click()
            assert ('Installed totals tie' if lang=='en' else 'कुल खर्च बराबर') in form.locator('output').inner_text()
            form.locator('[name=ax]').fill('1200')
            form.locator('[type=submit]').click()
            assert ('Flipkart costs ₹400 less' if lang=='en' else 'Flipkart लगने के बाद ₹400 सस्ता') in form.locator('output').inner_text()
            form.locator('[type=reset]').click()
            assert not form.locator('output').inner_text()
            assert not form.locator('[name=a]').input_value()
            assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
            assert page.locator('[name=a]').bounding_box()['height']>=44
            print(lang,width,'pass')
            page.close()
    browser.close()
