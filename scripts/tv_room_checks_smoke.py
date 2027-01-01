"""Exercise the seven existing TV routes against the built Pages artifact in Chromium."""

PAGES = {
    "tvs/": "#tv-watch", "hi/tvs/": "#tv-watch",
    "tvs/42-inch/": "#tv-desk", "tvs/how-to-choose/": "#tv-demo",
    "tvs/75-inch/": "#tv-lift", "hi/tvs/75-inch/": "#tv-lift",
    "hi/tvs/tv-size-calculator/": "#tv-angle",
}


def check_controls(page, path):
    hi = path.startswith("hi/")
    if path.endswith("75-inch/"):
        f = page.locator('form[data-room="lift"]')
        out = f.locator('output')
        for key, x in dict(door=85, doorH=198, cabin=135, depth=175, ceiling=210).items():
            f.locator(f'[name="{key}"]').fill(str(x))
        f.locator("button").click()
        assert "7 " in out.inner_text(), out.inner_text()
        f.locator('[name="depth"]').fill("183")
        assert ("बहुत कम" if hi else "Very little") in out.inner_text()
        f.locator('[name="depth"]').fill("210")
        assert "28 " in out.inner_text()
        f.locator('select').select_option("other")
        assert "28 " not in out.inner_text()
        for name, x in [("length", 190), ("high", 120), ("thick", 22)]:
            f.locator(f'[name="{name}"]').fill(str(x))
        assert "20 " in out.inner_text()
        f.locator('[name="door"]').fill("15")
        assert ("चौड़ाई" if hi else "opening width") in out.inner_text()
        f.locator('[name="door"]').fill("")
        assert "7 " not in out.inner_text()
        page.locator("#tv-75-choices summary").first.click()
    elif path.endswith("42-inch/"):
        f = page.locator('form[data-room="desk"]')
        out = f.locator("output")
        assert "13.2 cm" in out.inner_text() and "27.1 cm" in out.inner_text(), out.inner_text()
        f.locator('[name="width"]').fill("140")
        f.locator('[name="height"]').fill("70")
        assert "7.5 cm" in out.inner_text()
        f.locator('select').select_option("desk")
        assert not f.locator('[name="height"]').is_visible()
        f.locator('[name="width"]').fill("80")
        f.locator('[name="depth"]').fill("18")
        assert "5 cm short" in out.inner_text() and "wider furniture" in out.inner_text()
        f.locator('[name="depth"]').fill("-1")
        assert "valid numbers" in out.inner_text()
    elif path.endswith("how-to-choose/"):
        demo = page.locator("#tv-demo")
        for box in demo.locator('input[type=checkbox]').all():
            box.check()
        assert "5 of 5" in demo.locator("output").inner_text()
        demo.locator('button').click()
        page.wait_for_function("document.querySelector('#tv-demo progress').value === 0")
        bill = page.locator('#tv-bill')
        for name, v in dict(Aprice=50000, Aextra=1000, Aunits=120, Bprice=49000, Bextra=0, Bunits=200, tariff=8).items():
            bill.locator(f'[name="{name}"]').fill(str(v))
        bill.locator("button").click()
        out = bill.locator("output")
        assert "TV A costs ₹1,200 less" in out.inner_text(), out.inner_text()
        bill.locator('[name="tariff"]').fill("0")
        assert "TV B costs ₹2,000 less" in out.inner_text()
        bill.locator('[name="tariff"]').fill("5")
        assert "equal" in out.inner_text()
        bill.locator('[name="Bextra"]').fill("")
        assert "equal" not in out.inner_text()
    elif path.endswith("tv-size-calculator/"):
        display = page.locator('#recommended')
        assert "55" in display.inner_text()
        assert page.locator('[data-angle="75"]').inner_text() == "38°"
        page.locator('#wallW').fill('3')
        assert display.inner_text() == "—" and not page.locator("#room").is_visible()
        page.locator('#wallW').fill('4')
        assert "32" in display.inner_text()
        page.locator('#wallW').fill('20')
        assert display.inner_text() == "—"
        page.locator('#wallW').fill('10')
        page.locator('#distance').fill('10')
        assert "65" in display.inner_text()
        assert page.locator('[data-angle="75"]').inner_text() == "30°"
        page.locator('#distance').fill('')
        assert display.inner_text() == "—"
        page.locator('#distance').fill('8')
    else:
        page.locator("#tv-watch summary").last.click()
        page.locator("#tv-watch details").last.locator(".tr-link").click()
        page.wait_for_selector('#tv-compare:not([hidden])', timeout=4000)
        text = page.locator("#tv-compare").inner_text()
        assert "C6K" in text and "XR80M2" in text, text[:200]


