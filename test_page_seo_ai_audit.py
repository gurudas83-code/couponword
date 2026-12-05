import json
import tempfile
import unittest
from pathlib import Path

from python.seo_polish import polish_page, shorten_description, shorten_title
from scripts.build_public_pages import build
from scripts.page_seo_ai_audit import audit


class SeoPolishUnitTests(unittest.TestCase):
    def test_title_and_description_trimming(self):
        self.assertEqual(shorten_title("A" * 60 + " | Coupon World"), "A" * 60)
        self.assertEqual(shorten_title("Short title | Coupon World"), "Short title | Coupon World")
        cut = shorten_description("word " * 60)
        self.assertLessEqual(len(cut), 160)
        self.assertTrue(cut.endswith("…"))

    def test_polish_adds_png_og_and_webpage_schema(self):
        page = ('<html lang="hi-IN"><head><title>T title here</title><meta name="description" content="' + "x" * 90 + '">'
                '<link rel="canonical" href="https://coupon-world.in/a/"><meta property="og:image" content="/assets/coupon-world-og.svg">'
                '</head><body><h1>H</h1></body></html>')
        out = polish_page(page, "https://coupon-world.in/a/")
        self.assertIn('property="og:image" content="https://coupon-world.in/assets/coupon-world-og.png"', out)
        self.assertIn('name="twitter:card" content="summary_large_image"', out)
        self.assertIn('"@type": "WebPage"', out)
        self.assertIn('"inLanguage": "hi-IN"', out)
        self.assertEqual(polish_page(out, "https://coupon-world.in/a/"), out)  # idempotent


class SiteAuditTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.folder = tempfile.TemporaryDirectory()
        cls.root = build(Path(cls.folder.name) / "public")
        cls.report = audit(cls.root)

    @classmethod
    def tearDownClass(cls):
        cls.folder.cleanup()

    def test_no_indexable_page_has_a_critical_issue(self):
        bad = [(p["url"], p["critical"]) for p in self.report["pages"] if p["indexable"] and p["critical"]]
        self.assertEqual(bad, [])

    def test_ai_search_access_and_llms_txt(self):
        site = self.report["site"]
        self.assertEqual(set(site["ai_search_bots_allowed"]), {"OAI-SearchBot", "Claude-SearchBot", "PerplexityBot", "Bingbot"})
        self.assertTrue(site["llms_txt"])
        llms = (self.root / "llms.txt").read_text(encoding="utf-8")
        self.assertTrue(llms.startswith("# Coupon World"))
        self.assertIn("https://coupon-world.in/tvs/", llms)

    def test_every_indexable_page_has_og_png_and_schema(self):
        for page in self.report["pages"]:
            if page["indexable"]:
                self.assertNotIn("og", page["fails"], page["url"])
                self.assertNotIn("schema", page["fails"], page["url"])
        self.assertTrue((self.root / "assets/coupon-world-og.png").exists())

    def test_mean_score_does_not_regress(self):
        idx = [p["score"] for p in self.report["pages"] if p["indexable"]]
        self.assertGreaterEqual(sum(idx) / len(idx), 97)


if __name__ == "__main__":
    unittest.main()
