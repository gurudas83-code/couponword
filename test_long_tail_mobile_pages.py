import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from xml.etree import ElementTree as ET

from python.long_tail_mobile_pages import PAGES, publish


class LongTailMobilePagesTest(unittest.TestCase):
    def test_all_keyword_pages_have_three_or_more_models_and_oem_links(self):
        with TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "sitemap.xml").write_text(
                '<?xml version="1.0"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"></urlset>',
                encoding="utf-8",
            )
            urls = publish(root)
            self.assertEqual(len(urls), 8)
            self.assertTrue(all(len(keys) >= 3 for _, _, _, keys in PAGES))
            for filename, title, _, keys in PAGES:
                markup = (root / "seo" / filename).read_text(encoding="utf-8")
                self.assertIn(title, markup)
                self.assertIn('name="robots" content="index,follow"', markup)
                self.assertGreaterEqual(markup.count('class="card'), len(keys))
                self.assertGreaterEqual(markup.count("Manufacturer specifications"), len(keys))
                self.assertEqual(markup.count('class="phone-spec-dialog"'), len(keys))
                self.assertEqual(markup.count('data-phone-dialog='), len(keys))
                self.assertIn("showModal", markup)
            xml = ET.parse(root / "sitemap.xml")
            locs = {node.text for node in xml.getroot().iter() if node.tag.endswith("loc")}
            self.assertEqual(len(locs), 8)


if __name__ == "__main__":
    unittest.main()
