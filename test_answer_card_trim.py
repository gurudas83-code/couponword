import re
import tempfile
import unittest
from pathlib import Path

from python.answer_card_trim import trim

CARD = ('<article class="answer-model"><h3><a href="{link}">OnePlus N6 Lite</a></h3><p>4 GB RAM / 64 GB storage</p>'
        '<p>Budget evidence checked: 3 Nov 2026. <a href="https://x">Dated retailer evidence</a></p>'
        '<div class="cw-spec-sheet"><div class="spec-tiles">7000 mAh</div><div class="spec-sheet"><section><h3>Display</h3></section></div></div>'
        '<p><a href="/phones/a/">See full specifications and sources for this phone →</a></p>'
        '<section class="answer-live-price" aria-labelledby="h"><h4 id="h">Current price check</h4><p>Checks today.</p>'
        '<button type="button" class="live-price-button" data-live-price-check="oneplus|n6 lite">Check current price now</button></section>'
        '<p class="retail">Search Amazon</p></article>')


class AnswerCardTrimTests(unittest.TestCase):
    def test_phone_with_its_own_page_keeps_short_facts_only(self):
        with tempfile.TemporaryDirectory() as folder:
            page = Path(folder) / "phones/a/index.html"
            page.parent.mkdir(parents=True)
            page.write_text("x")
            card = trim(CARD.format(link="/phones/a/"), Path(folder))
        for kept in ("7000 mAh", "Search Amazon", 'data-live-price-check="oneplus|n6 lite"', "Full details and sources"):
            self.assertIn(kept, card)
        for gone in ('class="spec-sheet"', "Budget evidence checked", "aria-labelledby"):
            self.assertNotIn(gone, card)
        self.assertEqual(len(re.findall(r"<div\b", card)), card.count("</div>"))

    def test_phone_without_a_page_keeps_everything(self):
        with tempfile.TemporaryDirectory() as folder:
            for link in ("/phones/all/#a", "/phones/missing/"):
                self.assertEqual(trim(CARD.format(link=link), Path(folder)), CARD.format(link=link))

    @unittest.skipUnless(Path("public").exists(), "needs a build")
    def test_built_answers(self):
        for page in Path("public").glob("**/answers/*/index.html"):
            text = page.read_text("utf-8")
            self.assertNotRegex(text, r"removes -\d|हटाने से -\d", str(page))
            for card in re.findall(r'<article class="answer-model">.*?</article>', text, re.S):
                self.assertEqual(len(re.findall(r"<div\b", card)), card.count("</div>"), str(page))


if __name__ == "__main__":
    unittest.main()
