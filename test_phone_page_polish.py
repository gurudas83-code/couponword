"""The four approved detail-page changes do not imply current retailer offers."""
import re
import unittest
from pathlib import Path

PUBLIC = Path(__file__).resolve().parent / "public"


def read(slug):
    return (PUBLIC / "phones" / slug / "index.html").read_text()


def specs(html):
    return re.findall(r'<li><span>([^<]+)(?:<a class="cw-term-hint"[^>]*>[^<]*</a>)?</span><strong>(.*?)</strong></li>', html)


class IndiaLaunchAndBuyerPolishTests(unittest.TestCase):
    def test_all_prices_are_historical_not_offer_schema(self):
        for slug, labels in {
            "samsung-galaxy-a06-5g": ("Samsung India launch prices", "₹10,499 (4 GB / 64 GB)", "₹11,499 (4 GB / 128 GB)"),
            "under-15000/lava-virat-v1-pro-5g": ("advertised special launch price", "₹13,999", "launch offer terms applied"),
        }.items():
            with self.subTest(slug=slug):
                html = read(slug)
                price = html.split('id="india-launch-price">', 1)[1].split("</p>", 1)[0]
                for label in labels:
                    self.assertIn(label, price)
                if slug == "samsung-galaxy-a06-5g":
                    self.assertIn("Historical reference only.", price)
                    self.assertNotIn("current price and stock", price)
                else:
                    self.assertIn("Historical reference only; current price and stock are not confirmed", price)
                self.assertNotIn('"@type": "Offer"', html)
                self.assertIn('rel="canonical" href="https://coupon-world.in/phones/' + slug + '/"', html)
                self.assertIn('id="buyer-comparison"', html)
        self.assertNotIn('id="india-launch-price"', read("new-india-mobiles/karbonn-rebel"))

    def test_a3x_does_not_display_prices_without_a_verified_india_record(self):
        html = read("redmi-a3x")
        self.assertNotIn('id="india-launch-price"', html)
        self.assertNotIn("₹6,999", html)
        self.assertNotIn("₹7,999", html)
        self.assertNotIn('"@type": "Offer"', html)
        self.assertIn('rel="canonical" href="https://coupon-world.in/phones/redmi-a3x/"', html)
        self.assertIn('id="buyer-comparison"', html)
        self.assertIn('id="buyer-retailers"', html)
        self.assertIn("Search Amazon", html)
        self.assertIn("Search Flipkart", html)

    def test_f70_pro_uses_exact_retailer_without_unsourced_historical_price(self):
        html = read("samsung-galaxy-f70-pro-5g")
        self.assertIn('id="buyer-retailers"', html)
        self.assertIn("itm37bbb9ed78024", html)
        self.assertNotIn('id="india-launch-price"', html)
        self.assertNotIn("₹25,999", html)
        self.assertNotIn('"@type": "Offer"', html)
        self.assertIn('href="https://coupon-world.in/phones/samsung-galaxy-f70-pro-5g/"', html)

    def test_duplicate_rows_and_unknowns_are_cleaned(self):
        a3x = read("redmi-a3x")
        rows = specs(a3x)
        for value in ("1650 × 720", "90 Hz in supported apps", "10 W", "Android 14", "three years of security"):
            self.assertEqual(sum(value in body for _, body in rows), 1, value)
        self.assertIn("Xiaomi India does not specify optical stabilization", a3x)
        self.assertNotIn("telephoto camera, OIS", a3x)
        self.assertIn('href="/seo/phones-under-10000.html"', a3x)

        a06 = read("samsung-galaxy-a06-5g")
        self.assertIn("Four generations of OS upgrades announced at launch", a06)
        self.assertNotIn("telephoto camera, OS upgrade promise", a06)
        self.assertEqual(sum("90 Hz" in body for _, body in specs(a06)), 1)
        self.assertIn("31 March 2030", a06)
        self.assertIn("Model photo:", a06)

        f70 = read("samsung-galaxy-f70-pro-5g")
        self.assertEqual(sum("5,830 mAh" in body for _, body in specs(f70)), 1)
        self.assertEqual(sum("120 Hz" in body for _, body in specs(f70)), 1)
        self.assertIn("6,000 mAh typical", f70)
        self.assertIn("Illustration · not a photo of this model", f70)
        self.assertIn("neither is confirmed", f70)

        lava = read("under-15000/lava-virat-v1-pro-5g")
        self.assertEqual(sum("T8200" in body for label, body in specs(lava) if label in ("Chipset", "Processor")), 1)
        self.assertEqual(sum("Android 16" in body for _, body in specs(lava)), 1)
        self.assertIn("LXX527", lava)
