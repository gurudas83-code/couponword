"""Galaxy A37: dated store prices, and an Amazon link that never carries an amount."""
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
        self.assertEqual([(r[2], r[1]) for r in rows], [("Flipkart", 45999), ("Samsung India", 48999), ("Reliance Digital", 48999)])
        panel = a37.price_panel(rows, "")
        self.assertEqual(panel.count("Lowest price shown here"), 1)
        self.assertIn("₹3,000 more than Flipkart", panel)
        self.assertIn("/dp/B0H951MQKH?tag=guru07cc-21", panel)

    def test_an_amazon_amount_is_never_published(self):
        rows = a37.offers(saved(41000, "2026-12-26T10:00:00+05:30"), NOW)
        self.assertNotIn("Amazon", {r[2] for r in rows})
        self.assertNotIn("₹41,000", a37.price_panel(rows, ""))


if __name__ == "__main__":
    unittest.main()
