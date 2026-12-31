"""Phone pages answer buy or skip first, then only questions we hold facts for, once each."""
import json
import re
import unittest
from datetime import date
from pathlib import Path

from python import phone_answers as pa

PUBLIC = Path(__file__).resolve().parent / "public"
READY = (PUBLIC / "data/assistant_knowledge.json").is_file()


@unittest.skipUnless(READY, "build public/ first")
class PhoneAnswers(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.phones = json.loads((PUBLIC / "data/assistant_knowledge.json").read_text("utf-8"))["phones"]
        cls.pages = {}
        for p in cls.phones:
            for prefix in ("", "/hi"):
                path = PUBLIC / (prefix + p["u"]).strip("/") / "index.html"
                if "#" not in p["u"] and path.is_file() and 'http-equiv="refresh"' not in (text := path.read_text("utf-8")):
                    cls.pages[prefix + p["u"]] = text

    def test_every_phone_page_opens_with_an_answer(self):
        self.assertGreater(len(self.pages), 300)
        for route, page in self.pages.items():
            self.assertIn('class="cw-answer', page, route)
            self.assertLess(len(page.encode()), 150 * 1024, route)

    def test_no_question_is_asked_twice(self):
        for route, page in self.pages.items():
            asked = [re.sub(r"<[^>]+>", "", q) for q in re.findall(r"<summary[^>]*>(.*?)</summary>", page, re.S)]
            asked = [q for q in asked if "?" in q]
            self.assertEqual(len(asked), len(set(asked)), route)

    def test_hindi_pages_do_not_mix_in_english_questions(self):
        for route, page in self.pages.items():
            if found := re.search(r'id="buyer-questions".*?</section>', page, re.S):
                for q in re.findall(r"<summary>(.*?)</summary>", found[0]):
                    self.assertEqual(bool(re.search("[\u0900-\u097f]", q)), route.startswith("/hi/"), route)

    def test_a_better_phone_is_in_stock_near_the_price_and_really_better(self):
        today = date.today()
        for row in self.phones:
            if row.get("s"):
                for field, other in pa.rivals(row, self.phones, today):
                    self.assertTrue(pa.fresh(other, today))
                    self.assertLessEqual(other["p"][0], row["p"][0] * 1.1)
                    if field != "chip":
                        self.assertGreater(other["s"][field], row["s"][field])

    def test_new_phones_are_linked_from_pages_google_reads(self):
        for route in ("answers", "guides", "hi/compare", "hi"):
            page = (PUBLIC / route / "index.html").read_text("utf-8")
            self.assertEqual(page.count('id="new-phones"'), 1, route)


if __name__ == "__main__":
    unittest.main()