def check_room_tools(page, url, width):
    for path, section in PAGES.items():
        page.goto(url + path, wait_until="domcontentloaded", timeout=30000)
        if section == "#tv-desk":
            page.locator('a.bx-tap[href="#bx-desk"]').click()
        elif section == "#tv-lift":
            page.locator('a.bx-tap[href="#bx-four"]').click()
        page.wait_for_selector(section, timeout=5000)
        assert page.locator("h1").count() == 1, path
        assert page.locator('link[rel="canonical"]').get_attribute("href") == "https://coupon-world.in/" + path, path
        assert "noindex" not in page.locator('meta[name="robots"]').get_attribute("content"), path
        check_controls(page, path)
        overflow = page.locator(".tv-room").evaluate_all(
            "els => els.filter(e => e.scrollWidth > e.clientWidth + 2).map(e => e.id)")
        assert not overflow, (width, path, overflow)
    if width == 390:
        original = page.viewport_size
        try:
            page.set_viewport_size({"width": 360, "height": 800})
            check_six_guides(page, url, 360)
        finally:
            page.set_viewport_size(original)
    check_six_guides(page, url, width)
    print(f"PASS {width}px TV routes, room geometry, showroom checklist, power costs and comparison")


def check_six_guides(page, url, width):
    for path in ("hi/tvs/42-inch/", "tvs/42-inch/"):
        page.goto(url + path, wait_until="domcontentloaded")
        page.locator('a.bx-tap[href="#bx-cost"]').click()
        page.locator("#cw-42-compare details:has(#tv-bill-0) > summary").click()
        page.locator("#tv-bill-0").fill("33000")
        page.locator("#tv-bill-2").fill("500")
        assert "33,500" in page.locator("#tv-all-in").inner_text()
        page.locator("#tv-bill-4").fill("186")
        assert "33,686" in page.locator("#tv-all-in").inner_text()
    for path in ("hi/guides/charger-in-box/", "guides/charger-in-box/"):
        page.goto(url + path, wait_until="domcontentloaded")
        q = page.locator("#cb-find")
        for name, hit in (("A56","A56"), ("A-56","A56"), ("A 56","A56"), ("F05", "F05"), ("F16 5G", "F16 5G"),
                          ("Lava Bold N2", "Bold N2"), ("Lava Yuva 5G", "Yuva 5G"), ("Infinix Hot 50 5G", "Hot 50 5G"),
                          ("Lava Bold N2 Lite", "N2 Lite"), ("रेडमी A3x","A3x"),
                          ("POCO M7 5G","POCO M7 5G"), ("OPPO K13 5G", "OPPO K13 5G"),
                          ("vivo T4x 5G", "vivo T4x 5G"), ("Pixel 9a", "Pixel 9a"), ("Nothing Phone (3a)", "Phone (3a)")):
            q.fill(name)
            assert hit in page.locator("#box-match h3").inner_text(timeout=4000), (path,name)
            if hit == "A3x" and page.locator("#box-redmi-a3x").get_attribute("data-box-notice"):
                assert "Notify Me" in page.locator("#box-match").inner_text()
                assert not page.locator("#cb-phone").input_value()
            if name == "Lava Bold N2":
                assert "Indus Black" in page.locator("#box-match").inner_text()
                assert "Lite" not in page.locator("#box-match h3").inner_text()
            if name == "Infinix Hot 50 5G":
                assert "Sleek Black" in page.locator("#box-match").inner_text()
                sources = page.locator("#box-match .cb-src")
                assert sources.count() == 2
                assert "MOBH45GFYZV4QKF7" in sources.first.get_attribute("href")
                assert "infinix-hot-50-5g-review" in sources.last.get_attribute("href")
                assert "10 W" in page.locator("#box-match p").first.inner_text().split("•")[0]
                assert page.locator("#cb-extra").input_value() == "0"
            if name in ("POCO M7 5G", "OPPO K13 5G", "vivo T4x 5G"):
                adapter, limit = page.locator("#box-match p").first.inner_text().split("•", 1)
                if name == "POCO M7 5G":
                    assert "33 W" in adapter and "18 W" in limit
                elif name == "OPPO K13 5G":
                    assert "80 W" in adapter and page.locator("#box-match .cb-src").count() == 2
                else:
                    assert "44 W" in limit and "44 W" not in adapter
            if name == "F16 5G":
                assert "Bling Black" in page.locator("#box-match").inner_text()
                assert not page.locator("#cb-extra").input_value()
            if name.startswith("Nothing"):
                assert "USB-C" in page.locator("#box-match").inner_text()
                assert not page.locator("#cb-extra").input_value()
        q.fill("unlisted-test-phone")
        assert not page.locator("#box-result").is_visible()
        page.goto(url + path + "#box-samsung-galaxy-f05")
        page.wait_for_selector("#box-match h3", timeout=5000)
        assert "F05" in page.locator("#box-match h3").inner_text()
        assert page.locator("#box-match a").first.get_attribute("href").startswith("/")
        assert not page.locator("#box-result").evaluate("el => el.scrollWidth > el.clientWidth + 2")
        f05 = page.locator("#box-samsung-galaxy-f05")
        if f05.get_attribute("data-box-pin"):
            assert "PIN 110001" in page.locator("#box-match").inner_text()
            assert page.locator("#cb-phone").input_value() == f05.get_attribute("data-box-price")
        page.locator("#cb-phone").fill("9499")
        page.locator("#cb-extra").fill("599")
        assert "10,098" in page.locator("#cb-total").inner_text()
    page.goto(url + "hi/seo/phones-under-10000.html", wait_until="domcontentloaded")
    page.locator('a.bx-tap[href="#bx-prices"]').click()
    page.wait_for_selector("#bp-model", timeout=5000)
    if "PIN 110001" in page.locator("#bp-proof").inner_text():
        assert page.locator("#bp-phone").input_value() == page.locator("#bp-model option:checked").get_attribute("data-amount")
    for model in ("samsung-galaxy-f05", "redmi-a3x", "lava-bold-n2-lite"):
        anchor = "box-" + model
        page.locator("#bp-model").select_option(anchor)
        assert page.locator("#bp-link").get_attribute("href") == "/hi/guides/charger-in-box/#" + anchor
    store_fee = page.locator("#bp-store-fee")
    total = page.locator("#bp-total")
    page.locator("#bp-phone").fill("9299")
    page.locator("#bp-delivery").fill("651")
    assert "बजट में" not in total.inner_text()
    store_fee.fill("49")
    assert "9,999" in total.inner_text() and "बजट में" in total.inner_text()
    page.locator("#bp-delivery").fill("652")
    assert "ठीक ₹10,000" in total.inner_text()
    page.locator("#bp-model").select_option("box-redmi-a3x")
    if "Notify Me" in page.locator("#bp-proof").inner_text():
        assert not page.locator("#bp-phone").input_value()
    assert not store_fee.input_value()
    assert not page.locator("#phone-total").evaluate("el => el.scrollWidth > el.clientWidth + 2")
    page.locator("#bp-model").select_option("box-samsung-galaxy-f05")
    store_fee.fill("0")
    page.locator("#bp-phone").fill("9499")
    page.locator("#bp-extra").fill("501")
    page.locator("#bp-delivery").fill("0")
    assert "ठीक ₹10,000" in total.inner_text()
    page.locator("#bp-extra").fill("500")
    assert "बजट में" in total.inner_text()
    page.locator("#bp-delivery").fill("2")
    assert "ऊपर" in total.inner_text()
    page.locator("#bp-extra").fill("-1")
    assert "ऊपर" not in total.inner_text()
    page.goto(url + "hi/tvs/tv-size-calculator/", wait_until="domcontentloaded")
    assert "10 फ़ुट पर 65 इंच" in page.locator(".tv-short-answer").inner_text()
    from urllib.parse import unquote
    for feet, inches, diagonal in [(5, 9, 42), (6, 0, 43), (6, 6, 48), (8, 0, 55), (9, 0, 65), (12, 0, 85), (10, 0, 65)]:
        page.locator("#distance").fill(str(feet))
        page.locator("#cw-inches").fill(str(inches))
        assert str(diagonal) in page.locator("#recommended").inner_text()
        jump = page.locator("#cw-jump").get_attribute("href")
        if diagonal != 85:
            dest = "42-inch/#cw-42-compare" if diagonal == 48 else f"{diagonal}-inch/"
            assert jump == "/hi/tvs/" + dest
    page.locator("#cw-use").select_option("films")
    assert "75" in page.locator("#tvSizeBadge").inner_text()
    assert page.locator("#cw-jump").get_attribute("href") == "/hi/tvs/75-inch/"
    share = unquote(page.locator("#cw-share").get_attribute("href"))
    assert "/hi/tvs/tv-size-calculator/?utm_source=whatsapp&utm_medium=share&utm_campaign=tv_calculator_pilot" in share
    # Constrained wall, impossible fit, room smaller than wall, empty and bad units.
    wall = page.locator("#wallW")
    wall.fill("4")
    assert "32" in page.locator("#tvSizeBadge").inner_text()
    assert page.locator("#cw-jump").get_attribute("href") == "/hi/tvs/32-inch/"
    for value in ("3", "20"):
        wall.fill(value)
        assert not page.locator("#compare-result").is_visible()
    wall.fill("10")
    for distance, inches in [("", "0"), ("10", "12"), ("6.5", "2")]:
        page.locator("#distance").fill(distance)
        page.locator("#cw-inches").fill(inches)
        assert not page.locator("#compare-result").is_visible()
    page.locator("#distance").fill("10")
    page.locator("#cw-inches").fill("0")
    page.locator("#cw-budget").fill("-1")
    assert not page.locator("#compare-result").is_visible()
    page.locator("#cw-budget").fill("1")
    assert page.locator("#compare-result").is_visible()
    assert page.locator("#cw-listings a").count() == 0
    page.goto(url + "tvs/tv-size-calculator/", wait_until="domcontentloaded")
    assert page.locator("#recommended").inner_text() == "55-inch"
    assert page.locator('[data-reference-angle="30"]').inner_text() == "59.0 in"
    assert page.locator('[data-reference-angle="40"]').inner_text() == "80.2 in"
    page.locator("#distance").fill("10")
    assert page.locator("#recommended").inner_text() == "65-inch"
    assert page.locator('[data-reference-angle="30"]').inner_text() == "73.8 in"
    assert page.locator('[data-reference-angle="40"]').inner_text() == "100.2 in"
    page.locator("#distance").fill("")
    assert page.locator('[data-reference-angle="30"]').inner_text() == "—"
    assert page.locator('[data-reference-angle="40"]').inner_text() == "—"
    page.locator("#distance").fill("8")
    assert page.locator('[data-reference-angle="30"]').inner_text() == "59.0 in"
    print(f"PASS {width}px bilingual calculator reference angles, 16 guide cases, destinations and opt-in attribution link")
    for route, heading in (("accessories/apple-20w-usb-c-adapter/", "Keep your current charger or upgrade?"),
                           ("accessories/xiaomi-power-bank-4i-20000-33w/", "What will fit in your bag?")):
        page.goto(url + route, wait_until="domcontentloaded")
        assert page.get_by_role("heading", name=heading, exact=True).is_visible(), route
        assert page.locator("h1").count() == 1
        assert page.evaluate("document.documentElement.scrollWidth") <= width + 8, (route, width)
    page.goto(url + "hi/", wait_until="domcontentloaded")
    assert page.locator("#hi-home-decisions a").count() == 4
    assert page.locator("#hi-home-decisions").is_visible()
    assert page.locator("a.hb-tap").count() == 8
    assert page.evaluate("document.documentElement.scrollWidth") <= width + 8, width
    print(f"PASS {width}px four indexed-page buyer modules")

    print(f"PASS {width}px guide costs, aliases, box provenance, deep links and TV alternatives")
