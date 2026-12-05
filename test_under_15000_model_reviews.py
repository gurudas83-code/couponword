import json
from pathlib import Path
import tempfile
import unittest
from urllib.parse import urlsplit

from python.under_15000_current_pages import DATA, publish


class ReviewedBudgetPages(unittest.TestCase):
    def test_exact_offer_evidence_is_not_a_purchase_promise(self):
        rows = {row["route"]: row for row in json.loads(DATA.read_text())["models"] if "price_state" in row}
        self.assertEqual(len(rows), 5)
        for model in rows.values():
            for seller, variant, price, state, url in model["offers"]:
                with self.subTest(model=model["name"], variant=variant):
                    self.assertEqual(urlsplit(url).scheme, "https")
                    self.assertTrue(variant.startswith(("4 GB", "8 GB")))
                    self.assertTrue("not verified" in state or "out of stock" in state.lower()
                                    or "PIN not checked" in state)
            if model["price_state"] == "out_of_stock":
                self.assertIn(model["price_inr"], [price for _,_,price,state,_ in model["offers"]
                                                  if "out of stock" in state.lower()])
            elif model["price_state"] == "over_budget":
                self.assertGreater(model["price_inr"], 15000)
            else:
                self.assertIsNone(model["price_inr"])

    def test_detail_markup_and_exact_model_identity(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "index.html").write_text("<body></body>")
            publish(root)
            folder = root / "phones/under-15000"
            pages = {
                slug: (folder / slug / "index.html").read_text()
                for slug in ["infinix-smart-20-4g", "lava-bold-n2-5g", "lava-shark-2-5g", "karbonn-rebel-4g", "poco-c85-5g"]
            }
            for slug, page in pages.items():
                with self.subTest(slug=slug):
                    self.assertIn(f'<link rel="canonical" href="https://coupon-world.in/phones/under-15000/{slug}/">', page)
                    self.assertIn("AI-generated illustration · not a product photo", page)
                    self.assertIn("no delivery PIN was verified", page)
                    self.assertIn("Trade-off", page)
                    self.assertIn("Documented India specifications", page)
                    self.assertIn("/?q=mobile%20under%2015000", page)
                    self.assertNotIn('"@type":"Offer"', page)
            c85 = pages["poco-c85-5g"]
            self.assertIn("Dimensity 6300", c85)
            self.assertIn("₹15,880 listing · above budget", c85)
            self.assertNotIn("<dd>MediaTek Helio", c85)
            self.assertIn("₹14,799 listing · out of stock", pages["lava-shark-2-5g"])
            self.assertIn("₹12,999 listing · out of stock", pages["infinix-smart-20-4g"])
            self.assertIn("No verified current price", pages["karbonn-rebel-4g"])
            self.assertIn("No verified current price", pages["lava-bold-n2-5g"])


if __name__ == "__main__":
    unittest.main()
