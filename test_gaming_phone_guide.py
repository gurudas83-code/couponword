import json
import unittest
from pathlib import Path

from python.gaming_phone_guide import _observation, choose

PUBLIC=Path(__file__).parent / "public"
EN="/answers/gaming-phone-under-30000/"
HI="/hi/answers/gaming-phone-under-30000/"


def card(k,ram=8,disk=128,price=16999,url="https://www.flipkart.com/realme-p3-5g-space-silver-128-gb/p/itm69060f73d27e8",stock="STOCK_NOT_CONFIRMED"):
    return {"model_key":k,"research_budget_reference":{"ram_gb":ram,"storage_gb":disk,
            "reference_price_inr":price,"checked_at":"2026-12-11","source_url":url,"stock_indication":stock}}


class GamingGuideTests(unittest.TestCase):
    def test_exact_ram_budget_identity_and_stock_gate(self):
        x=card("realme|p3")
        self.assertEqual(_observation(x)[3],16999)
        for y in (card("realme|p3",ram=6),card("realme|p3",disk=64),
                  card("realme|p3",price=30000),card("realme|p3",url="https://www.flipkart.com/search?q=p3"),
                  card("realme|p3",stock="OUT_OF_STOCK"),card("realme|16x 5g"),card("realme|narzo 100 lite 5g frost")):
            self.assertIsNone(_observation(y))
        duplicate=card("poco|x7 pro 5g",disk=256,price=23999,url="https://www.flipkart.com/poco-x7-pro-5g-obsidian-black-256-gb/p/itm83a82908d7dbb/")
        self.assertEqual(choose([x,duplicate,dict(duplicate,model_key="poco|x7 pro")]),[duplicate,x])

    def test_english_names_the_picks_and_makes_test_limits_clear(self):
        en, hi = ((PUBLIC / route.strip("/") / "index.html").read_text() for route in (EN, HI))
        first = en.split('id="answer-quick"', 1)[1].split("</section>", 1)[0]
        self.assertEqual(first.count("<li>"), 3)
        for link, variant in (("oppo-k13-turbo", "8/128 GB"), ("poco-x7-pro", "8/256 GB"), ("realme-p3", "8/128 GB")):
            self.assertIn('href="#gaming-' + link + '"', first)
            self.assertIn(variant, first)
        self.assertIn('href="#answer-tests"', first)
        self.assertNotIn('115 FPS', first)
        limits = en.split('id="gaming-comparable-test"', 1)[1].split("</p>", 1)[0]
        for val in ("game version", "graphics preset", "average FPS", "at least 30 minutes", "peak FPS"):
            self.assertIn(val, limits)
        self.assertNotIn("Choose by gaming need", en)
        self.assertNotIn('id="gaming-first-picks"', hi)
        self.assertNotIn('id="gaming-comparable-test"', hi)

    def test_live_guide_output_shape_and_evidence(self):
        for route in EN,HI:
            s=(PUBLIC / route.strip("/") / "index.html").read_text()
            self.assertIn(f'<link rel="canonical" href="https://coupon-world.in{route}">',s)
            self.assertEqual(s.count('<tr id="gaming-'),5)
            self.assertEqual(s.count('data-label='),25)
            self.assertLess(s.index('id="gaming-oppo-k13-turbo"'),s.index('id="gaming-realme-p3"'))
            self.assertNotIn('id="gaming-realme-16x-5g"',s)
            for item in ('50 MP','₹27,999','₹16,999','115 FPS','Dimensity 8400-Ultra','realme.com/in/realme-p4x-5g/specs','91mobiles.com/reviews/poco-x7-pro-review/'):
                self.assertIn(item,s)
            for item in ('₹35,000','Pixel 7a','Thunder','Nothing Phone','Current price check'):
                self.assertNotIn(item,s)
        en=(PUBLIC / EN.strip("/") / "index.html").read_text()
        hi=(PUBLIC / HI.strip("/") / "index.html").read_text()
        self.assertIn("stayed at 120 Hz in most uses", en)
        self.assertIn("120 Hz पर रही", hi)
        for page in (en, hi):
            self.assertEqual(page.count("gadgets360.com/mobiles/reviews/realme-p4x-5g-review-9751238"), 1)
            self.assertIn("₹29,999</strong> · 2026-12-11", page)
            self.assertNotIn("₹24,990", page)
        for item in ("71 FPS peak", "12 GB / 256 GB unit", "but no average",
                     "90 W charger listed in box", "45 W adapter included",
                     "Adapter listed in box", "vivo charger included", "₹6,000 more"):
            self.assertIn(item, en)
        for item in ("दो फ़ोन बराबरी से कैसे मिलाएँ?", "30 मिनट बाद", "60 मिनट",
                     "12 GB / 256 GB वाली टेस्ट यूनिट", "71 FPS तक", "औसत नहीं दिया गया",
                     "/hi/phones/model-specs/oppo-k13-turbo/",
                     "/hi/phones/model-specs/realme-p3/", "/phones/all/#lava-agni-4"):
            self.assertIn(item, hi)
        self.assertNotIn("दो फ़ोन बराबरी से कैसे मिलाएँ?", en)
        d=json.loads((PUBLIC / 'data/mobile_query_answer_coverage.json').read_text())
        row=next(r for r in d['answers'] if r['route']==EN)
        self.assertEqual(len(row['matched_model_keys']),5)
        self.assertEqual(row['price_weight'],0)
        self.assertFalse(row['live_offer'])
