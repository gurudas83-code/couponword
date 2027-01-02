"""Contracts for the short, tap-to-open phone layout. Run after the public build."""
import json
import re
import unittest
from datetime import date, datetime, timezone
from unittest.mock import patch
from pathlib import Path

from python import compact_phone_pages as compact
from python.phone_offer_box import box
from python.product_store_offer_notes import IST

PUBLIC = Path(__file__).resolve().parent / "public"
ROW = {"n": "Test Phone 5G", "b": "Test", "u": "/phones/test/", "s": {"main": 50, "mah": 5000, "inch": 6.7},
       "p": [20999, "Flipkart", "2026-12-21", "8 GB RAM / 256 GB"]}
PAGE = ('<main id="main"><h1 id="t">Test Phone specs</h1><p class="cw-launch-price">India launch price: 8/128 GB ₹18,999 · 8/256 GB ₹19,999. '
        '<a href="https://maker.example/launch">Maker</a></p><section id="buyer-retailers"><h2>Stores</h2>'
        '<a href="https://www.flipkart.com/test-black-128-gb/p/itm1">Flipkart</a> <a href="https://www.amazon.in/dp/B000000001?tag=guru07cc-21">Amazon</a></section>'
        '<section id="buyer-faq"><h2>FAQ</h2><p>Answer &amp; source</p></section></main>')


class Layout(unittest.TestCase):
    def test_guide_store_card_and_header_use_the_same_exact_listing(self):
        for name, old, size, pid, base, total, colour, notify in (
            ("Samsung Galaxy F05", 6499, 64, "MOBH4GTXZ9ZRQ3SU", "₹9,999", "₹10,048", "Twilight Blue", False),
            ("Redmi A3x", 8995, 128, "MOBH22XZ9EXWYTKQ", "₹8,999", "₹9,048", "Starry White", True),
        ):
            price = [old, "Flipkart", "2026-12-28", f"4 GB RAM / {size} GB"]
            row = ROW | {"n": name, "p": price.copy()}
            extra = {"listing": (old, "https://www.flipkart.com/-/p/-?pid=" + pid)}
            with patch("python.buyer_tools.date", wraps=date) as clock:
                clock.today.return_value = date(2027, 1, 2)
                for hi in (False, True):
                    page = compact.render(PAGE, row, "phones/test/", hi, extra)
                    card = page.split('class="pc-tap pc-cost"', 1)[1].split("</a>", 1)[0]
                    stores = page.split('class="pc-prices">', 1)[1].split("</li>", 1)[0]
                    for part in (card, stores):
                        for term in (base, total, colour, "₹49", "2027-01-02", "PIN"):
                            self.assertIn(term, part)
                        self.assertEqual("Notify Me" in part, notify)
                    self.assertIn("?pid=" + pid, stores)
                    self.assertNotIn("Buy at Flipkart", page)
                    self.assertIn(("/hi" if hi else "") + "/seo/phones-under-10000.html#top-picks", page)
                    self.assertEqual(row["p"], price)

    def test_guide_prices_never_replace_other_packs_or_fresher_observations(self):
        price = [6499, "Flipkart", "2026-12-28", "4 GB RAM / 64 GB"]
        row = ROW | {"n": "Samsung Galaxy F05", "p": price}
        extra = {"listing": (6499, "https://www.flipkart.com/-/p/-?pid=MOBH4GTXZ9ZRQ3SU")}
        today = date(2027, 1, 2)
        for other in (None, {"listing": (6499, "https://www.flipkart.com/-/p/-?pid=another")}):
            self.assertIs(compact.guide_detail_price(row, other, today), row)
        for patch_row in ({"p": price[:3] + ["4 GB RAM / 128 GB"]}, {"p": [6999, "Croma", *price[2:]]},
                          {"p": [6799, "Flipkart", "2027-01-03", price[3]]}, {"o": [["PIN data"]]}):
            other = row | patch_row
            self.assertIs(compact.guide_detail_price(other, extra, today), other)
        self.assertIs(compact.guide_detail_price(row, extra, date(2026, 11, 1)), row)
        frozen = {"series": [{"store": "Flipkart", "id": "MOBH4GTXZ9ZRQ3SU",
                              "item": "Samsung Galaxy F05 · 4/64 GB · Twilight Blue",
                              "url": extra["listing"][1], "seen": {"2027-01-02": 9999}}]}
        with patch.object(Path, "read_text", return_value=json.dumps(frozen)):
            self.assertEqual(compact.guide_detail_price(row, extra, date(2027, 1, 9))["p"][0], 9999)
            self.assertIs(compact.guide_detail_price(row, extra, date(2027, 1, 10)), row)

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


class OfferBox(unittest.TestCase):
    N6 = {"n": "OnePlus N6 Lite", "p": [16988, "Flipkart", "2026-12-24", "4 GB RAM / 64 GB"]}

    def test_dated_bank_offer_has_its_limits(self):
        for hi in (False, True):
            shown = box(self.N6, hi, date(2026, 12, 25))
            for value in ("HDFC", "ICICI", "₹1,000", "₹14,449", "2026-12-31", "Flipkart"):
                self.assertIn(value, shown)

    def test_offer_and_sale_leave_after_their_last_day(self):
        self.assertNotIn("HDFC", box(self.N6, False, date(2027, 1, 1)))
        plain = {"n": "Test Phone", "p": [20999, "Flipkart", "2026-12-21", ""]}
        self.assertIn("Year End Sale", box(plain, False, date(2026, 12, 30)))
        self.assertNotIn("Year End Sale", box(plain, False, date(2026, 12, 31)))

    def test_default_offer_clock_expires_at_midnight_in_india(self):
        for minute, second, visible in ((29, 59, True), (30, 0, False)):
            instant = datetime(2026, 12, 31, 18, minute, second, tzinfo=timezone.utc)
            with self.subTest(utc=instant), patch("python.phone_offer_box.datetime", wraps=datetime) as clock:
                clock.now.side_effect = lambda tz: instant.astimezone(tz)
                for hi in (False, True):
                    self.assertEqual("pc-offers pc-saves" in box(self.N6, hi), visible)
                clock.now.assert_called_with(IST)

    def test_no_amount_is_made_up_and_no_empty_copy_button(self):
        shown = box({"n": "Test Phone", "p": [20999, "Flipkart", "2026-12-21", ""]}, False, date(2026, 12, 25))
        self.assertNotIn("₹", shown)
        self.assertNotIn("%", shown)
        self.assertNotIn("<button", shown)
        self.assertIn("no working code", shown)

    def test_a_price_below_the_minimum_is_pointed_out(self):
        row = {"n": "Redmi Note 15 5G", "p": [22903, "Flipkart", "2026-12-21", "8 GB RAM / 256 GB"]}
        self.assertIn("₹22,903 we saw on Flipkart is below that minimum", box(row, False, date(2026, 12, 25)))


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

    def test_every_page_has_one_offer_box(self):
        saving = [p for p, m in self.pages.items() if 'pc-offers pc-saves' in m]
        for path, markup in self.pages.items():
            self.assertEqual(markup.count('class="pc-offers'), 1, path)
        if datetime.now(IST).date() <= date(2026, 12, 31):
            self.assertGreater(len(saving), 9)

    def test_only_real_photos_lead_the_page(self):
        for path, markup in self.pages.items():
            lead = re.search(r'<figure[^>]*id="phone-photos">.*?</figure>', markup, re.S)
            if lead:
                self.assertRegex(lead[0], r'src="/assets/phone-photos/', path)
                self.assertIn("<figcaption>", lead[0], path)


if __name__ == "__main__":
    unittest.main()
