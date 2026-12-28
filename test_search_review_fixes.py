"""The answers hub and three accessory pages keep the fixes made after the 28 December 2026 search review."""
import json
import re
import unittest
from html import unescape
from pathlib import Path

PUBLIC = Path(__file__).resolve().parent / "public"


def page(route):
    return (PUBLIC / route.strip("/") / "index.html").read_text("utf-8")


def crumbs(markup):
    for text in re.findall(r'<script type="application/ld\+json"[^>]*>(.*?)</script>', markup, re.S):
        data = json.loads(text)
        for node in data.get("@graph", [data]):
            if node.get("@type") == "BreadcrumbList":
                return [x["name"] for x in node["itemListElement"]]


@unittest.skipUnless((PUBLIC / "answers/index.html").is_file(), "build public/ first")
class SearchReviewFixes(unittest.TestCase):
    def test_hub_names_each_answer_as_the_page_names_itself(self):
        for prefix in ("", "/hi"):
            hub = page(prefix + "/answers/")
            rows = re.findall(rf'<li[^>]*><a href="({prefix}/answers/[^"/]+/)">([^<]+)</a></li>', hub.split('id="cw-answer-links"' if not prefix else "<h1", 1)[1])
            self.assertGreaterEqual(len(rows), 40)
            for url, label in rows:
                head = re.sub(r"<[^>]+>", "", re.search(r"<h1\b[^>]*>(.*?)</h1>", page(url), re.S)[1]).strip()
                self.assertEqual(label, head, url)

    def test_hub_questions_are_questions_answered_on_the_linked_page(self):
        block = re.search(r'<section id="hub-questions".*?</section>', page("/answers/"), re.S)[0]
        rows = re.findall(r'<a href="([^"]+)">([^<]+)</a>', block)
        self.assertTrue(rows)
        for url, question in rows:
            path = PUBLIC / url.strip("/")
            target = (path / "index.html" if url.endswith("/") else path).read_text("utf-8")
            self.assertTrue(question.endswith("?"))
            self.assertIn(f"<summary>{question}</summary>", target)
        for route in ("/", "/answers/", "/guides/"):
            self.assertNotIn("Questions people search most", page(route), route)

    def test_hub_is_a_collection_and_states_its_caution_once(self):
        hub = page("/answers/")
        self.assertIn('"@type": "CollectionPage"', hub)
        self.assertNotIn('"@type": "Article"', hub)
        self.assertEqual(len(re.findall(r"hands-on test", hub)), 1)
        self.assertEqual(len(re.findall(r"AI (?:help|assistance)", hub)), 1)

    def test_accessory_breadcrumbs_and_single_caution(self):
        for route, trail in (("/accessories/samsung-ep-t2510-25w/", ["Home", "Accessories"]), ("/accessories/oneplus-buds-3/", ["Home", "Accessories", "Earbuds"]), ("/accessories/earbuds-20/", ["Home", "Accessories", "Earbuds"])):
            markup = page(route)
            self.assertEqual(crumbs(markup)[:len(trail)], trail)
            self.assertLessEqual(len(re.search(r"<title>(.*?)</title>", markup)[1]), 65)
            self.assertNotIn("No commissioned testing", markup)
            if "earbuds-20" not in route:
                self.assertRegex(markup, r'<figure class="cr-product-art"[^>]*><img[^>]* alt="Drawing of [^"]+"')
        self.assertEqual(page("/accessories/oneplus-buds-3/").count("not tested these products"), 1)

    def test_every_earbud_has_a_price_that_says_what_it_is(self):
        table = re.search(r'<table class="cw-earbud-table">.*?</table>', page("/accessories/earbuds-20/"), re.S)[0]
        rows = re.findall(r'<tr><th scope="row"><a href="#eb\d\d">.*?</a></th><td>(.*?)</td>', table, re.S)
        self.assertEqual(len(rows), 20)
        for cell in rows:
            self.assertRegex(unescape(cell), r"₹[\d,]+ <small>.*(Flipkart|Croma|launch|pre-order)")
        self.assertNotIn("Not confirmed", table)

    def test_buds_three_is_in_its_own_table_and_sold_out_is_said_first(self):
        markup = page("/accessories/oneplus-buds-3/")
        self.assertIn("OnePlus Buds 3</strong> (this page)", markup)
        self.assertIn("sold out", re.search(r'<p class="cr-answer">.*?</p>', markup, re.S)[0])


if __name__ == "__main__":
    unittest.main()
