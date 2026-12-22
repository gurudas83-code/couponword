"""Buying guide: point-wise, applies its checks to recorded phone facts, never guesses."""
import json
import re
import unittest
from pathlib import Path

from python.smartphone_buying_guide import CHECKS, check_result

PUBLIC = Path(__file__).with_name("public")


class CheckLogicTests(unittest.TestCase):
    def test_unrecorded_fact_is_never_a_pass(self):
        for cid, _, _ in CHECKS:
            self.assertIsNone(check_result(cid, {}), cid)

    def test_thresholds(self):
        self.assertTrue(check_result("battery", {"battery_mah": 5000}))
        self.assertFalse(check_result("battery", {"battery_mah": 4500}))
        self.assertTrue(check_result("ip", {"ip": "IP54"}))
        self.assertFalse(check_result("ip", {"ip": "IP53"}))
        self.assertTrue(check_result("hz120", {"refresh_hz": 144}))
        self.assertFalse(check_result("updates", {"security_years": 3}))


@unittest.skipUnless((PUBLIC / "guides/smartphone-buying-guide/index.html").is_file(), "build public/ first")
class GuidePageTests(unittest.TestCase):
    def setUp(self):
        self.page = (PUBLIC / "guides/smartphone-buying-guide/index.html").read_text(encoding="utf-8")
        self.data = json.loads((PUBLIC / "data/phone_chooser.json").read_text(encoding="utf-8"))

    def test_page_has_steps_checker_table_checklist_examples_faq(self):
        for marker in ('id="steps"', 'id="chooser"', 'id="specs"', 'id="before-you-pay"', 'id="examples"', '"@type": "FAQPage"',
                       "cw-phone-chooser.js"):
            self.assertIn(marker, self.page)
        self.assertGreaterEqual(self.page.count('<article class="bg-example">'), 5)
        self.assertIn("This is not a ranking", self.page)

    def test_checker_data_only_holds_recorded_facts(self):
        self.assertGreaterEqual(self.data["count"], 200)
        for phone in self.data["phones"]:
            self.assertEqual(set(phone["facts"]), {"five_g", "amoled", "refresh_hz", "battery_mah", "charging_w",
                                                  "ois", "ip", "security_years", "chipset"})
            if phone["price"] is not None:
                self.assertRegex(phone["price_checked"] or "", r"^\d{4}-\d{2}-\d{2}$")
            if phone["url"]:
                self.assertTrue((PUBLIC / phone["url"].strip("/") / "index.html").is_file(), phone["url"])

    def test_every_phone_has_amazon_flipkart_croma_links(self):
        for phone in self.data["phones"]:
            stores = [r["retailer"] for r in phone["retail"]]
            self.assertEqual(stores, ["Amazon", "Flipkart", "Croma"], phone["name"])
            for r in phone["retail"]:
                self.assertTrue(r["url"].startswith("https://"), r)
            amazon = phone["retail"][0]["url"]
            self.assertIn("tag=guru07cc-21", amazon)
        self.assertGreaterEqual(self.page.count('class="bg-store"'), 15)
        self.assertIn('rel="nofollow sponsored noopener noreferrer"', self.page)

    def test_check_count_is_out_of_the_same_eight(self):
        from python.smartphone_buying_guide import score_line
        self.assertEqual(score_line(5, 1, 2), "<strong>5 of 8 checks pass</strong> · 1 fails · 2 not recorded yet (not counted)")
        self.assertIn("8 में से 5 चेक पास", score_line(5, 1, 2, hi=True))
        self.assertNotIn("checks we could confirm", self.page)
        self.assertIn('class="bg-count-note"', self.page)
        self.assertRegex(self.page, r"\d of 8 checks pass")

    def test_spec_table_cells_are_labelled_for_mobile(self):
        self.assertIn('data-label="Red flag"', self.page)
        self.assertIn("phone-guide-needs.mp4", self.page)

    def test_hindi_version_mirrors_the_guide(self):
        hi = (PUBLIC / "hi/guides/smartphone-buying-guide/index.html").read_text(encoding="utf-8")
        self.assertIn('<html lang="hi-IN"', hi)
        self.assertIn('rel="canonical" href="https://coupon-world.in/hi/guides/smartphone-buying-guide/"', hi)
        for page in (hi, self.page):
            self.assertIn('hreflang="hi-IN" href="https://coupon-world.in/hi/guides/smartphone-buying-guide/"', page)
            self.assertIn('hreflang="en-IN" href="https://coupon-world.in/guides/smartphone-buying-guide/"', page)
        self.assertIn('data-lang="hi"', hi)
        self.assertIn("8 में से", hi)
        self.assertEqual(hi.count("<details>"), 7)
        self.assertEqual(hi.count('class="bg-store"'), self.page.count('class="bg-store"'))
        sitemap = (PUBLIC / "sitemap.xml").read_text(encoding="utf-8")
        self.assertIn("https://coupon-world.in/hi/guides/smartphone-buying-guide/", sitemap)

    def test_sourced_fact_checks_fill_example_gaps(self):
        phones = {p["name"]: p for p in self.data["phones"]}
        self.assertIs(phones["Redmi 13 5G"]["facts"]["amoled"], False)
        self.assertIs(phones["Redmi Note 15 5G"]["facts"]["ois"], True)
        self.assertEqual(phones["Samsung Galaxy M16 5G"]["facts"]["refresh_hz"], 90)
        self.assertIn("mi.com", phones["Redmi 15C 5G"]["fact_sources"]["charging_w"]["source"])
        self.assertIn("security_years", phones["Apple iPhone 17e"]["unpublished"])
        self.assertIn("maker doesn&#x27;t publish", self.page.replace("maker doesn't publish", "maker doesn&#x27;t publish"))

    def test_default_shortlist_is_in_the_html(self):
        self.assertNotIn("Loading phones", self.page)
        self.assertRegex(self.page, r'id="bg-results"><div class="bg-r-grid"><article class="bg-r">')
        self.assertIn('"@type": "ItemList"', self.page)
        self.assertIn('id="see-the-difference"', self.page)
        self.assertIn('data-store="cw-bg-checklist-en"', self.page)

    def test_homepage_links_to_checker(self):
        home = (PUBLIC / "index.html").read_text(encoding="utf-8")
        self.assertIn('href="/guides/smartphone-buying-guide/#chooser"', home)


if __name__ == "__main__":
    unittest.main()
