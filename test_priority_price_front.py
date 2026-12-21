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
