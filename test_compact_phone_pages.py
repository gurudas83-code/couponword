"""Contracts for the short, tap-to-open phone layout. Run after the public build."""
import re
import unittest
from pathlib import Path

from python import compact_phone_pages as compact

PUBLIC = Path(__file__).resolve().parent / "public"
ROW = {"n": "Test Phone 5G", "b": "Test", "u": "/phones/test/", "s": {"main": 50, "mah": 5000, "inch": 6.7},
       "p": [20999, "Flipkart", "2026-12-21", "8 GB RAM / 256 GB"]}
PAGE = ('<main id="main"><h1 id="t">Test Phone specs</h1><p class="cw-launch-price">India launch price: 8/128 GB ₹18,999 · 8/256 GB ₹19,999. '
        '<a href="https://maker.example/launch">Maker</a></p><section id="buyer-retailers"><h2>Stores</h2>'
        '<a href="https://www.flipkart.com/test-black-128-gb/p/itm1">Flipkart</a> <a href="https://www.amazon.in/dp/B000000001?tag=guru07cc-21">Amazon</a></section>'
        '<section id="buyer-faq"><h2>FAQ</h2><p>Answer &amp; source</p></section></main>')


class Layout(unittest.TestCase):
    def test_launch_price_is_compared_only_with_the_same_memory(self):
        page = compact.render(PAGE, ROW, "phones/test/", False)
        self.assertIn("₹19,999", page.split("pc-cost")[0])
        self.assertIn("₹1,000 above launch", page)
        other = compact.render(PAGE, ROW | {"p": [20999, "Flipkart", "2026-12-21", ""]}, "phones/test/", False)
        self.assertNotIn("above launch", other)

    def test_listing_for_another_size_is_not_the_priced_one(self):
        page = compact.render(PAGE, ROW, "phones/test/", False)
        stores = page.split('<ul class="pc-prices">')[1].split("</ul>")[0]
        self.assertNotIn("128-gb", stores)
        self.assertIn("Search Flipkart", stores)

    def test_amazon_amount_is_never_shown_by_the_layout(self):
        page = compact.render(PAGE, ROW | {"p": [17777, "Amazon", "2026-12-21", "8 GB RAM / 256 GB"]}, "phones/test/", False)
        self.assertNotIn("17,777", page)
        self.assertIn("Buy at Amazon", page)

    def test_unknown_facts_are_left_out(self):
        page = compact.render(PAGE, ROW | {"p": None, "s": {"main": 50, "mah": 5000}}, "phones/test/", False)
        self.assertEqual(page.count("<dt>"), 2)
        self.assertNotIn("None", page)


@unittest.skipUnless((PUBLIC / "data/assistant_knowledge.json").is_file(), "build public/ first")
class Published(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pages = {p: p.read_text("utf-8") for lang in ("", "hi/") for p in (PUBLIC / f"{lang}phones").glob("**/index.html")}
        cls.pages = {p: m for p, m in cls.pages.items() if 'id="pc-overview"' in m}

    def test_every_phone_page_uses_it(self):
        self.assertGreater(len(self.pages), 340)
        lists = {"phones", "under-15000", "under-25000", "open-data", "upcoming-india", "new-india-mobiles", "compare", "all"}
        left = [p for p in (PUBLIC / "phones").glob("**/index.html")
                if 'cw-spec-sheet' in p.read_text("utf-8") and p not in self.pages and p.parent.name not in lists and "samsung-galaxy-a37-5g" not in str(p)
                and 'http-equiv="refresh"' not in p.read_text("utf-8")]
        self.assertEqual(left, [])

    def test_controls_and_panels_match(self):
        for path, markup in self.pages.items():
            panels = re.findall(r'<section class="pc-panel" id="(pc-[a-z]+)"', markup)
            self.assertEqual(set(panels), set(re.findall(r'class="pc-tap[^"]*" href="#(pc-[a-z]+)"', markup)), path)
            self.assertEqual(len(panels), len(set(panels)), path)
            self.assertEqual(markup.count("<h1"), 1, path)
            ids = re.findall(r'\sid="([^"]+)"', markup)
            self.assertEqual(len(ids), len(set(ids)), path)

    def test_no_amazon_amount_in_overview_or_store_buttons(self):
        for path, markup in self.pages.items():
            stores = markup.split('<ul class="pc-prices">')[1].split("</ul>")[0]
            for row in stores.split("</li>"):
                if "amazon.in" in row:
                    self.assertNotIn("₹", row, path)
            self.assertNotRegex(markup.split('class="pc-tap pc-cost"')[1].split("</a>")[0], r"Amazon", path)

    def test_only_real_photos_lead_the_page(self):
        for path, markup in self.pages.items():
            lead = re.search(r'<figure[^>]*id="phone-photos">.*?</figure>', markup, re.S)
            if lead:
                self.assertRegex(lead[0], r'src="/assets/phone-photos/', path)
                self.assertIn("<figcaption>", lead[0], path)


if __name__ == "__main__":
    unittest.main()
