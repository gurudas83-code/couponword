import json
import re
import tempfile
import unittest
from pathlib import Path
from xml.etree import ElementTree as ET

from python.x500_iphone_comparison import publish


class FlagshipComparisonPublisherTest(unittest.TestCase):
    def test_publishes_two_models_comparison_and_sitemap_entries(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "sitemap.xml").write_text(
                '<?xml version="1.0" encoding="UTF-8"?>'
                '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"></urlset>',
                encoding="utf-8",
            )
            (root / "phones").mkdir()
            (root / "compare").mkdir()
            (root / "phones/index.html").write_text("<main>phones</main>", encoding="utf-8")
            (root / "compare/index.html").write_text("<main>compare</main>", encoding="utf-8")

            publish(root)

            routes = (
                "phones/vivo-x500-pro/index.html",
                "phones/iphone-18-pro/index.html",
                "compare/vivo-x500-pro-vs-iphone-18-pro/index.html",
            )
            for route in routes:
                self.assertTrue((root / route).is_file(), route)

            vivo = (root / routes[0]).read_text(encoding="utf-8")
            iphone = (root / routes[1]).read_text(encoding="utf-8")
            comparison = (root / routes[2]).read_text(encoding="utf-8")
            self.assertIn('name="robots" content="index,follow"', vivo)
            self.assertIn("https://www.vivo.com/in/products/x500-pro", vivo)
            vivo_ld = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', vivo).group(1))
            self.assertEqual(vivo_ld["@type"], "WebPage")
            self.assertEqual(vivo_ld["url"], "https://coupon-world.in/phones/vivo-x500-pro/")
            self.assertTrue({"offers", "review", "aggregateRating"}.isdisjoint(vivo_ld))
            self.assertIn("₹1,49,999", vivo)
            comparison_ld = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', comparison).group(1))
            self.assertEqual(comparison_ld["@type"], "Article")
            for value in ('id="buyer-comparison"', '64 MP stabilized telephoto', '12 GB + 256 GB',
                          '192 g Eternal Black', '197 g for Apex Orange', 'extender is sold separately',
                          'href="/phones/vivo-x200-pro/"', 'href="/phones/new-india-mobiles/vivo-x500-pro-max/"'):
                self.assertIn(value, vivo)
            self.assertIn("https://www.apple.com/in/iphone-18-pro/", iphone)
            self.assertIn("Up to 50% in about 15 min", iphone)
            self.assertIn("60 W or higher adapter", iphone)
            self.assertIn("Up to 25 W with compatible MagSafe or Qi2 equipment", iphone)
            self.assertNotIn(">60 W charging</small>", iphone)
            self.assertNotIn(">35 W charging</small>", iphone)
            for marker in ('id="buyer-comparison"', 'id="buyer-variants"', 'id="buyer-faq"', "4× dedicated telephoto", "8× optical-quality", "/phones/apple-iphone-17-pro/"):
                self.assertIn(marker, iphone)
            self.assertNotIn('id="buyer-variants"', vivo)
            self.assertNotIn('id="buyer-variants"', comparison)
            self.assertIn("Would you choose the vivo X500 Pro over the iPhone 18 Pro?", comparison)
            self.assertIn("₹1,49,999", comparison)
            self.assertIn("₹1,64,900", comparison)
            self.assertIn("₹1,64,900", iphone)
            self.assertNotIn("₹1,79,900", iphone + comparison)
            self.assertIn('name="robots" content="index,follow"', iphone)
            schema = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', iphone).group(1))
            self.assertEqual(schema["@type"], "WebPage")
            self.assertEqual(schema["url"], "https://coupon-world.in/phones/iphone-18-pro/")
            self.assertIn("/6.3%22-display-256gb-silver", iphone)
            self.assertNotIn("offers", schema)
            self.assertNotIn("review", schema)
            self.assertNotIn("aggregateRating", schema)

            root_xml = ET.parse(root / "sitemap.xml").getroot()
            locs = {node.text for node in root_xml.iter() if node.tag.endswith("loc")}
            for route in (
                "https://coupon-world.in/phones/vivo-x500-pro/",
                "https://coupon-world.in/phones/iphone-18-pro/",
                "https://coupon-world.in/compare/vivo-x500-pro-vs-iphone-18-pro/",
            ):
                self.assertIn(route, locs)


if __name__ == "__main__":
    unittest.main()
