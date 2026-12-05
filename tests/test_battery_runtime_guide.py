import re
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class BatteryRuntimeGuideTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        out = ROOT / "public"
        if not (out / "seo/battery-mah-vs-real-runtime.html").is_file():
            subprocess.run([sys.executable, "scripts/build_public_pages.py", "--output", "public"], cwd=ROOT, check=True)
        cls.en = (out / "seo/battery-mah-vs-real-runtime.html").read_text(encoding="utf-8")
        cls.hi = (out / "hi/seo/battery-mah-vs-real-runtime.html").read_text(encoding="utf-8")

    def test_lab_data_and_sources(self):
        for page in (self.en, self.hi):
            self.assertEqual(page.count('class="bat-bar"'), 6)
            self.assertGreaterEqual(page.count("notebookcheck.net"), 6)
            self.assertIn('"FAQPage"', page)
            self.assertIn('id="batMah"', page)
            self.assertIn("index,follow", page)
            self.assertIn("As an Amazon Associate I earn from qualifying purchases.", page)
        self.assertIn("21h 13m", self.en)
        self.assertIn("14h 48m", self.en)
        self.assertIn("global 6000mAh unit", self.en)

    def test_bilingual_pairs(self):
        self.assertIn('<html lang="en-IN"', self.en)
        self.assertIn('<html lang="hi-IN"', self.hi)
        for page in (self.en, self.hi):
            self.assertIn('hreflang="hi-IN" href="https://coupon-world.in/hi/seo/battery-mah-vs-real-runtime.html"', page)
            self.assertIn('hreflang="en-IN" href="https://coupon-world.in/seo/battery-mah-vs-real-runtime.html"', page)
        self.assertIn("कितने घंटे चलेगी", self.hi)

    def test_no_live_price_claims_in_new_sections(self):
        article = self.en.split('id="big-battery"')[1].split('id="faq"')[0]
        self.assertNotIn("₹", article)
        self.assertIsNone(re.search(r"best battery|winner|guaranteed", self.en, re.I))


if __name__ == "__main__":
    unittest.main()
