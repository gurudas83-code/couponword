"""A listing opened again replaces the older amount everywhere, and a sold-out phone is never a price to buy at."""
import json
import unittest
from pathlib import Path

from python import budget_picks, unread_answers_design as design
from python.phone_guides import reopened
from python.phone_public_price_checks import CATALOGUE_CHECKS, CHECKS, SOLD_OUT, recheck_of, sold_line, listing_price

KNOWN = Path(__file__).resolve().parent / "public/data/assistant_knowledge.json"


class PriceRecheckDay(unittest.TestCase):
    def test_a_phone_is_either_on_sale_or_sold_out(self):
        self.assertFalse(set(SOLD_OUT) & set(CHECKS | CATALOGUE_CHECKS))

    def test_sold_out_day_belongs_to_the_phone(self):
        self.assertIn("25 Dec 2026", sold_line("samsung|galaxy a17 5g"))
        self.assertIn("28 Dec 2026", sold_line("oneplus|nord ce4"))

    def test_sold_out_pick_says_so_in_both_languages(self):
        key = "oneplus|nord ce4"
        for hi, words in ((False, "Sold out · Flipkart, 28 December 2026"), (True, "स्टॉक ख़त्म")):
            price, buy = design.price_row("OnePlus Nord CE4", budget_picks.seen(key), {}, hi, key=key)
            self.assertIn(words, price)
            self.assertNotIn("<strong>₹", price)
            self.assertNotIn("Check today", buy)

    def test_reopened_listing_takes_the_new_amount_or_leaves(self):
        old = {"retailer_product_id": "MOBH9RNG5SA9ADHS", "observed_at": "2026-12-21T20:25:05+00:00"}
        gone = {"retailer_product_id": "MOBHMWFXJ66FCDW5", "observed_at": "2026-11-19"}
        rows = reopened([(34699.0, old, {}, {}, "a"), (24960.0, gone, {}, {}, "b")])
        self.assertEqual([(r[0], r[1]["observed_at"][:10]) for r in rows], [(34188.0, "2026-12-28")])
        self.assertIsNone(recheck_of("MOBUNKNOWN"))

    def test_f16_price_matches_latest_exact_guide_observation(self):
        from python.phone_detail_prices import DIRECT_RECHECKS
        data = json.loads((Path(__file__).resolve().parent / "data/guide_price_history.json").read_text())
        history = next(row for row in data["series"] if row.get("id") == "MOBH9ASGZWYBDPUD")
        day = max(history["seen"])
        self.assertEqual(recheck_of(history["id"]), (history["seen"][day], day))
        exact = DIRECT_RECHECKS["samsung-galaxy-f16-5g"]
        self.assertEqual((exact[1], exact[3]), (history["seen"][day], day))

    def test_january_observations_display_correct_month_and_variant(self):
        price = listing_price("page|moto-g37-power", catalogue=True)
        self.assertIn("₹23,999", price)
        self.assertIn("4 GB RAM / 128 GB", price)
        self.assertIn("PANTONE Capri", price)
        self.assertIn('<time datetime="2027-01-02">2 Jan 2027</time>', price)
        self.assertNotIn("₹21,999", price)
        for key in ("poco|m7 pro", "page|redmi-a7-pro-5g", "lava|bold n2 5g"):
            with self.subTest(key=key):
                self.assertIn('<time datetime="2027-01-02">2 Jan 2027</time>', listing_price(key, catalogue=True))

        self.assertIn('<time datetime="2027-01-02">2 Jan 2027</time>', listing_price("samsung|galaxy f16 5g", catalogue=True))

    def test_jan2_exact_variant_changes_and_sold_out(self):
        from python.phone_public_price_checks import checked_on, sold_out_on
        from python.phone_detail_prices import DIRECT_RECHECKS
        from python.fiveg_30000_evidence import newest, seen_day
        expected = {
            "samsung|galaxy f70e 5g": (20499, 4, 128, "Limelight Green", "MOBHQGZQZ7SXPAGZ"),
            "realme|p4 lite 5g": (22999, 6, 128, "Mosaic Green", "MOBHN7A8YFWPC9ZV"),
            "page|infinix-note-50x-5g": (14999, 6, 128, "Sea Breeze Green", "MOBHAYMDEZH8RUM8"),
            "page|iqoo-z10-lite-5g": (16710, 4, 64, "Titanium Blue", "MOBHJZJAT8ZUFYAG"),
            "oneplus|nord ce 6 lite 5g": (27796, 6, 128, "Vivid Mint", "MOBHN8CVXZNTVTKZ"),
            "realme|p4x": (26999, 8, 128, "Elegant Pink", "MOBHN7A8XGT43KXX"),
        }
        for key, row in expected.items():
            self.assertEqual(CATALOGUE_CHECKS[key], row)
            self.assertEqual(checked_on(key), "2027-01-02")
        self.assertEqual(newest("poco|x7 pro")[:3], (23999, 8, 256))
        self.assertEqual(CATALOGUE_CHECKS["poco|x7 pro 5g"][:3], (25999, 12, 256))
        for key in ("redmi|redmi note 15 5g", "oppo|k13 turbo 5g", "motorola|moto g86 power", "realme|p4 pro"):
            self.assertIn(key, SOLD_OUT)
            self.assertNotIn(key, CATALOGUE_CHECKS)
            self.assertEqual(sold_out_on(key), "2027-01-02")
        self.assertEqual(DIRECT_RECHECKS["samsung-galaxy-f70e-5g"][1:4:2], (20499, "2027-01-02"))
        self.assertEqual(DIRECT_RECHECKS["vivo-t4x-5g"][1:4:2], (19499, "2027-01-02"))
        self.assertEqual(seen_day("2027-01-02"), "2 Jan 2027")
        self.assertEqual(seen_day("2027-01-02", True), "2 जनवरी 2027")

    @unittest.skipUnless(KNOWN.is_file(), "build public/ first")
    def test_no_older_amount_survives_for_a_sold_out_phone(self):
        for phone in json.loads(KNOWN.read_text("utf-8"))["phones"]:
            if phone.get("o") and phone.get("p"):
                self.fail(phone["n"])


if __name__ == "__main__":
    unittest.main()
