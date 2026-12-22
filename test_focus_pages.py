"""The six focus pages answer first, keep their prices, and compute what they claim."""
import re
import unittest
from pathlib import Path

from python.focus_pages import angle, distance, hours

PUBLIC = Path(__file__).resolve().parent / "public"
PAGES = ("tvs/75-inch/index.html", "hi/tvs/75-inch/index.html", "tvs/how-to-choose/index.html", "answers/galaxy-a36-vs-galaxy-a56/index.html",
         "hi/answers/galaxy-a36-vs-galaxy-a56/index.html", "hi/seo/battery-mah-vs-real-runtime.html")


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

    def test_home_pages_link_to_them(self):
        home = (PUBLIC / "index.html").read_text("utf-8") + (PUBLIC / "hi/index.html").read_text("utf-8")
        for name in PAGES:
            self.assertIn('href="/' + name.removesuffix("index.html") + '"', home)


if __name__ == "__main__":
    unittest.main()
