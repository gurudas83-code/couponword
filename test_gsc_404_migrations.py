"""Six owner-supplied GSC 404 examples that are intentionally retired.

This is a generated-artifact check. Run after building public/ with
scripts/build_public_pages.py. Do not reintroduce nontech pages or fake offers.
"""
from __future__ import annotations

import unittest
from pathlib import Path
from xml.etree import ElementTree as ET

from scripts.build_public_pages import GSC_RETIRED_PRODUCT_404_ROUTES


ROOT = Path(__file__).resolve().parent
PUBLIC = ROOT / "public"
ORIGIN = "https://coupon-world.in"
NS = "{http://www.sitemaps.org/schemas/sitemap/0.9}"


class GSC404MigrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.public_urls = {node.text for node in ET.parse(PUBLIC / "sitemap.xml").getroot().iter(NS + "loc")}

    def test_all_six_retired_404s_stay_absent(self):
        self.assertEqual(GSC_RETIRED_PRODUCT_404_ROUTES, {
            "jiada-space-astronaut-stationery-set-for-boys-with-badge-notebook-and-1",
            "bausch-lomb-fresh-multi-purpose-500ml-contact-lens-solution-pack-of-1-4",
            "aasons-electric-drill-variable-angle-grinder-connecting-rod-with-1pc-w-5",
            "hebezon-expandable-appliance-roller-stand-with-wheels-heavy-duty-mobil-6",
            "keyboard-case-for-samsung-galaxy-tab-a11-tab-a9-plus-11-folio-cover-sm-2",
            "boat-airdopes-311-pro-tws-earbuds-32",
        })
        from python.index_focus import SUCCESSORS
        for slug in GSC_RETIRED_PRODUCT_404_ROUTES:
            if f"/products/{slug}/" in SUCCESSORS:  # the same item under its newer address
                self.assertIn("http-equiv=\"refresh\"", (PUBLIC / "products" / slug / "index.html").read_text(encoding="utf-8"))
            else:
                self.assertFalse((PUBLIC / "products" / slug).exists(), slug)
            self.assertNotIn(ORIGIN + "/products/" + slug + "/", self.public_urls)

    def test_sitemap_retains_only_valid_urls_and_technical_product_routes_stay_bounded(self):
        from scripts.sitemap_canonical_audit import inspect_url
        all_urls = [n.text for n in ET.parse(PUBLIC / "sitemap.xml").getroot().iter(NS + "loc")]
        self.assertEqual(len(all_urls), len(self.public_urls), "Duplicate generated sitemap URL")
        self.assertTrue(all_urls)
        self.assertEqual({url: inspect_url(PUBLIC, url) for url in all_urls
                          if inspect_url(PUBLIC, url) != "OK"}, {})
        self.assertEqual(
            len(list((PUBLIC / "products").glob("*/index.html"))),
            65 + 3,  # and three older addresses that forward
        )


if __name__ == "__main__":
    unittest.main()

