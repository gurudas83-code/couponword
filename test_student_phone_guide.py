import json
import re
import unittest
from pathlib import Path

from python.student_phone_guide import _ref, body, choose
from python.mobile_query_answers import model_title

PUBLIC = Path(__file__).parent / "public"
EN = "/answers/phone-for-student-under-18000/"
HI = "/hi/answers/phone-for-student-under-18000/"


class StudentGuideTests(unittest.TestCase):
    def test_category_uses_sku_guards(self):
        p3 = {"model_key":"realme|p3","research_budget_reference":{
            "ram_gb":8,"storage_gb":128,"checked_at":"2026-11-03"}}
        self.assertEqual(_ref(p3)[:2],(16999,"2026-12-10"))
        p3["research_budget_reference"]["ram_gb"]=6
        self.assertIsNone(_ref(p3)[0])
        exact = {"model_key":"lava|bold n2","research_budget_reference":{
            "ram_gb":4,"storage_gb":64,"checked_at":"2026-11-21",
            "reference_price_inr":10799,"color":"Indus Black"}}
        self.assertIsNone(_ref(exact)[0])
        self.assertEqual(_ref(exact)[4],"Siachen White")

    def test_two_student_pages_only_inherit_their_existing_public_indexing(self):
        for route,labels in ((EN,("Physical RAM / storage","Display","Security support at launch")),
                             (HI,("असली RAM / स्टोरेज","डिस्प्ले","लॉन्च से सिक्योरिटी सपोर्ट"))):
            with self.subTest(route=route):
                page=(PUBLIC / route.strip("/") / "index.html").read_text()
                self.assertIn(f'<link rel="canonical" href="https://coupon-world.in{route}">',page)
                self.assertIn('name="robots" content="index,follow',page)
                self.assertEqual(page.count('<tr id="student-'),4)
                self.assertIn('class="answer-glance student-compare"',page)
                self.assertEqual(page.count('data-label='),24)
                self.assertEqual(page.count('id="student-samsung-galaxy-a06-5g-light"'),0)
                self.assertEqual(page.count('id="student-realme-narzo-100-lite-5g-frost"'),0)
                self.assertEqual(page.count('<article><h3>'),4)
                self.assertIn('/phones/under-15000/cmf-phone-1/',page)
                self.assertIn('/p/itm56c65493e8ef9',page)
                box_label = "बॉक्स में पावर अडैप्टर नहीं" if route == HI else "Power adapter not in box"
                self.assertEqual(page.count(box_label),3)
                self.assertNotIn('Thunder',page)
                self.assertNotIn('₹23,000',page)
                self.assertNotIn('data-live-price-check=',page)
                for s in labels + ("₹16,999","₹12,499","https://news.samsung.com/in/samsung-india-unveils-galaxy-f70e-5g"):
                    self.assertIn(s,page)
                for bad in ('₹10,799','₹10,499','₹17,420','₹16,190','₹17,999','4 GB / 64 GB'):
                    self.assertNotIn(bad,page)
        d=json.loads((PUBLIC / 'data/mobile_query_answer_coverage.json').read_text())
        row=next(r for r in d['answers'] if r['route']==EN)
        self.assertEqual(len(row['matched_model_keys']),4)
        self.assertEqual(row['price_weight'],0)
        self.assertFalse(row['live_offer'])

    def test_hindi_storage_check_and_model_links(self):
        hi = (PUBLIC / HI.strip("/") / "index.html").read_text()
        en = (PUBLIC / EN.strip("/") / "index.html").read_text()
        self.assertNotIn('id="student-storage-check"', en)
        aid = hi.split('id="student-storage-check"', 1)[1].split("</section>", 1)[0]
        self.assertIn("Settings → Storage", aid)
        self.assertIn("https://support.google.com/android/answer/7431795/", aid)
        cards = re.findall(r'<article><h3>.*?<a href="([^"]+)"', hi)
        rows = re.findall(r'<tr id="student-[^"]+"><th scope="row"><a href="([^"]+)"', hi)
        self.assertEqual(cards, rows)
        self.assertEqual(len(rows), 4)
        self.assertEqual(len(set(rows)), 4)
        for href in rows:
            if href.startswith("/"):
                card = (PUBLIC / href.strip("/") / "index.html").read_text()
                self.assertIn('href="https://coupon-world.in' + href + '"', card)
            else:
                self.assertTrue(href.startswith("https://news.samsung.com/in/"))
