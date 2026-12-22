"""Crawl focus: duplicate ₹15k pages and thin earbud stubs stay noindex and out of the sitemap."""
import re
import unittest
from pathlib import Path

from python import crawl_focus

PUBLIC = Path(__file__).resolve().parent / "public"


@unittest.skipUnless((PUBLIC / "sitemap.xml").is_file(), "build public/ first")
class CrawlFocusTests(unittest.TestCase):
    def setUp(self):
        self.sitemap = (PUBLIC / "sitemap.xml").read_text(encoding="utf-8")

    def test_duplicate_15k_pages_are_noindex_and_not_in_sitemap(self):
        for route in crawl_focus.NOINDEX_ROUTES:
            page = PUBLIC / route.lstrip("/")
            if not page.is_file():
                continue
            self.assertIn('content="noindex,follow"', page.read_text(encoding="utf-8"), route)
            self.assertNotIn(crawl_focus.SITE + route + "<", self.sitemap, route)

    def test_canonical_15k_hub_stays_indexed(self):
        self.assertIn(crawl_focus.SITE + crawl_focus.CANONICAL_15K_HUB + "<", self.sitemap)

    def test_earbud_stubs_noindex_hub_indexed(self):
        stubs = list((PUBLIC / "accessories/earbuds-20").glob("eb*/index.html"))
        for page in stubs:
            if page.parent.name == "eb12":  # already indexed by Google; must stay indexable
                self.assertNotIn("noindex", re.search(r'<meta[^>]*name="robots"[^>]*>', page.read_text(encoding="utf-8")).group(0))
                self.assertIn(crawl_focus.SITE + "/accessories/earbuds-20/eb12/<", self.sitemap)
                continue
            self.assertRegex(page.read_text(encoding="utf-8"), r'name="robots" content="noindex,follow"')
        self.assertFalse(re.search(r"/accessories/earbuds-20/eb(?!12/)\d+/<", self.sitemap))
        self.assertIn(crawl_focus.SITE + "/accessories/earbuds-20/<", self.sitemap)


    def test_spam_risk_routes_noindex_and_kept_pages_indexed(self):
        for route in crawl_focus.SPAM_RISK_ROUTES:
            page = PUBLIC / route.lstrip("/") / "index.html"
            self.assertTrue(page.is_file(), route)  # no deletion, no redirect
            self.assertIn('content="noindex,follow"', page.read_text(encoding="utf-8"), route)
            self.assertNotIn(crawl_focus.SITE + route + "<", self.sitemap, route)
        for kept in ("/answers/5000mah-battery-phone-under-20000/", "/answers/6000mah-battery-phone-under-20000/",
                     "/answers/5g-mobile-under-20000/", "/phones/under-15000/", "/hi/answers/5000mah-battery-phone-under-20000/"):
            self.assertIn(crawl_focus.SITE + kept + "<", self.sitemap, kept)


if __name__ == "__main__":
    unittest.main()
