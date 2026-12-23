"""The Hindi buyer pages: specs match the phone records, prices are dated, links work."""
import json
import re
import unittest
from datetime import date
from pathlib import Path

from python.budget_picks import seen
from python.hindi_buyer_pages import PAGES, PARENTS, PHONES, price_line

PUBLIC = Path(__file__).resolve().parent / "public"


def text(markup):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", markup))


class Prices(unittest.TestCase):
    def test_gap_is_the_difference_of_the_two_checks(self):
        a, b = seen(PHONES["F16"][1]), seen(PHONES["M17e"][1])
        line = price_line("F16", "M17e", date.fromisoformat(max(a[4], b[4])))
        self.assertIn(f"₹{abs(a[0] - b[0]):,}", line)

    def test_old_prices_drop_out(self):
        self.assertNotIn("₹", price_line("F16", "M17e", date(2027, 6, 1)))


@unittest.skipUnless((PUBLIC / PARENTS.lstrip("/") / "index.html").is_file(), "build public/ first")
class Built(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pages = {r: (PUBLIC / r.lstrip("/") / "index.html").read_text("utf-8") for r in PAGES}
        rows = {p["n"]: p for p in json.loads((PUBLIC / "data/assistant_knowledge.json").read_text("utf-8"))["phones"]}
        cls.specs = {s: rows[n]["s"] for s, (n, _) in PHONES.items()}
        cls.facts = {s: rows[n]["x"] for s, (n, _) in PHONES.items()}

    def test_head(self):
        for route, markup in self.pages.items():
            title = re.search(r"<title>(.*?)</title>", markup).group(1)
            description = re.search(r'<meta name="description" content="([^"]*)"', markup).group(1)
            self.assertLessEqual(len(title), 65, route)
            self.assertLessEqual(len(description), 160, route)
            self.assertEqual(markup.count("<h1"), 1, route)
            self.assertEqual(re.findall(r'rel="canonical" href="([^"]+)"', markup), [f"https://coupon-world.in{route}"])
            self.assertEqual(markup.count("application/ld+json"), 1, route)
            json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', markup).group(1))
            self.assertNotIn("noindex", markup, route)
            if route != PARENTS:
                self.assertNotIn("hreflang", markup, route)
                self.assertNotIn("galaxy-a36-vs-galaxy-a56", markup.split("<main")[0], route)

    def test_recorded_specs_still_say_the_same(self):
        s = self.specs
        self.assertEqual([s[k]["mah"] for k in ("F16", "M17e", "A17", "3a", "X7 Pro", "P3", "T4x")], [5000, 6000, 5000, 5000, 6550, 6000, 6500])
        self.assertEqual([s[k]["w"] for k in ("F16", "M17e", "3a", "X7 Pro", "P3", "T4x")], [25, 25, 50, 90, 45, 44])
        self.assertEqual([s[k]["front"] for k in ("F16", "M17e", "3a", "X7 Pro", "P3", "T4x")], [13, 8, 32, 20, 16, 8])
        self.assertEqual([s[k]["hz"] for k in ("F16", "M17e", "3a", "X7 Pro", "P3", "T4x")], [90, 120, 120, 120, 120, 120])
        self.assertEqual([s[k].get("sec") for k in ("F16", "M17e", "A17", "3a", "X7 Pro", "P3", "T4x")], [6, 6, 6, 6, 4, None, 3])
        self.assertEqual([s[k]["inch"] for k in ("F16", "M17e", "A17", "3a", "X7 Pro", "P3", "T4x")], [6.7, 6.7, 6.7, 6.77, 6.67, 6.67, 6.72])
        self.assertEqual(s["F16"]["chip"], s["M17e"]["chip"])
        self.assertEqual((s["M17e"]["res"], s["A17"]["ois"], s["3a"]["ip"]), ("720x1600".replace("x", " x "), "YES", "IP64"))
        self.assertIn("FHD+", self.facts["F16"]["Display details"])
        self.assertEqual(self.facts["M17e"]["Security update policy"], "31 January 2032")
        self.assertIn("Not supported", self.facts["T4x"]["Storage expansion"])

    def test_lab_results_match_the_record(self):
        models = {m["model_key"]: m["metrics"] for m in json.loads((Path(__file__).parent / "data/mobile_independent_test_evidence.json").read_text("utf-8"))["models"]}
        page = text(self.pages["/hi/compare/nothing-phone-3a-vs-poco-x7-pro/"])
        for key in ("nothing|phone 3a", "poco|x7 pro"):
            for m in models[key]:
                if m["protocol"].startswith("Notebookcheck"):
                    self.assertIn("{} घंटे {} मिनट".format(*re.findall(r"\d+", m["value"])), page)
                elif m["label"].startswith("Genshin"):
                    self.assertIn(f'{m["value"]:g} fps', page)
                if m["source_name"] == "Notebookcheck":
                    self.assertIn(m["source_url"], self.pages["/hi/compare/nothing-phone-3a-vs-poco-x7-pro/"])

    def test_internal_links_exist(self):
        for route, markup in self.pages.items():
            for href in re.findall(r'<a [^>]*href="(/[^"#?]*)', markup):
                target = PUBLIC / href.lstrip("/")
                self.assertTrue((target / "index.html").is_file() if href.endswith("/") else target.is_file(), f"{route} -> {href}")

    def test_readers_and_crawlers_can_find_them(self):
        sitemap = (PUBLIC / "sitemap.xml").read_text("utf-8")
        home = (PUBLIC / "hi/index.html").read_text("utf-8")
        for route in PAGES:
            self.assertEqual(sitemap.count(f"https://coupon-world.in{route}<"), 1, route)
            self.assertIn(f'href="{route}"', home)


if __name__ == "__main__":
    unittest.main()
