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

    def test_homepage_links_to_checker(self):
        home = (PUBLIC / "index.html").read_text(encoding="utf-8")
        self.assertIn('href="/guides/smartphone-buying-guide/#chooser"', home)


if __name__ == "__main__":
    unittest.main()
