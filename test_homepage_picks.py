import re
import tempfile
import unittest
from pathlib import Path

from scripts.build_public_pages import build


class HomepagePicksTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.folder = tempfile.TemporaryDirectory()
        cls.root = build(Path(cls.folder.name) / "public")
        markup = (cls.root / "index.html").read_text(encoding="utf-8")
        parts = []
        for name in ("startHere", "homeTvs"):
            start = markup.index(f'id="{name}"')
            parts.append(markup[start:markup.index("</section>", start)])
        cls.block = "".join(parts)
        cls.footer = markup[markup.index("<footer"):markup.index("</footer>")]

    @classmethod
    def tearDownClass(cls):
        cls.folder.cleanup()

    def test_block_has_phones_tvs_and_disclosure(self):
        self.assertIn("Phones by budget", self.block)
        self.assertIn("TVs: choose by screen size", self.block)
        self.assertGreaterEqual(self.block.count('class="cw-pick"'), 6)
        # One disclosure, last on the page.
        self.assertIn("As an Amazon Associate I earn from qualifying purchases.</p>", self.footer)
        self.assertIn("not a ranking", self.block)
        self.assertIn("dated checks, not live prices", self.block)

    def test_hindi_homepage_shortcuts_are_real_links_to_existing_pages(self):
        home = (self.root / "index.html").read_text(encoding="utf-8")
        sections = re.findall(r'<section[^>]+id="hindi-shortcuts"[^>]*>(.*?)</section>', home, re.S)
        self.assertEqual(len(sections), 1)
        self.assertEqual(re.findall(r'<a [^>]*href="([^"]+)"', sections[0]), [
            "/hi/phones/all/", "/hi/answers/", "/hi/guides/phone-budget-guides/",
            "/hi/tvs/tv-size-calculator/",
        ])
        self.assertNotIn("CW_HOME_HINDI_SHORTCUTS", home)
        for target in re.findall(r'href="([^"]+)"', sections[0]):
            self.assertTrue((self.root / target.strip("/") / "index.html").is_file(), target)

    def test_tv_preview_keeps_all_selected_models_in_native_disclosure(self):
        from python.homepage_picks import tv_cards
        tvs = self.block.split("Gaming TVs for PS5 / Xbox", 1)[1]
        first, rest = tvs.split('<details class="cw-pick-more-tvs">', 1)
        self.assertEqual(first.count('class="cw-pick"'), 4)
        self.assertEqual(rest.count('class="cw-pick"'), len(tv_cards()) - 4)
        self.assertIn('href="/tvs/"', rest)

    def test_every_amazon_link_is_tagged_and_sponsored(self):
        links = re.findall(r'<a[^>]+href="(https://www\.amazon\.in[^"]*)"[^>]*>', self.block)
        self.assertGreaterEqual(len(links), 6)
        for tag in re.findall(r'<a[^>]+href="https://www\.amazon\.in[^>]*>', self.block):
            self.assertIn("tag=guru07cc-21", tag)
            self.assertRegex(tag, r'rel="[^"]*sponsored[^"]*"')

    def test_prices_are_dated_and_sourced(self):
        prices = re.findall(r'<p class="cw-pick-price">.*?</p>', self.block, re.S)
        self.assertTrue(prices)
        for line in prices:
            self.assertIn(" GB + ", line)
            self.assertRegex(line, r'<strong class="cw-front-amount">₹[\d,]+</strong>')
            self.assertRegex(line, r'price checked \d{1,2} [A-Z][a-z]+ \d{4}</span>')
    
    def test_internal_links_exist_and_no_fake_claims(self):
        for href in set(re.findall(r'href="(/(?:phones|tvs)/[^"]+/)"', self.block)):
            self.assertTrue((self.root / href.strip("/") / "index.html").exists(), href)
        self.assertNotRegex(self.block, r"(?i)best seller|only \d+ left|hurry|\d(\.\d)? ?★|\d+ (ratings|reviews)\b")


