"""Buyer-guide sections on phone pages: every fact sourced, every price dated."""
import json
import re
import unittest
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PUBLIC = ROOT / "public"
GUIDES = json.loads((ROOT / "data/phone_page_guides.json").read_text(encoding="utf-8"))["guides"]


class GuideDataTests(unittest.TestCase):
    def test_every_fact_has_an_https_source_and_prices_are_dated(self):
        for slug, guide in GUIDES.items():
            with self.subTest(slug=slug):
                price = guide["price"]
                date.fromisoformat(price["current_checked"])
                self.assertTrue(price["current_source"].startswith("https://"))
                self.assertTrue(price["launch_source"].startswith("https://"))
                for row in price["rows"]:
                    self.assertIsInstance(row["current"], int)
                for item in guide["faq"]:
                    self.assertTrue(item["source"].startswith("https://"), item["q"])
                self.assertTrue(guide["new"]["source"].startswith("https://"))
                self.assertTrue(guide["fit"]["source"].startswith("https://"))
                self.assertLessEqual(len(guide["title"] + " | Coupon World"), 65)
                # No rating, score or ranking language in a guide.
                text = json.dumps(guide, ensure_ascii=False).casefold()
                for word in ("rating:", "/10", "stars", "best phone", "ranked"):
                    self.assertNotIn(word, text)


@unittest.skipUnless((PUBLIC / "phones/apple-iphone-17/index.html").is_file(), "build public/ first")
class GuidePageTests(unittest.TestCase):
    def test_guide_page_shows_price_faq_and_sources(self):
        for slug, guide in GUIDES.items():
            page = (PUBLIC / "phones" / slug / "index.html").read_text(encoding="utf-8")
            with self.subTest(slug=slug):
                self.assertIn(f"<title>{guide['title'].replace('&', '&amp;')} | Coupon World</title>", page)
                self.assertIn('id="price"', page)
                self.assertIn('"@type": "FAQPage"', page)
                self.assertEqual(page.count("<details><summary>"), len(guide["faq"]))
                for row in guide["price"]["rows"]:
                    self.assertIn(f"{row['current']:,}".replace(",", ""), re.sub(r"[₹,]", "", page))
                self.assertIn(guide["price"]["current_source"], page)
                for topic in guide.get("resolved_unknowns", []):
                    if "<h2>Unknowns</h2>" in page:
                        unknowns = page.split("<h2>Unknowns</h2>", 1)[1][:600]
                        self.assertNotIn(topic, unknowns)


if __name__ == "__main__":
    unittest.main()
