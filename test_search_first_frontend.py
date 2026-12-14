import json
import re
import tempfile
from datetime import date
import unittest
from pathlib import Path

from python.mobile_research_catalogue import build_public_catalogue
from python.homepage_picks import RECENT_FEEDS, recent_phones


ROOT = Path(__file__).resolve().parent


class SearchFirstFrontendTests(unittest.TestCase):
    def setUp(self):
        self.html = (ROOT / "index.html").read_text(encoding="utf-8")
        self.script = (ROOT / "mobile-research-preview.js").read_text(encoding="utf-8")
        self.app = (ROOT / "app.js").read_text(encoding="utf-8")
        self.payload = build_public_catalogue(ROOT)

    def test_idle_homepage_is_search_first(self):
        self.assertIn('id="mobileResearchSearch"', self.html)
        self.assertIn('id="mobileResearchResults"', self.html)
        self.assertRegex(self.html, r'id="mobileResearchPreview"[^>]*\shidden')
        self.assertRegex(self.html, r'id="mobileResearchCatalogue"[^>]*\shidden')
        self.assertIn("section.hidden = true", self.script)
        self.assertIn("MAX_SEARCH_RESULTS", self.script)
        self.assertIn("INVENTORY_PAGE_SIZE", self.script)

    def test_search_and_details_contract_is_present(self):
        self.assertIn("CouponWorldMobileResearch", self.script)
        self.assertIn("data-research-detail", self.script)
        self.assertIn("mobileResearchDetail", self.html)
        self.assertIn("submitMobileResearchIfApplicable", self.app)
        self.assertIn("research.submit(query)", self.app)

    def test_static_new_noteworthy_requires_source_backed_market_intake(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "data").mkdir()
            fixtures = [
                {"model_key": "test|reviewed", "brand": "Test", "model": "Reviewed", "market_intake": True,
                 "source_urls": ["https://manufacturer.example/test"], "detail_url": "/phones/new-india-mobiles/reviewed/"},
                {"model_key": "test|unsourced", "brand": "Test", "model": "Unsourced", "market_intake": True,
                 "source_urls": [], "detail_url": "/phones/new-india-mobiles/unsourced/"},
                {"model_key": "test|not-intake", "brand": "Test", "model": "Not intake", "market_intake": False,
                 "source_urls": ["https://manufacturer.example/test"], "detail_url": "/phones/new-india-mobiles/not-intake/"},
                {"model_key": "test|future", "brand": "Test", "model": "Future", "market_intake": True,
                 "source_urls": ["https://manufacturer.example/test"], "detail_url": "/phones/new-india-mobiles/future/",
                 "india_launch_date": "2027-01-01"},
            ]
            for card in fixtures:
                route = root / card["detail_url"].strip("/")
                route.mkdir(parents=True)
                (route / "index.html").write_text("<html></html>", encoding="utf-8")
            for name, cards in zip(RECENT_FEEDS, (fixtures, [])):
                (root / "data" / (name + ".json")).write_text(json.dumps({"model_cards": cards}), encoding="utf-8")
            markup, count = recent_phones(root, today=date(2026, 12, 10))
            self.assertEqual(count, 1)
            self.assertIn('href="/phones/new-india-mobiles/reviewed/"', markup)
            for excluded in ("unsourced", "not-intake", "future"):
                self.assertNotIn(excluded, markup)
            self.assertNotIn("renderNewNoteworthy", self.script)

    def test_public_counts_and_no_commerce_change(self):
        counts = self.payload["source_counts"]
        self.assertEqual(counts["visible_model_cards"], 232)
        self.assertEqual(counts["deduplicated_discovery_records"], 235)
        self.assertEqual(counts["frozen_verified_variants"], 10)
        self.assertGreaterEqual(sum(bool(card.get("specifications")) for card in self.payload["model_cards"]), 225)
        self.assertGreaterEqual(sum(len(card.get("specifications", {})) for card in self.payload["model_cards"]), 2479)
        self.assertNotIn("purchase_cta_eligible: true", self.html.lower())
        self.assertIn("Research-Verified Top 3", self.script)
        self.assertIn('card.status !== "OFFICIAL_VERIFIED"', self.script)
        self.assertIn("hasResearchVerifiedEvidence", self.script)
        self.assertIn("isResearchTopThreeQuery(query)", self.script)
        self.assertIn("Go to Amazon product", self.script)
        self.assertIn("Go to Flipkart product", self.script)
        self.assertIn("Search Amazon", self.script)
        self.assertIn("Search Flipkart", self.script)

    def test_top_three_routes_to_existing_local_research_without_paid_api(self):
        self.assertIn("if (!isExplicitTopThreeQuery(query) && !research.isResearchQuery(query)) return false;", self.app)
        self.assertIn("var wantsTopThree = isResearchTopThreeQuery(lastSearchQuery)", self.script)
        self.assertIn('!isResearchTopThreeQuery(query) && inventoryCards.length', self.script)
        self.assertIn("No model meets the minimum manufacturer-backed research evidence", self.script)


if __name__ == "__main__":
    unittest.main()
