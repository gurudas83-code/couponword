import re
import tempfile
import unittest
from pathlib import Path

from python.priority_price_front import EB12, card_block, exact_link_only, move_existing, publish, samsung
from python.front_price_photo import ROOT, photo

class PriorityPriceFrontTests(unittest.TestCase):
    def test_exact_images_and_only_authorized_visuals(self):
        a36 = photo("samsung|galaxy a36 5g", "Galaxy A36 5G")
        self.assertIn("CC BY-SA 4.0", a36)
        self.assertIn("samsung-galaxy-a36-5g.jpg", a36)
        self.assertIn("In-store photo by Coupon World", photo("realme|16t 5g","realme 16T"))
        self.assertEqual("", photo("oneplus|buds pro 3","OnePlus Buds Pro 3"))

    def test_store_link_fallback_no_croma_amount(self):
        block = card_block([EB12, samsung("Samsung Galaxy A56 5G")], hi=False, output=ROOT)
        for t in ("₹12,999", "Croma", "310642", "Amazon", "cw-front-amount"):
            self.assertIn(t, block)
        for t in ("₹7,864", "₹42,999", "<img src=\"https:"):
            self.assertNotIn(t, block)

    def test_amazon_opens_the_exact_listing_without_an_amount(self):
        for hi in (False, True):
            block = card_block([samsung("Samsung Galaxy A36 5G"), EB12], hi=hi, output=ROOT)
            self.assertIn("/dp/B0HJ1YVT1V?tag=guru07cc-21", block)
            for item in re.findall(r"<li class=\"cw-front-offer\">.*?</li>", block):
                if "amazon.in" in item:
                    self.assertNotIn("₹", item)

    def test_lowest_tag_compares_one_memory_version(self):
        from python.priority_price_front import OEM_OUT, gaps, listing
        a, b = (listing("Flipkart", "4 GB / 128 GB · Blue", 100, "u1"), listing("vivo India", "4 GB / 128 GB · Red", 120, "u2"))
        c, d = (listing("Flipkart", "4 GB / 64 GB · Blue", 80, "u3"), listing("vivo India", "4 GB / 128 GB · Red", 70, "u4", condition=OEM_OUT))
        self.assertEqual(gaps([a, b, c, d]), {a: 0, b: 20})

    def test_link_only_keeps_other_prices_and_product_links(self):
        croma = 'https://www.croma.com/example/p/310642'
        old = ('<p class="cw-extra-listing"><strong>Store listing: ₹7,864</strong> · Midnight Opus · '
               f'<a href="{croma}">Croma</a></p><p>Flipkart ₹12,999</p>')
        new = exact_link_only(old)
        self.assertNotIn("₹7,864", new)
        self.assertIn(croma, new)
        self.assertIn("₹12,999", new)

    def test_h1_first_and_no_index_setting_change(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            p = root / "answers/5g-mobile-under-20000/index.html"
            p.parent.mkdir(parents=True)
            original = '<head><meta name="robots" content="noindex,follow"></head><main><h1>Title</h1><p>Lead</p></main>'
            p.write_text(original)
            self.assertEqual(publish(root), ["answers/5g-mobile-under-20000/index.html"])
            s = p.read_text()
            self.assertIn('content="noindex,follow"', s)
            self.assertLess(s.index('id="cw-front-prices"'), s.index('<p>Lead'))
            self.assertEqual(publish(root), [])

    def test_exact_detail_prices_separate_date_and_links(self):
        from python.phone_detail_prices import load, render
        data = load()
        self.assertEqual(data["checked"], "2026-12-21")
        en = render(data["phones"]["apple-iphone-17"], data["checked"], False)
        f35 = render(data["phones"]["new-india-mobiles/oppo-f35-pro-5g"], data["checked"], False)
        self.assertIn("₹54,999", f35)
        self.assertIn("sku=5011110415", f35)
        for mark in ("₹99,900", "₹1,24,900", "256gb-black", "512gb-black", 'datetime="2026-12-21"'):
            self.assertIn(mark, en)
        self.assertNotIn("₹82,900", en)
        hi = render(data["phones"]["samsung-galaxy-a56-5g"], data["checked"], True)
        self.assertIn("लिंक जाँचा", hi)
        self.assertNotIn("₹", hi)
        self.assertIn("flipkart.com", hi)
        t4x = render(data["phones"]["vivo-t4x-5g"], data["checked"], False, out_of_stock=True)
        self.assertIn("₹19,499", t4x)
        self.assertIn("out of stock", t4x)

    def test_detail_publish_preserves_routes_and_ignores_mismatched_canonical(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            route = "hi/phones/apple-iphone-17/"
            p = root / route / "index.html"
            p.parent.mkdir(parents=True)
            seed = '<head><link rel="canonical" href="https://coupon-world.in/{route}"><meta name="robots" content="index,follow"></head><main><h1>iPhone</h1><p>Launch ₹82,900</p></main>'
            p.write_text(seed.format(route="phones/apple-iphone-17/"))
            self.assertEqual(publish(root), [])
            p.write_text(seed.format(route=route))
            self.assertEqual(publish(root), [route])
            html = p.read_text()
            self.assertLess(html.index("₹99,900"), html.index("₹82,900"))
            self.assertIn('content="index,follow"', html)
            self.assertEqual(publish(root), [])


    def test_apple_checked_date_does_not_refresh_other_models(self):
        from python.phone_detail_prices import checked_for, load, render
        data = load()
        for hi in (False, True):
            block = render(data["phones"]["apple-iphone-17"], checked_for(data, "apple-iphone-17"), hi)
            self.assertEqual(block.count('datetime="2027-01-01"'), 2)
            self.assertIn("₹99,900", block)
            self.assertIn("₹1,24,900", block)
        self.assertEqual(checked_for(data, "vivo-t4x-5g"), "2026-12-21")

    def test_direct_rechecks_leave_older_store_date_intact(self):
        from python.phone_detail_prices import DIRECT_RECHECKS, load, render
        data = load()
        for slug, observation in DIRECT_RECHECKS.items():
            old = data["phones"].get(slug, [])
            for hi in (False, True):
                block = render(old, data["checked"], hi, recheck=observation,
                               out_of_stock=slug == "vivo-t4x-5g",
                               f16=slug == "samsung-galaxy-f16-5g")
                self.assertIn(observation[2], block)
                self.assertIn(f'datetime="{observation[3]}"', block)
                self.assertIn(f"₹{observation[1]:,}", block)
                if old:
                    self.assertIn('datetime="2026-12-21"', block)
                    self.assertLess(block.index(observation[3]), block.index('datetime="2026-12-21"'))
                    self.assertLess(block.index(observation[2]), block.index(old[0][3]))
                if slug == "samsung-galaxy-f16-5g":
                    self.assertIn("USB-C", block)
                    self.assertIn("samsung-launches-galaxy-f16-5g", block)

    def test_a56_exact_flipkart_link_first_and_no_republished_amount(self):
        from python.phone_detail_prices import load, render
        data = load()
        rows = data["phones"]["samsung-galaxy-a56-5g"]
        for language in (True, False):
            block = render(rows, data["checked"], language, a56_olive=True)
            self.assertIn("8/128 GB", block)
            self.assertIn("Awesome Olive", block)
            self.assertLess(block.index("itm5d5f3de005d84"), block.index("sm-a566ezgzins/"))
            self.assertNotIn("₹", block)
            self.assertIn("EMI", block)
