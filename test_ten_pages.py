"""The ten pages: dated by their own prices, answered first, and never at odds with their picks."""
import json
import re
import unittest
from pathlib import Path

from python import ten_pages as ten

PUBLIC = Path(__file__).resolve().parent / "public"


class ShortAnswers(unittest.TestCase):
    def test_fee_and_notify_only_prevent_an_under_ten_recommendation(self):
        def render(over):
            cards = ""
            for name, price, status in (("Samsung Galaxy F05", "9,999", over),
                                        ("Redmi A3x", "8,999", ""),
                                        ("Lava Bold N2 Lite", "11,499", 'data-over-budget="true"')):
                notice = "Notify Me" if name == "Redmi A3x" else ""
                cards += (f'<article class="cw-pick"><h3><a href="/">{name}</a></h3>'
                          f'<div {status}>{notice} ₹{price} · 2 Jan 2027</div></article>')
            return ten.lift('<head><title>T</title></head><main><h1>H</h1>' + cards + '</main>',
                            "/seo/phones-under-10000.html")
        blocked = render('data-over-budget="true"')
        self.assertIn("None of these three", blocked)
        self.assertNotIn("Start with the", blocked)
        self.assertEqual(blocked.count("Over budget"), 2)
        self.assertNotIn("None of these three", render(""))
        self.assertIn("107.1 cm", ten.PAGES["/tvs/42-inch/"][1])


@unittest.skipUnless((PUBLIC / "index.html").is_file(), "build public/ first")
class TenPages(unittest.TestCase):
    def setUp(self):
        self.pages = {r: ten.file_of(PUBLIC, r).read_text("utf-8") for r in ten.PAGES}

    def test_title_month_is_the_newest_price_on_the_page(self):
        for route, page in self.pages.items():
            title = re.search(r"<title>(.*?)</title>", page)[1]
            stamp = ten.month(ten.picks(page), page, route.startswith("/hi/"))
            self.assertTrue(stamp and f"({stamp})" in title, title)
            self.assertNotRegex(title, r"(?i)today|आज")
            self.assertLessEqual(len(title), 65, title)

    def test_table_and_opening_repeat_the_picks(self):
        for route, page in self.pages.items():
            self.assertLessEqual(page.count('class="ten-answer"'), 1, route)
            if block := re.search(r'<div class="ten-answer">.*?</div>', page, re.S):
                known = {p["price"] for p in ten.picks(page)} | {"₹10,000"}
                self.assertLessEqual({x for x in re.findall(r"₹[\d,]*\d", block[0])}, known, route)

    def test_faq_markup_is_visible_text(self):
        for route, page in self.pages.items():
            for raw in re.findall(r'<script type="application/ld\+json">(.*?)</script>', page, re.S):
                node = json.loads(raw)
                if node.get("@type") == "FAQPage":
                    for q in node["mainEntity"]:
                        self.assertIn(f"<summary>{ten.escape(q['name'], quote=False)}</summary>", page.replace("&#x27;", "'"), route)

    def test_both_homepages_lead_to_them(self):
        home, hindi = (PUBLIC / "index.html").read_text("utf-8"), (PUBLIC / "hi/index.html").read_text("utf-8")
        for route in ten.PAGES:
            self.assertIn(f'href="{route}"', home)
            if route.startswith("/hi/"):
                self.assertIn(f'href="{route}"', hindi)


if __name__ == "__main__":
    unittest.main()
