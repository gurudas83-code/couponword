from datetime import date
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from python.product_store_offer_notes import load, notes_html, publish_details_and_expiry


class StoreOfferNotes(unittest.TestCase):
    def test_exact_variant_store_and_pin(self):
        note = notes_html("phone", "apple-iphone-17", today=date(2026, 12, 21))
        for value in ("₹94,990", "256 GB · White", "/p/324533", "400049", "2026-12-21"):
            self.assertIn(value, note)
        self.assertNotIn("₹5,000", note)  # Conflicting expired linked terms.
        self.assertEqual(notes_html("phone", "apple-iphone-17e"), "")
        self.assertEqual(notes_html("earbuds", "EB02"), "")
        self.assertEqual(len([k for k, v in load().items() if v["prices"]]), 14)

    def test_payment_and_scope_separate(self):
        note = notes_html("phone", "oneplus-nord-6", today=date(2026, 12, 21))
        self.assertIn("credit card EMI", note)
        self.assertIn("minimum transaction ₹41,649", note)
        self.assertIn("Amazon India", note)
        self.assertNotIn("Flipkart", note)
        self.assertNotIn("Store listing", note)
        self.assertNotIn("₹38,649", note)  # Never fabricate payable price.
        note = notes_html("tv", "L55MC-IN", hindi=True, today=date(2026, 12, 31))
        self.assertIn("₹5,000", note)
        self.assertIn("₹49,999", note)
        self.assertNotIn("₹44,999", note)
        self.assertIn("ऑफर की आखिरी तारीख", note)
        self.assertEqual(notes_html("tv", "L55MC-IN", today=date(2026, 11, 30)), "")
        self.assertEqual(notes_html("tv", "L55MC-IN", today=date(2027, 1, 1)), "")

    def test_existing_detail_and_expiry_script(self):
        with TemporaryDirectory() as d:
            output = Path(d)
            def page(route):
                dest = output / route / "index.html"
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_text('<html><head><meta name="robots" content="noindex,follow"></head>'
                                '<body><main><h1>TV</h1></main></body></html>', encoding="utf-8")
                return dest
            exact = page("tvs/xiaomi-l55mc-in")
            related = page("tvs/xiaomi-l55mc-fsmin")
            publish_details_and_expiry(output)
            content = exact.read_text()
            if date.today() <= date(2026, 12, 31):
                self.assertIn("data-cw-bank-expiry=", content)
                self.assertIn("expire-bank-offers.js", content)
            self.assertIn('content="noindex,follow"', content)
            self.assertNotIn("cw-product-store-notes", related.read_text())
            publish_details_and_expiry(output)
            self.assertEqual(exact.read_text(), content)
