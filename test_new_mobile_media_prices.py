"""No unlicensed model photographs or false API prices may enter new research."""
import json
from datetime import datetime
import re
import tempfile
import unittest
from pathlib import Path
from xml.etree import ElementTree as ET

from python.india_missing_eight_pages import import_eight, publish_eight, _route
from python.india_recent_eight_import import build_recent, publish_recent, detail_route, HUB
from python.new_mobile_media import url, RIGHTS_NOTE
from scripts.new_mobiles_api_probe import approved_targets

ROOT = Path(__file__).resolve().parent


class NewMobileMediaAndPricesTests(unittest.TestCase):
    def test_all_nineteen_have_exact_clickthrough_urls_and_no_unlicensed_images(self):
        cards = import_eight()["model_cards"] + build_recent()["model_cards"]
        self.assertEqual(len(cards), 26)
        self.assertEqual(len({row["model_key"] for row in cards}), 26)
        self.assertEqual(len(approved_targets()), 19)
        for row in cards:
            self.assertEqual(row["image_status"], "PLACEHOLDER")
            self.assertIsNone(row["photo"])
            self.assertEqual(row["photo_rights_status"], "NOT_CLEARED")
            self.assertEqual(row["research_art_url"], url(row["model_key"]))
            self.assertTrue(row["detail_url"].startswith("/phones/"))
            self.assertTrue(row["detail_url"].endswith("/"))
            self.assertFalse(row["verified_retailer_links"])
            self.assertNotIn("price", row)
            self.assertNotIn("stock", row)

    def test_generates_nineteen_original_artworks_and_clickable_full_details(self):
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder)
            ns = "http://www.sitemaps.org/schemas/sitemap/0.9"
            ET.ElementTree(ET.Element("{"+ns+"}urlset")).write(
                target / "sitemap.xml", encoding="utf-8")
            a = publish_eight(target)
            b = publish_recent(target)
            all_cards = a["model_cards"] + b["model_cards"]
            art_paths = list((target / "assets/new-mobile-art").glob("*.svg"))
            self.assertEqual(len(art_paths), 26)
            for row in all_cards:
                artwork = (target / row["research_art_url"].lstrip("/")).read_text("utf-8")
                self.assertIn("NOT AN ACTUAL PRODUCT PHOTO", artwork)
                self.assertNotIn("<image", artwork)
                html = (target / row["detail_url"].lstrip("/") / "index.html").read_text("utf-8")
                from python.india_missing_eight_pages import INDEXABLE_KEYS
                indexable = row["model_key"] == "motorola|signature 27" or (
                    row["model_key"] in INDEXABLE_KEYS and "/india-sales-coverage-2026/" in row["detail_url"])
                robots = "index,follow" if indexable else "noindex,follow"
                self.assertIn(f'name="robots" content="{robots}"', html)
                if row["model_key"] == "oppo|a6x 5g":
                    self.assertNotIn(row["research_art_url"], html)
                    self.assertIn("See photos of the A6x 5G on OPPO India", html)
                else:
                    self.assertIn(row["research_art_url"], html)
                if row["model_key"] in {"oppo|f35 5g", "oppo|f35 pro 5g"}:
                    self.assertIn("confirm current price, stock and seller warranty at the store", html)
                    self.assertIn("Retailer links open searches, not verified offers.", html)
                    self.assertNotIn("Dated budget reference:", html)
                elif row["model_key"] == "motorola|signature 27":
                    self.assertIn("₹1,34,999", html)
                else:
                    from python.phone_public_price_checks import checked_on, get
                    if listing := get(row["model_key"]):
                        self.assertIn(f'pid={listing[-1]}', html)
                        self.assertIn(f'datetime="{checked_on(row["model_key"])}"', html)
                    else:
                        self.assertIn("Current price unavailable", html)
                if row["model_key"] == "karbonn|rebel":
                    amazon_cta = "Check Amazon price for Champagne (4 GB / 128 GB)"
                    self.assertIn('href="https://www.amazon.in/dp/B0HMRVGQLQ?tag=guru07cc-21"', html)
                else:
                    amazon_cta = ("Check Latest Price on Amazon" if row["model_key"] in {"vivo|x fold6", "redmi|a5"} else "Search Amazon")
                self.assertIn(amazon_cta, html)
                self.assertIn("Search Flipkart", html)
                self.assertIn("Search Croma", html)
                self.assertNotIn('"@type": "Offer"', html)
            hub = (target / HUB.lstrip("/") / "index.html").read_text("utf-8")
            for row in b["model_cards"]:
                self.assertIn('href="' + row["detail_url"] + '"', hub)
            sitemap = (target / "sitemap.xml").read_text("utf-8")
            self.assertIn("https://coupon-world.in" + HUB, sitemap)
            self.assertNotIn("new-india-mobiles/samsung-", sitemap)

    def test_client_clickable_titles_and_legible_image_disclaimers(self):
        js = (ROOT / "mobile-research-preview.js").read_text("utf-8")
        self.assertEqual(js.count("research-model-name-link"), 2)
        self.assertIn("card.detail_url", js)
        self.assertIn("Illustration ·", js)
        self.assertIn("Price unavailable", js)

    def test_no_fresh_provider_price_for_new_models_in_saved_snapshot(self):
        observations = json.loads(
            (ROOT / "data/retailer_price_observations.json").read_text("utf-8"))
        self.assertEqual(observations["source_type"], "quickcommerce_third_party_research")
        self.assertIsNotNone(datetime.fromisoformat(observations["generated_at"]).utcoffset())
        self.assertFalse(any(
            x.get("purchase_eligible") is True for group in observations["models"].values()
            for x in group
        ))


if __name__ == "__main__":
    unittest.main()