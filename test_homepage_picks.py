import re
import tempfile
import unittest
from pathlib import Path

from scripts.build_public_pages import build


class HomepagePicksTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.folder = tempfile.TemporaryDirectory()
        cls.root = build(Path(cls.folder.name) / "public")
        markup = (cls.root / "index.html").read_text(encoding="utf-8")
        start = markup.index('id="startHere"')
        cls.block = markup[start:markup.index("</section>", start)]

    @classmethod
    def tearDownClass(cls):
        cls.folder.cleanup()

    def test_block_has_phones_tvs_and_disclosure(self):
        self.assertIn("Start here: source-checked phones and TVs", self.block)
        self.assertGreaterEqual(self.block.count('class="cw-pick"'), 6)
        self.assertIn("As an Amazon Associate I earn from qualifying purchases.", self.block)
        self.assertIn("not a ranking", self.block)
        self.assertIn("dated checks, not live prices", self.block)

    def test_tv_preview_keeps_all_selected_models_in_native_disclosure(self):
        from python.homepage_picks import tv_cards
        tvs = self.block.split("Gaming TVs for PS5 / Xbox", 1)[1]
        first, rest = tvs.split('<details class="cw-pick-more-tvs">', 1)
        self.assertEqual(first.count('class="cw-pick"'), 4)
        self.assertEqual(rest.count('class="cw-pick"'), len(tv_cards()) - 4)
        self.assertIn('href="/tvs/"', rest)

    def test_every_amazon_link_is_tagged_and_sponsored(self):
        links = re.findall(r'<a[^>]+href="(https://www\.amazon\.in[^"]*)"[^>]*>', self.block)
        self.assertGreaterEqual(len(links), 6)
        for tag in re.findall(r'<a[^>]+href="https://www\.amazon\.in[^>]*>', self.block):
            self.assertIn("tag=guru07cc-21", tag)
            self.assertRegex(tag, r'rel="[^"]*sponsored[^"]*"')

    def test_prices_are_dated_and_sourced(self):
        prices = re.findall(r'<p class="cw-pick-price">([^<]*)</p>', self.block)
        self.assertTrue(prices)
        for line in prices:
            self.assertIn(" GB + ", line, "price must name the RAM + storage variant it was checked for")
            self.assertRegex(line, r"₹[\d,]+(?: for \d+ GB \+ \d+ GB)? on [A-Za-z ]+ · price checked \d{1,2} [A-Z][a-z]{2} \d{4}$")

    def test_internal_links_exist_and_no_fake_claims(self):
        for href in set(re.findall(r'href="(/(?:phones|tvs)/[^"]+/)"', self.block)):
            self.assertTrue((self.root / href.strip("/") / "index.html").exists(), href)
        self.assertNotRegex(self.block, r"(?i)best seller|only \d+ left|hurry|\d(\.\d)? ?★|\d+ (ratings|reviews)\b")


if __name__ == "__main__":
    unittest.main()
