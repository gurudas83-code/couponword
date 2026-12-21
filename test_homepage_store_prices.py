from datetime import date
import unittest
from python.homepage_store_prices import render, memory
from python.homepage_picks import tv_cards

DAY = date(2026, 12, 21)

class HomepagePriceEvidence(unittest.TestCase):
    def test_a37_prices_never_transfer_across_variant_and_dates(self):
        key = "samsung|galaxy a37 5g"
        markup = render(key, variant=(8,128), today=DAY)
        self.assertIn("BigBasket</a> · Check price at store", markup)
        self.assertNotIn("₹48,999", markup)
        self.assertIn("Vijay Sales</a> · Check price at store", markup)
        self.assertNotIn("₹48,999", render(key, variant=(8,256), today=DAY))
        self.assertNotIn("BigBasket", render(key, variant=(8,128), today=date(2026,12,20)))
        self.assertEqual(memory("8GB RAM / 128GB · Black"), (8,128))

    def test_platform_and_exchange_do_not_change_price(self):
        key = "oneplus|n6 lite"
        kwargs = dict(variant=(4,64), slug="oneplus-n6-lite", amazon="https://www.amazon.in/s?k=n6")
        markup = render(key, today=DAY, **kwargs)
        self.assertIn("₹15,499", markup)
        self.assertEqual(markup.count("₹1,000"), 2)
        self.assertIn("ICICI", markup)
        self.assertIn("online 3-month EMI excluded", markup)
        self.assertIn("corporate/business cards excluded", markup)
        self.assertIn("cannot be combined", markup)
        self.assertIn("price not verified here", markup)
        self.assertNotIn("₹14,499", markup)
        self.assertNotIn("data-cw-bank-expiry", render(key, today=date(2027,1,1), **kwargs))

    def test_tv_preserves_model_separation(self):
        cards = tv_cards()
        self.assertIn("₹2,19,991", cards[0])
        self.assertIn("₹2,46,990", cards[0])
        self.assertNotIn("₹2,46,990", cards[1])
        self.assertTrue(any("Reliance Digital" in c and "₹1,19,990" not in c for c in cards))
        self.assertTrue(all("Other store prices, launch" in c for c in cards))
        self.assertTrue(any("Flipkart: no price displayed" in c for c in cards))
