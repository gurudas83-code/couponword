"""Prevent stale catalogue pages from misleading Google Search.

Tests the built Pages artifact; run after scripts/build_public_pages.py.
No live offer is assumed, and approved ranking/identity logic is untouched.
"""
from __future__ import annotations

from python import new_phone_intake as intake
from python.phone_fact_pages import made as fact_pages
from python.index_focus import released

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
    def test_public_search_links_keep_the_query_out_of_crawlable_paths(self):
        from python.search_link_hygiene import rewrite_research_links
        source = ('<a class="tools" href="/?q=POCO+M7+5G#mobileResearchSearch">search</a>'
                  '<a href="/?q=phone&amp;utm_source=x">keep tracking</a>'
                  '<a href="https://www.flipkart.com/search?q=phone">keep retailer</a>')
        rewritten, count = rewrite_research_links(source)
        self.assertEqual(count, 1)
        self.assertIn('href="/#mobileResearchSearch?q=POCO+M7+5G"', rewritten)
        self.assertIn('href="/?q=phone&amp;utm_source=x"', rewritten)
        self.assertIn('href="https://www.flipkart.com/search?q=phone"', rewritten)
        home = (PUBLIC / "index.html").read_text(encoding="utf-8")
        self.assertNotIn('"@type":"SearchAction"', home)
        self.assertIn('name="robots" content="index, follow"', home)
        self.assertIn("cw-catalogue-preload", home)
        self.assertIn("cw-page-robots", home)
        self.assertIn('href="/#mobileResearchSearch?q=', (PUBLIC / "phones/under-15000/index.html").read_text())
        for url in self.urls:
            self.assertNotIn("?q=", url)

    def test_comparison_shortcuts_point_to_existing_sections(self):
        pairs = (("120hz-amoled-phone-under-25000", "amoled-compare"),
                 ("5000mah-battery-phone-under-20000", "battery-compare"),
                 ("fast-charging-phone-under-30000", "charging-compare"))
        for lang in ("", "hi/"):
            for slug, target in pairs:
                markup = (PUBLIC / f"{lang}answers/{slug}/index.html").read_text()
                self.assertNotIn('href="#answer-compare"', markup)
                self.assertGreaterEqual(markup.count(f'href="#{target}"'), 2)
                self.assertEqual(markup.count(f'id="{target}"'), 1)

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
        expected_under15 = {under15}  # /compare/ is noindex: its table already sits on the hub (crawl_focus)
        expected_under15.update(under15 + model["route"] + "/" for model in shortlist["models"])
        expected_under15.update(ORIGIN + card["detail_url"] for card in audited["model_cards"]
                                if card["detail_url"].startswith("/phones/under-15000/"))
        self.assertEqual({url for url in self.urls if url.startswith(under15)}, expected_under15)
        self.assertEqual(
            len([url for url in self.urls if url.startswith(ORIGIN + "/phones/")
                 and not url.startswith((ORIGIN + UNDER25_EN, under15))]),
            60 + len(intake.load()) + len(fact_pages(PUBLIC)) + len(released(self.urls)),  # curated model routes (two market lists now forward to /phones/all/), upcoming India phones, /phones/all/ and 3 vivo Y best-seller pages
        )
        self.assertIn(ORIGIN + "/phones/under-15000/", self.urls)
        self.assertNotIn(ORIGIN + "/phones/india-market-demand-q3-2026/", self.urls)
        self.assertNotIn(ORIGIN + "/phones/india-sales-coverage-2026/", self.urls)
        self.assertIn(ORIGIN + "/phones/new-india-mobiles/", self.urls)
        self.assertIn(ORIGIN + "/phones/new-india-mobiles/motorola-signature-27/", self.urls)
        self.assertNotIn(ORIGIN + "/phones/motorola-signature-27/", self.urls)
        self.assertNotIn(ORIGIN + "/phones/india-sales-coverage-2026/oppo-a6x-5g/", self.urls)
        self.assertNotIn(ORIGIN + "/phones/india-market-demand-q3-2026/samsung-galaxy-a07-5g/", self.urls)
        self.assertNotIn(ORIGIN + "/seo/best-mobile-under-15000.html", self.urls)

    def test_legacy_products_are_available_but_not_indexed_without_verified_offer(self):
        products = sorted((PUBLIC / "products").glob("*/index.html"))
        # Only the reviewed technical subset is public; legacy lifestyle,
        # fashion, toys and home products are intentionally retired.
        canonical_products = products
        from python.index_focus import SUCCESSORS
        renamed = {old.strip("/").split("/")[1] for old in SUCCESSORS if old.startswith("/products/")}
        canonical_products = [p for p in products if p.parent.name not in renamed]
        self.assertEqual(len(canonical_products), 65)  # reviewed technical products only
        indexed = set(self.urls)
        for file in canonical_products:
            page = file.read_text(encoding="utf-8")
            canonical = ORIGIN + "/products/" + file.parent.name + "/"
            forward = re.search(r'http-equiv="refresh" content="0; url=(/phones/[^"#]+)"', page)
            if forward:  # the phone has a page of its own; the listing leads there
                self.assertNotIn(canonical, indexed)
                self.assertIn(ORIGIN + forward.group(1), indexed)
                continue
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

