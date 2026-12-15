#!/usr/bin/env python3
"""Q3 India sales-reference coverage, duplicate prevention and publisher gate."""
from __future__ import annotations

import tempfile
import unittest
from pathlib import Path
from xml.etree import ElementTree as ET

from python.india_sales_priority_pages import (
    ROUTE, SOURCE, ROOT, validate, model_route, publish_sales_priority
)


class IndiaMarketCoverageTests(unittest.TestCase):
    def test_sources_are_manufacturer_hosted_and_model_counts_exact(self):
        data = validate()
        self.assertEqual(len(data["models"]), 10)
        self.assertEqual(data["source_period"], "2026-Q3")
        self.assertIn("NOT an ordered India top-10", data["ranking_disclosure"])
        existing = [x for x in data["models"] if x["repository_snapshot_status"]=="EXISTING_232_MODEL"]
        new = [x for x in data["models"] if x["repository_snapshot_status"]=="NEW_SOURCE_REVIEWED_INTAKE_ONLY"]
        self.assertEqual(len(existing),4)
        self.assertEqual(len(new),6)
        self.assertEqual(sum(len(x["specs"]) for x in data["models"]),67)
        self.assertEqual({x["model"] for x in new},
            {"Galaxy A07 5G","Galaxy A17 5G","Y11 5G","Y21 5G","Redmi 15A 5G","Redmi A7"})

    def test_no_ranked_sales_or_unverified_purchase_offers(self):
        data=validate()
        self.assertNotIn("rankings", data)
        for item in data["models"]:
            self.assertIsNone(item["price_inr"])
            self.assertIsNone(item["stock"])
            self.assertIsNone(item["performance_score"])
            self.assertIs(item["merchant_offer_eligible"],False)
            self.assertIn(item["repository_model_key"].split("|")[0],item["brand"].lower())
            self.assertTrue(item["notes"])
            self.assertEqual(len({x["label"] for x in item["specs"]}),len(item["specs"]))

    def test_static_model_pages_and_sitemap_are_research_only(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            ns="http://www.sitemaps.org/schemas/sitemap/0.9"
            ET.ElementTree(ET.Element("{"+ns+"}urlset")).write(root/"sitemap.xml",encoding="utf-8")
            url=publish_sales_priority(root)
            self.assertEqual(url, "https://coupon-world.in"+ROUTE)
            hub=(root/ROUTE.lstrip("/")/"index.html").read_text(encoding="utf-8")
            self.assertIn("ten research entries",hub)
            self.assertNotIn("232-model",hub)
            self.assertIn("does not rank these ten models by units sold",hub)
            self.assertEqual(hub.count('class="cr-card"'),10)
            self.assertIn(url,(root/"sitemap.xml").read_text(encoding="utf-8"))
            self.assertIn('name="robots" content="index,follow"',hub)
            for item in validate()["models"]:
                page=(root/model_route(item).lstrip("/")/"index.html").read_text(encoding="utf-8")
                self.assertIn('name="robots" content="noindex,follow"',page)
                is_reno16 = item["repository_model_key"] == "oppo|reno16 5g"
                is_x8 = item["repository_model_key"] == "poco|x8 5g"
                exact_rated = {
                    "vivo|y11 5g": (
                        "6,355 mAh rated, as stated by vivo India.",
                        "https://www.vivo.com/in/product/productSpecification?id=825",
                    ),
                    "vivo|y21 5g": (
                        "6,355 mAh rated, as stated by vivo India.",
                        "https://www.vivo.com/in/products/param/y21-5g",
                    ),
                    "samsung|galaxy a17 5g": (
                        "4,860 mAh rated (minimum).",
                        "https://www.samsung.com/in/smartphones/galaxy-a/galaxy-a17-5g-blue-128gb-sm-a176bzbmins/",
                    ),
                    "samsung|galaxy a27 5g": (
                        "4,860 mAh rated (minimum).",
                        "https://www.samsung.com/in/smartphones/galaxy-a/galaxy-a27-5g-black-128gb-sm-a276bzkgins/",
                    ),
                }
                rated = exact_rated.get(item["repository_model_key"])
                self.assertEqual(
                    page.count('class="spec-source-mark"'),
                    len(item["specs"]) + int(is_reno16) + 2 * int(is_x8) + int(rated is not None),
                    item["repository_model_key"],
                )
                if rated:
                    value, exact_url = rated
                    self.assertEqual(item["official_spec_url"], exact_url)
                    # Ensure the new source marker belongs to the rated row, not
                    # merely to another row on the same manufacturer page.
                    rated_label = "<li><span>Rated battery capacity</span><strong>"
                    self.assertEqual(page.count(rated_label), 1)
                    rated_html = page.split(rated_label, 1)[1].split("</li>", 1)[0]
                    self.assertIn(value, rated_html)
                    self.assertIn(f'class="spec-source-mark" href="{exact_url}"', rated_html)
                if is_x8:
                    battery_section = page.split("Manufacturer-sourced technical facts", 1)[1].split("India variant:", 1)[0]
                    self.assertIn("9,000 mAh", battery_section)
                    self.assertIn("POCO India", battery_section)
                    self.assertNotIn("8340 mAh", battery_section)
                    self.assertIn("Why do some lists quote 8,340 mAh?", page)
                    self.assertIn("Box contents (Black, 6 GB + 128 GB)", page)
                    self.assertIn("itm10ec9973956cf", page)
                    self.assertIn("does not give the adapter wattage", page)
                    self.assertIn("India variant: Fiery Orange 6 GB / 128 GB", page)
                    self.assertIn("USB OTG", page)
                    self.assertIn("Dual nano-SIM on the reviewed Fiery Orange", page)
                    self.assertEqual(page.split("India variant: Fiery Orange 6 GB / 128 GB", 1)[1].split("Important model and sales limitations", 1)[0].count('class="spec-source-mark" href="https://www.flipkart.com/poco-x8/p/itmf2e6bc9e517e0"'), 2)
                if is_reno16:
                    self.assertIn("Rated battery capacity", page)
                    self.assertIn("6,490 mAh rated (24.15 Wh) on the India CPH2865.", page)
                    self.assertEqual(page.count("6,490 mAh rated (24.15 Wh) on the India CPH2865."), 1)
                self.assertIn(item["source_report_url"],page)
                self.assertNotIn('"@type": "Offer"',page)
                self.assertNotIn('class="shop-button"',page)
                self.assertNotIn('class="purchase-cta"',page)

    def test_existing_phone_catalogue_invariants_unchanged(self):
        from python.mobile_research_catalogue import build_public_catalogue
        data=build_public_catalogue(ROOT)
        self.assertEqual(len(data["model_cards"]),232)
        self.assertEqual(len(data["records"]),235)
        self.assertEqual(sum(len(c["frozen_variant_ids"]) for c in data["model_cards"]),10)


if __name__ == "__main__":
    unittest.main()
