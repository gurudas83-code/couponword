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

    def test_reverse_charging_cannot_hide_incoming_flash_charge(self):
        source = "https://www.iqoo.com/in/products/z11-Lite-44w"
        incoming = {"label": "Wired charging", "value": "Up to 44 W FlashCharge", "source": source}
        outgoing = {"label": "Reverse charging", "value": "Up to 6 W output (5 V / 1.2 A) on the India Z11 Lite 44W 5G.", "source": source}
        for items in ([incoming, outgoing], [outgoing, incoming]):
            sheet = render(items, show_tiles=False)
            self.assertIn(incoming["value"], sheet)
            self.assertIn(outgoing["value"], sheet)
            self.assertEqual(len(re.findall(r"<li>", sheet)), 2)
