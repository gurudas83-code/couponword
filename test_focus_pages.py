"""The six focus pages answer first, keep their prices, and compute what they claim."""
import re
import unittest
from pathlib import Path

from python.focus_pages import angle, distance, hours

PUBLIC = Path(__file__).resolve().parent / "public"
PAGES = ("tvs/75-inch/index.html", "hi/tvs/75-inch/index.html", "tvs/how-to-choose/index.html", "answers/galaxy-a36-vs-galaxy-a56/index.html",
         "hi/answers/galaxy-a36-vs-galaxy-a56/index.html", "hi/seo/battery-mah-vs-real-runtime.html")


class PairedPriceEvidenceTest(unittest.TestCase):
    def test_only_a_single_exact_flipkart_row_is_read(self):
        from python.focus_pages import _front_price
        def render(rows):
            return '<section id="cw-front-prices"><h3>A36</h3><ul>' + rows + '</ul></section>'
        def row(store, url, variant, date, price):
            number = f'<strong class="cw-front-amount">₹{price}</strong> · ' if price else ""
            return (f'<li>{number}<a href="{url}">{store}</a><span class="cw-front-store-note">'
                    f'{variant} · Blue · <time datetime="{date}">{date}</time> · In stock when checked</span></li>')
        wrong_variant = row("Flipkart", "https://www.flipkart.com/x", "12 GB / 256 GB", "2026-12-22", "40,000")
        wrong_seller = row("Croma", "https://www.croma.com/x", "8 GB / 128 GB", "2026-12-22", "20,000")
        right = row("Flipkart", "https://www.flipkart.com/x", "8 GB / 128 GB", "2026-12-21", "29,999")
        link_only = row("Flipkart", "https://www.flipkart.com/x", "8 GB / 128 GB", "2026-12-21", "")
        self.assertEqual(_front_price(render(wrong_seller + wrong_variant + right), "A36"), (29999, "2026-12-21", "Blue"))
        self.assertIsNone(_front_price(render(wrong_variant + wrong_seller + link_only), "A36"))

    def test_gap_needs_named_colour_and_recorded_stock(self):
        from python.focus_pages import _front_price
        from python.priority_price_front import listing, price_rows
        def read(variant, condition):
            row = listing("Flipkart", variant, 29999, "https://www.flipkart.com/x", "2026-12-23", condition)
            return _front_price('<section id="cw-front-prices"><h3>A36</h3><ul>' + price_rows([row]) + '</ul></section>', "A36")
        stock = "In stock when checked"
        self.assertIsNone(read("8 GB / 128 GB · Dark Blue", ""))
        self.assertIsNone(read("8 GB / 128 GB · Dark Blue", "Out of stock"))
        self.assertIsNone(read("8 GB / 128 GB", stock))
        self.assertIsNone(read("8 GB / 128 GB · check colour with seller", stock))
        self.assertEqual(read("8 GB / 128 GB · Dark Blue", stock), (29999, "2026-12-23", "Dark Blue"))


class Sums(unittest.TestCase):
    def test_geometry_matches_the_published_40_degree_rule(self):
        self.assertAlmostEqual(distance(75, 40), 7.5, delta=.1)  # Samsung: 7.5 ft
        self.assertAlmostEqual(distance(55, 40), 5.5, delta=.1)
        self.assertEqual(angle(75, 7.5), 40)

    def test_hours(self):
        self.assertEqual(hours(5000, .93, 1.31), "15–21 घंटे")


@unittest.skipUnless((PUBLIC / PAGES[0]).is_file(), "build public/ first")
class Built(unittest.TestCase):
    def test_answer_comes_before_prices(self):
        for name in PAGES:
            markup = (PUBLIC / name).read_text("utf-8")
            self.assertEqual(markup.count('id="answer-first"'), 1, name)
            self.assertEqual(markup.count("<h1"), 1, name)
            if "battery" not in name:
                self.assertEqual(markup.count('id="cw-front-prices"'), 1, name)
                self.assertLess(markup.index('id="answer-first"'), markup.index('id="cw-front-prices"'), name)
            self.assertLessEqual(len(re.search(r"<title>(.*?)</title>", markup).group(1)), 65, name)

    def test_nothing_is_said_twice(self):
        for name in PAGES:
            markup = (PUBLIC / name).read_text("utf-8")
            for old in ("Dated store prices first", "पहले दर्ज दुकान भाव", "<h2>Short answer</h2><p>The A56", 'class="answer-rail"', 'class="budget-lanes"', "Illustration · not a photo of this model." if name.startswith("hi/") else "4 models with prices"):
                self.assertNotIn(old, markup, name)
            if "galaxy-a36" in name:
                launch = re.search(r'<section id="cw-indexed-price-reference".*?</section>', markup, re.S).group(0)
                self.assertEqual(launch.count("₹"), 2, name)
                self.assertNotIn("flipkart.com", launch, name)

    def test_heating_answer_shows_both_phones_and_owner_reports(self):
        for name in PAGES:
            if "galaxy-a36" not in name:
                continue
            markup = (PUBLIC / name).read_text("utf-8")
            block = re.search(r'<section class="cw-topic" id="a36-heating">.*?</section>', markup, re.S).group(0)
            for needed in ("43.5 °C", "49 °C", "22 °C", "notebookcheck.net", "r2.community.samsung.com"):
                self.assertIn(needed, block, name)
            self.assertIn('"dateModified":"2026-12-25"', markup.replace('": "', '":"'), name)
            self.assertLess(markup.index('id="answer-first"'), markup.index('id="a36-heating"'), name)

    def test_home_pages_link_to_them(self):
        home = (PUBLIC / "index.html").read_text("utf-8") + (PUBLIC / "hi/index.html").read_text("utf-8")
        for name in PAGES:
            self.assertIn('href="/' + name.removesuffix("index.html") + '"', home)


if __name__ == "__main__":
    unittest.main()
