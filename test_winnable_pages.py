import json
import re
import unittest
from pathlib import Path

PUBLIC = Path(__file__).resolve().parent / "public"
EB12 = PUBLIC / "accessories/earbuds-20/eb12/index.html"


@unittest.skipUnless(EB12.is_file(), "build public/ first")
class Built(unittest.TestCase):
    def test_buds_page_answers_by_phone_before_the_spec_table(self):
        markup = EB12.read_text("utf-8")
        self.assertEqual(markup.count("<h1"), 1)
        self.assertEqual(markup.count('id="phone-fit"'), 1)
        self.assertLess(markup.index('id="phone-fit"'), markup.index("<h2>Specifications</h2>"))
        self.assertLessEqual(len(re.search(r"<title>(.*?)</title>", markup).group(1)), 65)
        for fact in ("LHDC 4.0 or later", "OxygenOS 15.0.1", "iPhones do not get it", "21.5 h", "Reviewers differ on Hi-Res", "25.5 h", "not the case"):
            self.assertIn(fact, markup)
        for stale in ("specifications in India</h1>", "data-price-observations", "Verified product on", "Manufacturer source", "43 hours on the box"):
            self.assertNotIn(stale, markup)

    def test_exact_india_buyer_decisions(self):
        markup = EB12.read_text("utf-8")
        for fact in ("5 V / 2 A (10 W)", "no wall adapter listed", "20 h 18 min", "Peak ANC dB is not an overall noise-isolation score", "Questions from Google suggestions", "not measured search volumes"):
            self.assertIn(fact, markup)
        self.assertNotIn("No, if you use an iPhone", markup)
        buds3 = (PUBLIC / "accessories/oneplus-buds-3/index.html").read_text("utf-8")
        for fact in ("LHDC 4.0 or later", "5.5 h", "24 h", "up to 4 h for calls", "up to 2 h of music", "up to 7 h in total", "select OnePlus phones using Pro Gaming mode", "not proof of better real-world isolation"):
            self.assertIn(fact, buds3)
        self.assertNotIn("claims stronger noise cancelling", buds3)

    def test_earbud_spec_tables_fit_a_phone_screen(self):
        # category-research.css gives these tables min-width:540px, which cut the values off.
        for page in (PUBLIC / "accessories/earbuds-20").glob("eb*/index.html"):
            markup = page.read_text("utf-8")
            if "eb-table" in markup:
                self.assertIn(".eb-table{min-width:0}", markup, page)

    def test_answers_are_linked_from_pages_about_the_same_product(self):
        for route, target in (("phones/samsung-galaxy-a55-5g", "/answers/galaxy-a36-vs-galaxy-a56/"), ("hi/phones/samsung-galaxy-a55-5g", "/hi/answers/galaxy-a36-vs-galaxy-a56/"),
                              ("phones/oneplus-13", "/accessories/earbuds-20/eb12/")):
            self.assertEqual((PUBLIC / route / "index.html").read_text("utf-8").count(f'href="{target}"'), 1, route)

    def test_search_opens_the_buds_page_and_questions_come_early(self):
        rows = json.loads((PUBLIC / "data/home_search_index.json").read_text("utf-8"))
        self.assertIn("/accessories/earbuds-20/eb12/", [r["u"] for r in rows if r["n"] == "OnePlus Buds Pro 3"])
        home = (PUBLIC / "index.html").read_text("utf-8")
        # The questions have their own box, reached from a button above every box.
        self.assertLess(home.index('href="#box-questions"'), home.index('id="researchCategoriesTitle"'))
        self.assertLess(home.index('id="box-questions"'), home.index('id="home-questions"'))
        self.assertLess(home.index('id="home-questions"'), home.index('id="box-guides"'))

    def test_indexed_hubs_answer_before_prices(self):
        for name in ("compare/index.html", "hi/compare/index.html", "tvs/index.html", "hi/tvs/index.html", "accessories/earbuds-20/index.html",
                     "seo/gaming-phone-buying-guide.html", "guides/index.html"):
            markup = (PUBLIC / name).read_text("utf-8")
            self.assertEqual(markup.count('id="answer-first"'), 1, name)
            self.assertEqual(markup.count("<h1"), 1, name)
            self.assertLessEqual(len(re.search(r"<title>(.*?)</title>", markup).group(1)), 65, name)
            self.assertEqual(len(re.findall(r'<meta name="description"', markup)), 1, name)
            if 'id="cw-front-prices"' in markup:
                self.assertLess(markup.index('id="answer-first"'), markup.index('id="cw-front-prices"'), name)


if __name__ == "__main__":
    unittest.main()
