from datetime import date
import json
from pathlib import Path
import tempfile
import unittest

from scripts.brand_store_price_reviews import load_reviews, publish, render_brand_review

class BrandStoreReviews(unittest.TestCase):
    def test_output_data_keeps_published_offers_and_ranks_untouched(self):
        rows = load_reviews()
        self.assertEqual(rows["vivo|t4x 5g"]["status"], "unavailable")
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder) / "data" / "retailer_price_observations.json"
            target.parent.mkdir()
            original = {"models": {"test": [{"offers": [{"price": 1000, "purchase_eligible": False}]}]}}
            target.write_text(json.dumps(original))
            publish(Path(folder))
            data = json.loads(target.read_text())
        self.assertEqual(data["models"], original["models"])
        self.assertEqual(rows, data["reviewed_brand_store_prices"])

    def test_no_current_or_purchase_claim_and_dated_price_expires(self):
        row = load_reviews()["vivo|t4x 5g"]
        today = render_brand_review(row, date(2026, 12, 6))
        self.assertIn("Brand store price", today)
        self.assertIn("₹16,999", today)
        self.assertIn("unavailable", today)
        self.assertIn("6GB", today.replace(" ", ""))
        self.assertNotIn("Buy now", today)
        after = render_brand_review(row, date(2026, 12, 8))
        self.assertNotIn("₹", after)
        self.assertIn(row["source_url"], after)

    def test_manufacturer_specs_do_not_display_a_store_price(self):
        row = load_reviews()["nothing|phone 3a"]
        html = render_brand_review(row, date(2026, 12, 6))
        self.assertIn("Official product page", html)
        self.assertNotIn("₹", html)
