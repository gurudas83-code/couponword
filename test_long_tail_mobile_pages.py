import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from xml.etree import ElementTree as ET

from python.long_tail_mobile_pages import M, PAGES, publish
from python.fiveg_budget_buyer import PAGE, MOTO_4GB, MOTO_8GB, PHOTO


class LongTailMobilePagesTest(unittest.TestCase):
    def test_all_keyword_pages_have_three_or_more_models_and_oem_links(self):
        with TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "sitemap.xml").write_text(
                '<?xml version="1.0"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"></urlset>',
                encoding="utf-8",
            )
            (root / "data").mkdir()
            (root / "data/mobile_research_catalogue.json").write_text('{"model_cards":[]}', encoding="utf-8")
            path = root / PHOTO.lstrip("/")
            path.parent.mkdir(parents=True)
            path.touch()
            urls = publish(root)
            self.assertEqual(len(urls), 8)
            self.assertTrue(all(len(keys) >= 3 for _, _, _, keys in PAGES))
            for filename, title, _, keys in PAGES:
                markup = (root / "seo" / filename).read_text(encoding="utf-8")
                self.assertIn(title, markup)
                self.assertIn('name="robots" content="index,follow"', markup)
                self.assertGreaterEqual(markup.count('class="cw5-card"' if filename == PAGE else 'class="card'), len(keys))
                self.assertGreaterEqual(markup.count("Manufacturer specifications"), len(keys))
                self.assertEqual(markup.count('class="phone-spec-dialog"'), len(keys))
                self.assertEqual(markup.count('data-phone-dialog='), len(keys))
                self.assertIn("showModal", markup)
            buyer = (root / "seo" / PAGE).read_text(encoding="utf-8")
            self.assertLess(buyer.index('id="pick-g37"'), buyer.index('Related buying guides'))
            self.assertIn('href="#pick-m7pro"', buyer)
            self.assertIn('href="/compare/"', buyer)
            self.assertIn('Did this help you choose a phone?', buyer)
            self.assertEqual(buyer.count('<img '), 1)
            self.assertIn(PHOTO, buyer)
            moto = buyer.split('id="pick-g37"', 1)[1].split('</article>', 1)[0]
            self.assertIn(MOTO_4GB, moto)
            self.assertIn('4GB/64GB', moto)
            self.assertIn('₹14,999', moto)
            self.assertNotIn(MOTO_8GB, moto)
            self.assertEqual(M['g37']['retailer'], MOTO_8GB)
            self.assertIn('₹22,999', M['g37']['price'])
            self.assertEqual(M['p4lite']['camera'], '13MP main camera')
            realme = buyer.split('id="pick-p4lite"', 1)[1].split('</article>', 1)[0]
            self.assertIn('Below-budget price unverified', realme)
            self.assertNotIn('reliancedigital', realme)
            xml = ET.parse(root / "sitemap.xml")
            locs = {node.text for node in xml.getroot().iter() if node.tag.endswith("loc")}
            self.assertEqual(len(locs), 8)


if __name__ == "__main__":
    unittest.main()
