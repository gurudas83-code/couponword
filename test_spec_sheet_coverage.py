import re
import unittest
from python.spec_sheet import render


class SourceRowCoverageTests(unittest.TestCase):
    def test_duplicate_refresh_keeps_verbose_sourced_fact_in_either_order(self):
        source = "https://support.apple.com/en-in/121031"
        rows = [
            {"label": "Refresh rate", "value": "120 Hz", "source": source},
            {"label": "Display refresh rate detail", "value": "ProMotion adaptive refresh rates up to 120 Hz", "source": source},
        ]
        for items in (rows, list(reversed(rows))):
            sheet = render(items, show_tiles=False)
            self.assertIn("ProMotion adaptive refresh rates up to 120 Hz", sheet)
            self.assertEqual(len(re.findall(r"<li>", sheet)), 1)
            self.assertIn(source, sheet)

    def test_equal_spec_with_another_source_is_not_hidden(self):
        items = [
            {"label": "Refresh rate", "value": "120 Hz", "source": "https://support.apple.com/en-in/121031"},
            {"label": "Display refresh detail", "value": "Up to 120 Hz", "source": "https://example.org/test"},
        ]
        self.assertEqual(len(re.findall(r"<li>", render(items, show_tiles=False))), 2)
