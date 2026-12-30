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


class BudgetExampleTests(unittest.TestCase):
    """₹21,000 P3 vs P3 Pro example: dated record when the listing exists, hidden otherwise."""

    def items(self, **changes):
        from python.smartphone_buying_guide import EXAMPLE
        items = {k: dict(v, checked="2026-12-10") for k, v in EXAMPLE.items()}
        for key, fields in changes.items():
            if fields is None:
                items.pop(key)
            else:
                items[key].update(fields)
        return items

    def test_current_record_shows_dated_example_in_both_languages(self):
        from python.smartphone_buying_guide import budget_example
        for hi in (False, True):
            html = budget_example(hi, self.items())
            self.assertIn('id="budget-example"', html)
            self.assertIn("₹16,999", html)
            self.assertIn("₹20,999", html)
            self.assertEqual(html.count('<time datetime="2026-12-10">2026-12-10</time>'), 2)
            self.assertIn("8 GB / 128 GB · Space Silver", html)
            self.assertIn("8 GB / 128 GB · Nebula Glow", html)
            self.assertNotIn("32", re.sub(r"<[^>]+>", " ", html))
        hi_html = budget_example(True, self.items())
        self.assertIn("₹21,000 का बजट: P3 और P3 Pro में किसे चुनें?", hi_html)
        self.assertEqual(hi_html.count("realme ने सूचीबद्ध नहीं किया"), 3)  # P3 OIS + both ultrawide cells
        self.assertNotIn("अल्ट्रावाइड नहीं है", hi_html)
        self.assertIn("realme ने किसी में भी अल्ट्रावाइड सूचीबद्ध नहीं किया", hi_html)
        en_html = budget_example(False, self.items())
        self.assertIn("Not listed by realme (second lens is 2 MP)", en_html)
        self.assertIn("does not freeze a moving subject", en_html)

    def test_newer_price_keeps_the_older_dated_record(self):
        from python.smartphone_buying_guide import budget_example
        html = budget_example(False, self.items(p3={"price": 15499, "checked": "2027-01-05"},
                                                p3pro={"price": 22999, "checked": "2027-01-05"}))
        self.assertIn("₹16,999", html)
        self.assertIn("₹20,999", html)
        self.assertIn("older record, not today&#39;s price", html)
        self.assertNotIn("₹22,999", html)
        self.assertNotIn("2027-01-05", html)

    def test_missing_or_changed_listing_hides_only_the_example(self):
        from python.smartphone_buying_guide import budget_example
        for changes in ({"p3pro": None}, {"p3": {"variant": "Comet Grey"}}, {"p3pro": {"ram": 12}},
                        {"p3": {"url": "https://www.flipkart.com/other/p/itm0"}}):
            for hi in (False, True):
                self.assertEqual(budget_example(hi, self.items(**changes)), "", changes)
        self.assertEqual(budget_example(False, "not a dict"), "")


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


@unittest.skipUnless((PUBLIC / "data/phone_chooser.json").is_file(), "build public/ first")
class BudgetExamplePageTests(unittest.TestCase):
    """The whole EN/HI page still renders when the example record is missing; only the example goes."""

    def test_built_pages_carry_the_dated_example(self):
        for route in ("guides/smartphone-buying-guide", "hi/guides/smartphone-buying-guide"):
            page = (PUBLIC / route / "index.html").read_text(encoding="utf-8")
            self.assertEqual(page.count('id="budget-example"'), 1, route)
            self.assertLess(page.index('id="chooser"'), page.index('id="budget-example"'))
            self.assertLess(page.index('id="budget-example"'), page.index('<section id="specs">'))

    def test_page_renders_without_example_when_record_missing(self):
        from unittest import mock
        from python import curated_answer_guides
        from python.smartphone_buying_guide import page
        phones = json.loads((PUBLIC / "data/phone_chooser.json").read_text(encoding="utf-8"))["phones"]
        items = {k: v for k, v in curated_answer_guides.ITEMS.items() if k != "p3pro"}
        with mock.patch.object(curated_answer_guides, "ITEMS", items):
            for hi in (False, True):
                html = page(phones, PUBLIC, hi=hi)
                self.assertNotIn('id="budget-example"', html)
                self.assertIn('id="chooser"', html)
                self.assertIn('<section id="specs">', html)
                self.assertIn('id="faq"', html)


if __name__ == "__main__":
    unittest.main()