class HomepageLayoutTests(HomepagePicksTests):
    """One clear order, no repeated blocks, and a search index that only lists real pages."""

    def setUp(self):
        self.page = (self.root / "index.html").read_text(encoding="utf-8")

    def test_sections_follow_the_buying_order(self):
        order = ["top", "mobileResearchSearch", "home-boxes", "box-phones", "researchCategories", "startHere", "mobileResearchNew",
                 "box-tvs", "homeTvs", "box-audio", "box-offers", "cwHomeWatchTitle", "box-compare", "homeCompare",
                 "box-questions", "cwAssistant", "home-questions", "cw-asked", "box-guides", "homeGuides", "howToShop", "why-us",
                 "box-hindi", "hindi-shortcuts"]
        places = [self.page.index(f'id="{name}"') for name in order]
        self.assertEqual(places, sorted(places))
        ids = re.findall(r'\sid="([^"]+)"', self.page)
        self.assertEqual(len(ids), len(set(ids)), "repeated id")

    def test_each_box_has_one_button_and_the_disclaimer_is_last(self):
        from python.home_boxes import BOXES
        self.assertEqual(re.findall(r'class="hb-tap" href="#([^"]+)"', self.page), [f"box-{key}" for key, *_ in BOXES])
        self.assertEqual(re.findall(r'<section class="hb-panel" id="([^"]+)"', self.page), [f"box-{key}" for key, *_ in BOXES])
        self.assertEqual(self.page.count('class="cw-disclaimer"'), 1)
        self.assertRegex(self.page, r'<p class="cw-disclaimer">[^\n]*?</p></footer>')

    def test_hindi_homepage_has_the_same_boxes_and_keeps_its_links(self):
        from python.home_boxes import BOXES_HI
        page = (self.root / "hi/index.html").read_text(encoding="utf-8")
        self.assertEqual(re.findall(r'class="hb-tap" href="#([^"]+)"', page), [f"box-{key}" for key, *_ in BOXES_HI])
        self.assertEqual(re.findall(r'<section class="hb-panel" id="([^"]+)"', page), [f"box-{key}" for key, *_ in BOXES_HI])
        ids = re.findall(r'\sid="([^"]+)"', page)
        self.assertEqual(len(ids), len(set(ids)), "repeated id")
        self.assertLess(page.index('class="cwh-find"'), page.index('id="home-boxes"'))
        decisions = re.search(r'<ul[^>]*id="hi-home-decisions"[^>]*>(.*?)</ul>', page, re.S).group(1)
        self.assertEqual(len(re.findall(r'href="([^"]+)"', decisions)), 4)
        self.assertLess(page.index('id="hi-home-decisions"'), page.index('id="home-boxes"'))
        self.assertIn('/hi/answers/camera-mast-hona-chahiye-20k-tak/', decisions)
        self.assertNotIn("IP68 सबसे अच्छा बचाव", page)

        for target in set(re.findall(r'href="(/[^"#?]*)', page)) - {"/"}:
            path = self.root / target.strip("/")
            self.assertTrue(path.is_file() or (path / "index.html").is_file(), target)
        for route in ("/hi/phones/all/#budget=0-10000", "/hi/tvs/tv-size-calculator/", "/hi/guides/charger-in-box/", "/hi/answers/", "/hi/compare/"):
            self.assertIn(f'href="{route}"', page)
        self.assertRegex(page, r'<p class="cw-disclaimer">[^\n]*?As an Amazon Associate I earn from qualifying purchases\.</p></footer>')

    def test_offer_box_lists_only_running_offers(self):
        from datetime import date
        from python.home_boxes import bank_offers
        phones = [{"n": "OnePlus 15", "u": "/phones/oneplus-15/"}, {"n": "No Offer Phone", "u": "/x/"}]
        running = bank_offers(phones, date(2026, 12, 27))
        self.assertIn('href="/phones/oneplus-15/"', running)
        self.assertRegex(running, r'<li data-cw-bank-expiry="\d+">')
        self.assertNotIn("No Offer Phone", running)
        self.assertNotIn("<li", bank_offers(phones, date(2027, 6, 1)))
        self.assertNotIn("<li", bank_offers(phones, date(2027, 6, 1), True))
        hindi = bank_offers(phones, date(2026, 12, 27), True)
        self.assertEqual(re.findall(r"₹[\d,]+", hindi), re.findall(r"₹[\d,]+", running))

    def test_late_blocks_are_folded_into_guides(self):
        self.assertNotIn("cw-comparison-guide-entry", self.page)
        self.assertNotIn("Current phones under ₹15,000</h2>", self.page)
        self.assertEqual(self.page.count('id="phone-checker"'), 1)
        guides = self.page[self.page.index('id="homeGuides"'):self.page.index('id="howToShop"')]
        for route in ("/answers/", "/phones/under-15000/", "/seo/india-30-phone-price-watch.html"):
            self.assertIn(f'href="{route}"', guides)
        self.assertNotIn("CW_HOME_ANSWERS_LINK", self.page)

    def test_brands_comparisons_and_upcoming_are_linked(self):
        self.assertIn('href="/phones/all/#brand-samsung"', self.page)
        self.assertIn('href="/answers/galaxy-a36-vs-galaxy-a56/"', self.page)
        upcoming = self.page[self.page.index('class="cw-upcoming-row"'):]
        self.assertNotIn("₹", upcoming[:upcoming.index("</ul>")])
        self.assertNotIn("CW_HOME_", self.page)

    def test_newest_store_check_replaces_an_older_reference(self):
        from datetime import date
        from python.homepage_picks import with_fresh_price
        card = {"model_key": "a", "research_budget_reference": {
            "reference_price_inr": 16999, "retailer": "Flipkart", "checked_at": "2026-11-03", "ram_gb": 4, "storage_gb": 128}}
        newer = with_fresh_price(card, {"a": (date(2026, 12, 16), -20499, "Flipkart", 4, 128)})
        self.assertEqual(newer["research_budget_reference"]["reference_price_inr"], 20499)
        self.assertEqual(newer["research_budget_reference"]["checked_at"], "2026-12-16")
        older = with_fresh_price(card, {"a": (date(2026, 10, 1), -1, "Flipkart", 4, 128)})
        self.assertIs(older, card)

    def test_exact_home_price_does_not_replace_recent_other_or_wrong_variant(self):
        from python.homepage_picks import with_exact_home_listing
        original = {"model_key": "vivo|t5x 5g", "research_budget_reference": {
            "reference_price_inr": 27999, "retailer": "Flipkart", "checked_at": "2026-11-19",
            "ram_gb": 6, "storage_gb": 128}}
        updated = with_exact_home_listing(original)["research_budget_reference"]
        self.assertEqual(updated["checked_at"], "2026-12-28")
        self.assertEqual(updated["home_verified_color"], "Cosmic Green")
        self.assertIn("pid=MOBHQC8ZMRCP62TS", updated["home_verified_source"])
        self.assertNotIn("availability", updated)
        for day, expected in (("2026-12-26", "2026-12-28"), ("2026-12-29", "2026-12-29")):
            dated = {**original, "research_budget_reference": {**original["research_budget_reference"], "checked_at": day}}
            self.assertEqual(with_exact_home_listing(dated)["research_budget_reference"]["checked_at"], expected)
        for change in ({"checked_at": "2026-12-29"}, {"ram_gb": 8}, {"retailer": "Croma"}):
            untouched = dict(original, research_budget_reference=dict(original["research_budget_reference"], **change))
            self.assertIs(with_exact_home_listing(untouched), untouched)

    def test_check_dates_use_the_indian_calendar_day(self):
        from datetime import date
        from python.homepage_picks import india_day
        self.assertEqual(india_day("2026-12-16T20:23:00+00:00"), date(2026, 12, 17))
        self.assertEqual(india_day("2026-11-19"), date(2026, 11, 19))

    def test_search_helpers(self):
        import subprocess
        root = Path(__file__).resolve().parent
        result = subprocess.run(["node", "test_home_search.cjs"], cwd=root, capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr[-800:])

    def test_search_index_lists_only_published_pages(self):
        import json
        rows = json.loads((self.root / "data/home_search_index.json").read_text(encoding="utf-8"))
        self.assertGreater(len(rows), 300)
        self.assertEqual({row["k"] for row in rows}, {"phone", "tv", "earbuds", "accessory", "guide"})
        for row in rows:
            path = row["u"].split("#")[0].lstrip("/")
            target = self.root / path / "index.html" if path.endswith("/") else self.root / path
            self.assertTrue(target.is_file(), row["u"])


if __name__ == "__main__":
    unittest.main()
