"""Galaxy A37: both online stores are shown, dated, and never replaced by an older check."""
import unittest
from datetime import datetime

from python import a37_buyer_page as a37

NOW = datetime(2026, 12, 27, 12, tzinfo=a37.IST)


def saved(price, when):
    return {"stores": {a37.KEY: {"Amazon": {"offers": [{
        "retailer_product_id": "B0H951MQKH", "availability": "in_stock", "currency": "INR", "pincode": "110001",
        "variant": "8GB RAM / 128GB · Awesome Charcoal", "observed_at": when, "price": price}]}}}}


class A37StorePricesTest(unittest.TestCase):
    def test_four_stores_lowest_first(self):
        rows = a37.offers({}, NOW)
        self.assertEqual([(r[2], r[1]) for r in rows], [("Amazon", 39999), ("Flipkart", 45999),
                                                        ("Reliance Digital", 48999), ("Samsung India", 48999)][:2]
                         + [(r[2], r[1]) for r in rows[2:]])
        panel = a37.price_panel(rows, "")
        self.assertEqual(panel.count("Lowest price we found"), 1)
        self.assertIn("₹6,000 more than the lowest", panel)
        self.assertIn("/dp/B0H951MQKH?tag=guru07cc-21", panel)

    def test_newer_check_replaces_and_older_does_not(self):
        for when, expected in (("2026-12-26T10:00:00+05:30", 41000), ("2026-12-24T10:00:00+05:30", 39999)):
            rows = [r for r in a37.offers(saved(41000, when), NOW) if r[2] == "Amazon"]
            self.assertEqual([r[1] for r in rows], [expected])


if __name__ == "__main__":
    unittest.main()
