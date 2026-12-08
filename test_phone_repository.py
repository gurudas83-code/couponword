"""The India phone repository lists every researched phone once, on one page."""
import json
import re
import unittest
from pathlib import Path

PUBLIC = Path(__file__).with_name("public")


@unittest.skipUnless((PUBLIC / "phones/all/index.html").is_file(), "build public/ first")
class PhoneRepositoryTests(unittest.TestCase):
    def setUp(self):
        self.html = (PUBLIC / "phones/all/index.html").read_text(encoding="utf-8")
        self.directory = json.loads((PUBLIC / "data/phone_directory.json").read_text(encoding="utf-8"))

    def test_every_phone_listed_once_with_a_working_link(self):
        cards = re.findall(r'<article class="repo-phone" id="([^"]+)"', self.html)
        self.assertGreaterEqual(len(cards), 260)
        self.assertEqual(len(cards), len(set(cards)))
        self.assertIn(f"all {len(cards)} phones", self.html)
        for entry in self.directory["phones"].values():
            url = entry["url"]
            if url.startswith("/phones/all/#"):
                self.assertIn(f'id="{url.split("#", 1)[1]}"', self.html)
            else:
                self.assertTrue((PUBLIC / url.strip("/") / "index.html").is_file(), url)

    def test_reachable_indexable_and_not_a_ranking(self):
        self.assertIn('name="robots" content="index,follow', self.html)
        self.assertIn("https://coupon-world.in/phones/all/", (PUBLIC / "sitemap.xml").read_text(encoding="utf-8"))
        for page in ("index.html", "phones/index.html", "seo/top-30-phone-research-india.html"):
            self.assertIn('href="/phones/all/"', (PUBLIC / page).read_text(encoding="utf-8"), page)
        self.assertIn("It is not a ranking", self.html)
        self.assertNotIn('"@type": "Offer"', self.html)


if __name__ == "__main__":
    unittest.main()
