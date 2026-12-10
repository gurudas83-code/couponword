"""New India phones must be discoverable on the home page and in public research.

This does not certify live retailer prices, exact SKUs or Google indexing.
"""
import json
import unittest
from pathlib import Path
from xml.etree import ElementTree as ET

from python.india_missing_eight_pages import import_eight
from python.india_recent_eight_import import APPROVED, HUB, MODE, PUBLIC_DATA_NAME, build_recent

ROOT = Path(__file__).resolve().parent
THREE = {"samsung|galaxy f70 5g", "redmi|17c 5g", "realme|p4s lite"}


class NewMobileVisibleTests(unittest.TestCase):
    def test_unique_251_models_with_strict_research_gates(self):
        core = json.loads((ROOT / "data/mobile_research_catalogue.json").read_text(encoding="utf-8"))
        market = import_eight()
        recent = build_recent()
        self.assertEqual((len(core["model_cards"]), len(market["model_cards"]),
                          len(recent["model_cards"])), (232, 8, 15))
        keys = [c["model_key"] for group in (core, market, recent) for c in group["model_cards"]]
        self.assertEqual(len(keys), len(set(keys)))
        self.assertEqual(len(keys), 255)
        self.assertEqual(len(APPROVED), 15)
        self.assertTrue(THREE.issubset({c["model_key"] for c in recent["model_cards"]}))
        for card in recent["model_cards"]:
            self.assertTrue(card["recent_source_intake"])
            self.assertEqual(card["status"], "RESEARCH_ONLY")
            self.assertIsNone(card["photo"])
            self.assertFalse(card["verified_retailer_links"])
            self.assertNotIn("price", card)
            self.assertNotIn("stock", card)

    def test_homepage_recent_links_no_longer_depend_on_client_fetch(self):
        home = (ROOT / "index.html").read_text(encoding="utf-8")
        js = (ROOT / "mobile-research-preview.js").read_text(encoding="utf-8")
        self.assertRegex(home, r'id="mobileResearchNew" aria-labelledby="mobileResearchNewTitle">')
        self.assertIn('href="' + HUB + '"', home)
        self.assertIn("<!-- CW_HOME_RECENT_CARDS -->", home)
        self.assertIn("india_recent_manufacturer_research.json", js)  # Finder still uses actual model intake
        self.assertNotIn("renderNewNoteworthy", js)
        for placeholder in (
            "Loading recently added phones", "Loading verified mobile research",
            "Loading phone catalogue", "Loading existing mobile research",
        ):
            self.assertNotIn(placeholder, home)

    def test_built_hub_and_data_have_usable_discovery_paths(self):
        public = ROOT / "public"
        if not (public / "sitemap.xml").exists():
            self.skipTest("Run after approved public build")
        payload = json.loads((public / "data" / PUBLIC_DATA_NAME).read_text(encoding="utf-8"))
        self.assertEqual(payload["mode"], MODE)
        self.assertEqual(len(payload["model_cards"]), 15)
        home = (public / "index.html").read_text(encoding="utf-8")
        sources = home.split('id="indiaPhoneSources"', 1)[1].split('</section>', 1)[0]
        self.assertIn('href="/phones/"', sources)
        self.assertNotIn('Manufacturer page ↗', sources)
        self.assertNotIn('Karbonn Rebel', sources)
        self.assertIn('Source-checked phone answers', sources)
        self.assertIn('Specs reviewed · Current prices not verified here', home)
        from html.parser import HTMLParser

        class RecentProbe(HTMLParser):
            def __init__(self):
                super().__init__()
                self.links = []
                self.keys = []

            def handle_starttag(self, tag, attrs):
                attrs = dict(attrs)
                if attrs.get("class") == "research-model-name-link":
                    self.links.append(attrs["href"])
                if tag == "article" and "cw-home-recent-brief" in attrs.get("class", "").split():
                    self.keys.append(attrs["data-mobile-model-card"])

        section = home.split('id="mobileResearchNew"', 1)[1].split("</section>", 1)[0]
        parser = RecentProbe()
        parser.feed(section)
        self.assertEqual(len(parser.keys), 6)
        self.assertEqual(len(set(parser.keys)), 6)
        self.assertEqual(len(parser.links), 6)
        self.assertIn('23 recently added phones', section)
        self.assertNotIn('CW_HOME_RECENT_CARDS', section)
        self.assertIn('href="/phones/all/"', home)
        self.assertNotIn('India phone repository: all 268 phones', home)
        for link in parser.links:
            self.assertTrue((public / link.strip("/") / "index.html").is_file(), link)
        html = (public / HUB.lstrip("/") / "index.html").read_text(encoding="utf-8")
        self.assertIn('rel="canonical" href="https://coupon-world.in' + HUB + '"', html)
        for name in ("Galaxy F70 5G", "17C 5G", "P4s Lite"):
            self.assertIn(name, html)
        urls = [node.text for node in ET.parse(public / "sitemap.xml").getroot().iter()
                if node.tag.endswith("}loc")]
        self.assertIn("https://coupon-world.in" + HUB, urls)
        self.assertFalse(any("recent-source|" in url for url in urls))


if __name__ == "__main__":
    unittest.main()