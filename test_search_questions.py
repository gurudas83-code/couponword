"""Buyer questions lead each page's answers, once, with a source."""
import re
import unittest
from pathlib import Path

from datetime import date
from python.search_questions import load, _budget

PUBLIC = Path(__file__).resolve().parent / "public"
INDEXED = """/hi/tvs/tv-size-calculator/ /tvs/42-inch/ /hi/tvs/75-inch/ /compare/ /tvs/how-to-choose/ /hi/answers/5g-mobile-under-30000/ /tvs/75-inch/
/seo/phones-under-10000.html /accessories/ /accessories/earbuds-20/ /seo/gaming-phone-buying-guide.html /tvs/ /answers/25000-tak-8gb-ram-mobile-college-use/ /
/hi/answers/25000-tak-8gb-ram-mobile-college-use/ /hi/answers/5g-mobile-under-20000/ /answers/ /accessories/earbuds-20/eb12/ /hi/seo/battery-mah-vs-real-runtime.html
/hi/compare/ /hi/tvs/ /answers/5g-mobile-under-30000/ /hi/answers/galaxy-a36-vs-galaxy-a56/ /answers/5g-mobile-under-25000/ /answers/galaxy-a36-vs-galaxy-a56/
/answers/5g-mobile-under-20000/ /guides/""".split()


def page(route):
    path = PUBLIC / route.lstrip("/")
    return (path / "index.html" if route.endswith("/") else path).read_text("utf-8")


class BudgetAnswerTests(unittest.TestCase):
    def test_exact_variant_and_current_prices(self):
        def item(name, price, variant="8 GB RAM / 256 GB", seen="2027-01-01", net="5G"):
            return {"n": name, "p": [price, "Flipkart", seen, variant], "s": {"net": net, "ois": "YES"}}
        rows = [item("Over", 20000), item("Future", 12000, seen="2027-01-02"),
                item("Other", 18000, "12 GB RAM / 256 GB"), item("Choice", 14999),
                item("Old", 14500, seen="2026-11-01"), item("Offline", 13000, net="4G (not 5G)"),
                dict(item("Sold", 15100), o=True)]
        for hi in (True, False):
            camera, storage = _budget(20000, rows, date(2027, 1, 1), hi)
            self.assertLess(camera[1].index("Choice"), camera[1].index("Other"))
            self.assertIn("Choice", storage[1])
            self.assertNotIn("Other", storage[1])
            for name in ("Over", "Future", "Old", "Offline", "Sold"):
                self.assertNotIn(name, camera[1] + storage[1])


@unittest.skipUnless((PUBLIC / "data/assistant_knowledge.json").is_file(), "build public/ first")
class SearchQuestionTests(unittest.TestCase):
    def test_every_indexed_page_has_the_block_once(self):
        self.assertEqual(len(INDEXED), 27)
        for route in INDEXED:
            self.assertEqual(page(route).count('id="cw-asked"'), 1, route)

    def test_research_box_links_to_the_assistant(self):
        from python.query_sections import ROUTES, ENGLISH, HINDI
        for route in set(ROUTES) | {"/hi" + r for r in ROUTES} | set(ENGLISH) | set(HINDI):
            markup = page(route)
            self.assertEqual(markup.count('id="hub-ask"'), 1, route)
            self.assertIn('/#cwAssistant?ask=', markup, route)
            self.assertIn('encodeURIComponent', markup, route)

    def test_phone_answers_lead_the_questions_panel_in_order(self):
        for route, entry in load()["phones"].items():
            for lang, prefix in (("en", ""), ("hi", "/hi")):
                if lang not in entry:
                    continue
                html = page(prefix + route)
                panel = html.split('id="pc-questions"', 1)[1].split('class="pc-back"', 1)[0]
                self.assertLess(panel.index('id="cw-asked"'), panel.index("<details"), route)
                shown = re.findall(r"<summary>(.*?)</summary>", panel)
                asked = [q for q, _, _ in entry[lang]]
                self.assertEqual([q for q in shown if q in asked], asked, prefix + route)
                self.assertIn("launched in India?" if lang == "en" else "लॉन्च हुआ?", " ".join(shown[:2]), prefix + route)
                self.assertNotIn("Amazon ₹", panel)
                self.assertEqual(len(shown), len(set(shown)), prefix + route)


if __name__ == "__main__":
    unittest.main()
