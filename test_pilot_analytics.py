import tempfile
import unittest
from pathlib import Path

from python.pilot_analytics import STARTER, inject


class SiteAnalyticsTest(unittest.TestCase):
    def test_content_tag_once_excludes_infrastructure_and_redirects(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            canonical = '<link rel="canonical" href="https://coupon-world.in/example/">'
            body = '<body><h1>A phone</h1></body>'
            direct = '<script async src="https://www.googletagmanager.com/gtag/js?id=G-EXAMPLE123"></script>'
            inline = "<script>gtag('config', 'G-EXAMPLE123');</script>"
            events = '<script defer src="/assets/discovery-analytics.js?v=old"></script>'
            intro = '<html><head>' + canonical
            preserved = '<script>window.unrelated=1;</script>'
            (root / "index.html").write_text(intro + direct + inline + preserved + "</head>" + body + events)
            (root / "other.html").write_text(intro + "</head>" + body)
            (root / "redirect.html").write_text(intro + '<meta http-equiv="refresh" content="0;url=/">' + "</head>" + body)
            (root / "googleverify.html").write_text('google-site-verification: googleverify.html')
            self.assertEqual(inject(root), 2)
            first = (root / "index.html").read_text()
            self.assertEqual(inject(root), 2)
            self.assertEqual((root / "index.html").read_text(), first)
            for path in ("index.html", "other.html"):
                compiled = (root / path).read_text()
                self.assertEqual(compiled.count(STARTER), 1)
                self.assertIn('data-cw-ga-id="G-EXAMPLE123"', compiled)
                self.assertIn(canonical, compiled)
                self.assertNotIn('googletagmanager.com', compiled)
                self.assertNotIn('discovery-analytics', compiled)
            self.assertIn(preserved, first)
            for path in ("redirect.html", "googleverify.html"):
                self.assertNotIn(STARTER, (root / path).read_text())

    def test_app_does_not_capture_free_text_search_in_analytics(self):
        script = (Path(__file__).parent / "app.js").read_text()
        self.assertNotIn("search_term:", script)
        self.assertNotIn("analyticsSearchTerm", script)
        self.assertIn('trackAnalyticsEvent("ai_search_submit")', script)
