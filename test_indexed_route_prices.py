import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from python.indexed_route_prices import block, k14x, publish_indexed_price_references, tv75


class IndexedPriceReferencesTest(unittest.TestCase):
    def test_samsung_amounts_and_variants(self):
        text = block(["Galaxy A36 5G", "Galaxy A56 5G"], True)
        for word in ("₹29,999", "₹34,239", "₹32,999", "₹41,999", "₹33,999", "8 GB / 128 GB",
                     "314448", "314442", "400049", "325048", "₹42,999", "Awesome Midnight Blue"):
            self.assertIn(word, text)
        self.assertIn("/dp/B0HJ1YVT1V?tag=guru07cc-21", text)
        self.assertIn("दाम Amazon पर देखें", text)

    def test_tv_and_phone_noncomparable_offers(self):
        self.assertIn("₹93,490", tv75(False))
        self.assertIn("75NU885BPLA", tv75(False))
        self.assertIn("₹98,843", tv75(True))
        self.assertIn("₹69,999", tv75(True))
        self.assertIn("24 Dec 2026", tv75(True))
        self.assertIn("₹72,999", tv75(True))
        self.assertNotIn("₹2,54,990", tv75(False))
        self.assertIn("not the 4 GB / 64 GB listing", k14x(False))
        self.assertIn("₹14,999", k14x(False))

    def test_college_and_iqoo_evidence(self):
        self.assertIn("₹17,999", block(["realme P3 5G"], False))
        self.assertIn("119200484", block(["realme P3 5G"], False))
        self.assertIn("₹19,499", block(["vivo T4x 5G"], True))
        self.assertIn("₹16,999", block(["realme P3 5G"], False))
        self.assertIn("itm69060f73d27e8", block(["realme P3 5G"], False))
        self.assertIn("same-variant shop price not verified", block(["realme P3 5G"], False))
        self.assertIn("314879", block(["vivo T4x 5G"], True))
        self.assertNotIn("₹15,994", block(["vivo T4x 5G"], True))
        self.assertIn("commission", block(["realme P3 5G"], False))

        with TemporaryDirectory() as d:
            root = Path(d)
            parts = ("answers/5g-mobile-under-20000/index.html", "hi/answers/5g-mobile-under-20000/index.html")
            for rel, variant in zip(parts, ("4 GB RAM / 128 GB", "4 GB RAM / 64 GB")):
                p = root / rel
                p.parent.mkdir(parents=True)
                p.write_text('<main><article class="answer-model"><h3>iQOO Z11 Lite 5G</h3><p>' + variant + '</p></article></main>')
            self.assertEqual(publish_indexed_price_references(root), 1)
            page = (root / parts[0]).read_text()
            self.assertIn("₹19,999", page)
            self.assertIn("out of stock", page)
            self.assertNotIn("cw-indexed-iqoo-z11", (root / parts[1]).read_text())
            self.assertEqual(publish_indexed_price_references(root), 0)

    def test_unrelated_route_and_crawl_flags_unchanged(self):
        with TemporaryDirectory() as d:
            root = Path(d)
            def page(rel, body):
                p = root / rel
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_text('<head><meta name="robots" content="noindex,follow"></head><main>' + body + '</main>')
                return p
            relevant = page("answers/galaxy-a36-vs-galaxy-a56/index.html", "Pair")
            unrelated = page("answers/index.html", "Answers")
            expected = unrelated.read_text()
            self.assertEqual(publish_indexed_price_references(root), 1)
            self.assertIn('content="noindex,follow"', relevant.read_text())
            self.assertEqual(unrelated.read_text(), expected)
            self.assertEqual(publish_indexed_price_references(root), 0)
