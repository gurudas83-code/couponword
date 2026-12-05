"""Prevent stale catalogue pages from misleading Google Search.

Tests the built Pages artifact; run after scripts/build_public_pages.py.
No live offer is assumed, and approved ranking/identity logic is untouched.
"""
from __future__ import annotations

import json
import re
import unittest
from pathlib import Path
from xml.etree import ElementTree as ET

from python.under25_seo_pages import EN as UNDER25_EN, CATEGORY_TEXT as UNDER25_CATEGORIES, valid_data as under25_data, pth as under25_path


ROOT = Path(__file__).resolve().parent
PUBLIC = ROOT / "public"
ORIGIN = "https://coupon-world.in"
NS = "{http://www.sitemaps.org/schemas/sitemap/0.9}"


def robots_instruction(page: str) -> str:
    found = re.search(r'<meta[ ]+name="robots"[ ]+content="([^"]+)"', page, re.I)
    if not found:
        raise AssertionError("Product page is missing a robots meta tag")
    return found.group(1).casefold()


class SearchTrustHygiene(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.urls = [
            node.text
            for node in ET.parse(PUBLIC / "sitemap.xml").getroot().iter(NS + "loc")
        ]

    def test_sitemap_carries_unique_curated_indexable_urls(self):
        self.assertEqual(len(self.urls), len(set(self.urls)))
        self.assertIn(ORIGIN + "/", self.urls)
        self.assertIn(ORIGIN + "/phones/", self.urls)
        self.assertIn(ORIGIN + "/guides/phone-budget-guides/", self.urls)
        # Existing 50 source-linked models, the market-coverage hubs, and the
        # two linked price-watch/launch-status routes remain distinct.
        # Verify exact under-25k pages, excluding any unapproved model alias.
        expected_under25 = {ORIGIN + UNDER25_EN}
        self.assertEqual({u for u in self.urls if u.startswith(ORIGIN + UNDER25_EN)}, expected_under25)
        under15 = ORIGIN + "/phones/under-15000/"
        shortlist = json.loads((ROOT / "data/under_15000_current_research.json").read_text(encoding="utf-8"))
        audited = json.loads((PUBLIC / "data/india_18_budget_phone_research.json").read_text(encoding="utf-8"))
        expected_under15 = {under15, under15 + "compare/"}
        expected_under15.update(under15 + model["route"] + "/" for model in shortlist["models"])
        expected_under15.update(ORIGIN + card["detail_url"] for card in audited["model_cards"]
                                if card["detail_url"].startswith("/phones/under-15000/"))
        self.assertEqual({url for url in self.urls if url.startswith(under15)}, expected_under15)
        self.assertEqual(
            len([url for url in self.urls if url.startswith(ORIGIN + "/phones/")
                 and not url.startswith((ORIGIN + UNDER25_EN, under15))]),
            57,  # unaffected curated model routes, market hubs and upcoming India phones
        )
        self.assertIn(ORIGIN + "/phones/under-15000/", self.urls)
        self.assertIn(ORIGIN + "/phones/india-market-demand-q3-2026/", self.urls)
        self.assertIn(ORIGIN + "/phones/india-sales-coverage-2026/", self.urls)
        self.assertIn(ORIGIN + "/phones/new-india-mobiles/", self.urls)
        self.assertNotIn(ORIGIN + "/phones/india-sales-coverage-2026/oppo-a6x-5g/", self.urls)
        self.assertNotIn(ORIGIN + "/phones/india-market-demand-q3-2026/samsung-galaxy-a07-5g/", self.urls)
        self.assertNotIn(ORIGIN + "/seo/best-mobile-under-15000.html", self.urls)

    def test_legacy_products_are_available_but_not_indexed_without_verified_offer(self):
        products = sorted((PUBLIC / "products").glob("*/index.html"))
        # Only the reviewed technical subset is public; legacy lifestyle,
        # fashion, toys and home products are intentionally retired.
        canonical_products = products
        self.assertEqual(len(products), 65)  # reviewed technical products only
        self.assertEqual(len(canonical_products), 65)
        indexed = set(self.urls)
        for file in canonical_products:
            page = file.read_text(encoding="utf-8")
            canonical = ORIGIN + "/products/" + file.parent.name + "/"
            indexed_by_robots = "noindex" not in robots_instruction(page)
            self.assertEqual(
                canonical in indexed, indexed_by_robots,
                "Sitemap and product robots disagree: " + canonical,
            )
            if not indexed_by_robots:
                self.assertIn("Current price and stock not verified", page)
                self.assertNotIn('"@type": "Offer"', page)
                self.assertNotIn('<span class="current-price">', page)
                self.assertNotIn("View Best Verified Offer", page)

    def test_legacy_js_only_buying_guide_is_not_a_duplicate_indexable_page(self):
        legacy = (PUBLIC / "buying-guides.html").read_text(encoding="utf-8")
        self.assertIn('name="robots" content="noindex,follow"', legacy)
        self.assertIn('<link rel="canonical" href="https://coupon-world.in/guides/">', legacy)
        self.assertIn('<meta http-equiv="refresh" content="0; url=https://coupon-world.in/guides/">', legacy)
        self.assertNotIn(ORIGIN + "/buying-guides.html", self.urls)
        self.assertTrue((PUBLIC / "guides" / "index.html").is_file())

    def test_google_search_console_ownership_file_is_published(self):
        token = (PUBLIC / "google54faf165096b5622.html").read_text(encoding="utf-8").strip()
        self.assertEqual(token, "google-site-verification: google54faf165096b5622.html")

    def test_crawl_is_open_so_noindex_can_be_observed(self):
        robots = (PUBLIC / "robots.txt").read_text(encoding="utf-8")
        self.assertIn("Allow: /", robots)
        self.assertIn("Sitemap: https://coupon-world.in/sitemap.xml", robots)
        self.assertNotIn("Disallow: /products", robots)


if __name__ == "__main__":
    unittest.main()

