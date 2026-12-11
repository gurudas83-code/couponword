import json
import re
import unittest
from pathlib import Path

from python.curated_answer_guides import DATA, ITEMS

PUBLIC = Path(__file__).parent / 'public'
ROUTES = {
    '120hz amoled phone under 25000': ('120hz-amoled-phone-under-25000', 3),
    'phone for office use under 20000': ('phone-for-office-use-under-20000', 4),
    'phone under 25000 with amoled ois and 8gb ram': ('phone-under-25000-with-amoled-ois-and-8gb-ram', 3),
}

class CuratedAnswerTests(unittest.TestCase):
    def test_exact_prices_and_mobile_shortlists(self):
        for query, (slug, count) in ROUTES.items():
            for language in ('', '/hi'):
                route=f'{language}/answers/{slug}/'
                with self.subTest(route=route):
                    html=(PUBLIC / route.strip('/') / 'index.html').read_text()
                    self.assertIn(f'rel="canonical" href="https://coupon-world.in{route}"', html)
                    self.assertIn('name="robots" content="index,follow', html)
                    self.assertIn('curated-compare', html)
                    self.assertEqual(len(re.findall(r'<tr id="pick-', html)), count)
                    self.assertEqual(html.count('data-label='), 4 * count)
                    self.assertNotIn('utm_', html)
                    self.assertNotIn('data-live-price-check=', html)
                    for key,*_ in DATA[query][3]:
                        d=ITEMS[key]
                        self.assertIn(d['url'],html)
                        self.assertIn(f'₹{d["price"]:,} · 2026-12-10',html)
                    for target in re.findall(r'href="(/(?:hi/)?phones/[^"#?]+)', html):
                        self.assertTrue((PUBLIC / target.strip('/') / 'index.html').exists(),target)

    def test_ledger_retains_dated_not_live_references(self):
        ledger=json.loads((PUBLIC/'data/mobile_query_answer_coverage.json').read_text())['answers']
        for slug,count in ROUTES.values():
            row=next(x for x in ledger if x['route']==f'/answers/{slug}/')
            references=row['editorial_variant_references']
            self.assertEqual(len(references),count)
            self.assertFalse(any(r['live_offer'] for r in references))

    def test_buyer_notes_are_scoped_to_intent_and_localized(self):
        for prefix in ("", "/hi"):
            for query, (slug, count) in ROUTES.items():
                html = (PUBLIC / f"{prefix}/answers/{slug}".strip("/") / "index.html").read_text()
                ids = re.findall(r'data-buyer-note="([^"]+)"', html)
                expected = {
                    "120hz amoled phone under 25000": ["p3", "poco"],
                    "phone for office use under 20000": ["f16", "vivo"],
                }.get(query, [])
                self.assertEqual(ids, expected)
                if "poco" in expected:
                    self.assertIn("poco-x7-and-x7-pro-review-7494414", html)
                    self.assertIn("32978953822609", html)
                    self.assertIn("अपने सॉफ़्टवेयर" if prefix else "your build", html)
                if "f16" in expected:
                    self.assertIn("sm-e166pzghins", html)
                    self.assertIn("skuId=19139", html)
