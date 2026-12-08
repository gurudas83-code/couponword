import json
import re
import unittest
from pathlib import Path

from python import guide_hub as g

ROOT = Path(__file__).resolve().parent
PHONES = [
    {"name": "A", "price": 16000, "price_checked": "2026-11-03", "retailer": "Flipkart", "url": None,
     "facts": {"five_g": True, "amoled": None, "refresh_hz": 120, "battery_mah": 5000, "charging_w": 33, "ois": None, "ip": "IP54", "security_years": None, "chipset": "X"}},
    {"name": "B", "price": 15000, "price_checked": "2026-11-03", "retailer": "Croma", "url": "/phones/b/",
     "facts": {"five_g": True, "amoled": True, "refresh_hz": 90, "battery_mah": None, "charging_w": None, "ois": False, "ip": None, "security_years": 4, "chipset": None}},
    {"name": "C", "price": 20000, "price_checked": "2026-11-03", "retailer": "Amazon", "url": None,
     "facts": {"five_g": True, "amoled": True, "refresh_hz": 120, "battery_mah": 6000, "charging_w": 45, "ois": True, "ip": "IP68", "security_years": 6, "chipset": None}},
    {"name": "D", "price": None, "price_checked": None, "retailer": None, "url": None,
     "facts": {"five_g": True, "amoled": True, "refresh_hz": 120, "battery_mah": 6000, "charging_w": 45, "ois": True, "ip": "IP68", "security_years": 6, "chipset": None}},
]


class GuideHubLogic(unittest.TestCase):
    def test_unrecorded_fact_is_unknown_never_a_pass(self):
        self.assertIsNone(g.check("amoled", PHONES[0]["facts"]))
        self.assertIsNone(g.check("updates", PHONES[0]["facts"]))
        self.assertTrue(g.check("ip", PHONES[0]["facts"]))
        self.assertFalse(g.check("ip", {"ip": "IP53"}))

    def test_band_excludes_upper_limit_and_undated_prices(self):
        passed, failed = g.shortlist(PHONES, 15000, 20000, "allround")
        self.assertEqual([p["name"] for p, _, _ in passed], ["A", "B"])  # C is at the cap, D has no price
        passed, failed = g.shortlist(PHONES, 15000, 20000, "camera")
        self.assertEqual([p["name"] for p, _, _ in passed], ["A"])
        self.assertEqual(failed, 1)  # B fails OIS

    def test_order_is_checks_confirmed_then_unknowns_then_price(self):
        passed, _ = g.shortlist(PHONES, 15000, 20000, "allround")
        self.assertEqual([(y, u) for _, y, u in passed], [(2, 0), (1, 1)])

    def test_faq_schema_matches_visible_questions(self):
        html, schema = g.faq_section()
        self.assertEqual(html.count("<details>"), len(schema["mainEntity"]))
        for q, _ in g.FAQ:
            self.assertIn(g.esc(q), html)

    def test_python_and_browser_presets_agree(self):
        js = (ROOT / "assets/cw-guide-hub.js").read_text(encoding="utf-8")
        for key, (_, checks, link, _) in g.PRIORITIES.items():
            self.assertRegex(js, re.escape(key) + r': \[[^\]]*\[' + ", ".join(f'"{c}"' for c in checks) + r'\], "' + re.escape(link))


@unittest.skipUnless((ROOT / "public/guides/phone-budget-guides/index.html").is_file(), "public build not present")
class GuideHubPage(unittest.TestCase):
    def setUp(self):
        self.html = (ROOT / "public/guides/phone-budget-guides/index.html").read_text(encoding="utf-8")

    def test_page_sections_and_assets(self):
        for anchor in ('id="finder"', 'id="what-you-get"', 'id="budget-answers"', 'id="priority-title"', 'id="before-you-pay"', 'id="faq"', 'id="all-guides"'):
            self.assertIn(anchor, self.html)
        self.assertIn("/assets/cw-guide-hub.js", self.html)
        self.assertIn("/assets/cw-guide-hub.css", self.html)
        self.assertNotIn("Verified in stock", self.html)

    def test_schema_faq_count_matches(self):
        schema = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', self.html, re.S).group(1))
        faq = next(x for x in schema["@graph"] if x["@type"] == "FAQPage")
        self.assertEqual(len(faq["mainEntity"]), len(g.FAQ))


if __name__ == "__main__":
    unittest.main()
