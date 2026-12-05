import tempfile
import unittest
from pathlib import Path

from python.pilot_analytics import PILOT_PAGES, STARTER, inject


class PilotAnalyticsTest(unittest.TestCase):
    def test_only_reviewed_landing_pages_once(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            source = "<head><script>gtag('config', 'G-EXAMPLE123');</script></head><body></body>"
            (root / "index.html").write_text(source)
            (root / "other.html").write_text("<head></head>")
            for path in PILOT_PAGES:
                dest = root / path
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_text("<head></head>")
            inject(root)
            inject(root)
            self.assertEqual((root / "index.html").read_text(), source)
            self.assertEqual((root / "other.html").read_text(), "<head></head>")
            for path in PILOT_PAGES:
                self.assertEqual((root / path).read_text().count(STARTER), 1)
                self.assertIn('data-cw-ga-id="G-EXAMPLE123"', (root / path).read_text())
