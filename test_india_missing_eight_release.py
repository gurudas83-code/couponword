#!/usr/bin/env python3
"""Strict research-only publication gate for India's eight missing model identities."""
from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path
from xml.etree import ElementTree as ET

from python.india_missing_eight_pages import ROOT, HUB, MODE, import_eight, publish_eight, _route


class EightMarketAdditionsTests(unittest.TestCase):
    def test_exact_model_keys_no_duplicates_no_ranking(self):
        imported = import_eight()
        original = json.loads((ROOT / "data/mobile_research_catalogue.json").read_text(encoding="utf-8"))
        source_keys = {row["model_key"] for row in original["model_cards"]}
        self.assertEqual(len(source_keys), 232)
        self.assertEqual(len(imported["model_cards"]), 8)
        self.assertEqual(imported["mode"], MODE)
        self.assertEqual(imported["core_model_count_unchanged"], 232)
        expected = {
            "oppo|a6x 5g", "vivo|y31 5g",
            "samsung|galaxy a07 5g", "samsung|galaxy a17 5g",
            "vivo|y11 5g", "vivo|y21 5g",
            "redmi|redmi 15a 5g", "redmi|redmi a7",
        }
        self.assertEqual({row["model_key"] for row in imported["model_cards"]}, expected)
        self.assertFalse(expected.intersection(source_keys))
        self.assertEqual(len(imported["records"]), 8)
        for card in imported["model_cards"]:
            self.assertEqual(card["status"], "RESEARCH_ONLY")
            self.assertTrue(card["market_intake"])
            self.assertEqual(card["image_status"], "PLACEHOLDER")
            self.assertIsNone(card["photo"])
            self.assertEqual(card["verified_retailer_links"], [])
            self.assertEqual({item["retailer"] for item in card["retailer_search_links"]},
                             {"amazon", "flipkart", "croma"})
            self.assertTrue(all(item.get("source_url") for item in card["specifications"].values()))
            self.assertGreaterEqual(len(card["specifications"]), 5)
            self.assertFalse(any(key in card for key in ("price", "stock", "score", "rank")))
            self.assertIn("manufacturer", card["status_reason"].lower())

    def test_site_publication_sitemap_and_safe_product_pages(self):
        with tempfile.TemporaryDirectory() as tmp:
            destination = Path(tmp)
            ns = "http://www.sitemaps.org/schemas/sitemap/0.9"
            root = ET.Element("{" + ns + "}urlset")
            ET.ElementTree(root).write(destination / "sitemap.xml", encoding="utf-8")
            payload = publish_eight(destination)
            data = json.loads((destination / "data/india_sales_eight_research.json").read_text(encoding="utf-8"))
            self.assertEqual(data["mode"], MODE)
            self.assertEqual(len(data["model_cards"]), 8)
            hub = (destination / HUB.lstrip("/") / "index.html").read_text(encoding="utf-8")
            self.assertIn("All eight phones are searchable in the Coupon World catalogue", hub)
            self.assertNotIn("232 original research", hub)
            self.assertNotIn("Redmi Redmi", hub)
            self.assertIn('name="robots" content="index,follow"', hub)
            self.assertIn("Omdia’s report describes shipment drivers by brand", hub)
            sitemap = (destination / "sitemap.xml").read_text(encoding="utf-8")
            self.assertIn("https://coupon-world.in" + HUB, sitemap)
            for card in payload["model_cards"]:
                page = (destination / _route(card["model_key"]).lstrip("/") / "index.html").read_text(encoding="utf-8")
                from python.india_missing_eight_pages import INDEXABLE_KEYS
                robots = "index,follow" if card["model_key"] in INDEXABLE_KEYS else "noindex,follow"
                self.assertIn(f'name="robots" content="{robots}"', page)
                if card["model_key"] in INDEXABLE_KEYS:
                    self.assertIn("https://coupon-world.in" + _route(card["model_key"]), sitemap)
                if card["model_key"] == "oppo|a6x 5g":
                    self.assertNotIn("Generic smartphone illustration", page)
                    self.assertIn("See photos of the A6x 5G on OPPO India", page)
                else:
                    self.assertIn("Generic smartphone illustration", page)
                for site in ("Amazon", "Flipkart", "Croma"):
                    self.assertIn("Search " + site + " for this model", page)
                # Grouped spec sheet: every shown row keeps its own source link.
                core = page.split('<div class="cw-spec-sheet">', 1)[1]
                rows = core.count("<li><span>")
                self.assertGreaterEqual(rows, 2)
                self.assertEqual(core.count('class="spec-source-mark"'), rows)
                self.assertTrue(all(field["source_url"] in core for field in card["specifications"].values()))
                added = card.get("audit_extra_specifications", {})
                if added:
                    # Audited extras are merged into the same grouped sheet.
                    self.assertTrue(all(fact["source_url"] in core for fact in added.values()))
                    self.assertFalse(added.keys() & card["specifications"].keys())
                else:
                    self.assertNotIn('<section class="phone-audit-extra">', page)  # retired markup
                if gpu := card["specifications"].get("gpu"):
                    self.assertIn('<li><span>GPU</span>', page)
                    self.assertIn(gpu["source_url"], page)
                self.assertNotIn('"@type": "Offer"', page)
                self.assertNotIn("Verified listing", page)
                self.assertNotIn('class="shop-button"', page)

if __name__ == "__main__":
    unittest.main()
