import unittest

from python.category_weights import WEIGHTS, rescore

PARTS = (("Processor", 205, 250, ""), ("Display", 120, 150, ""), ("Camera", 50, 150, ""),
         ("Battery", 150, 150, ""), ("Charging", 65, 100, ""), ("Security", 0, 100, ""),
         ("RAM", 60, 60, ""), ("Storage", 30, 40, ""))


class CategoryWeightTests(unittest.TestCase):
    def test_every_category_totals_1000(self):
        for name, row in WEIGHTS.items():
            self.assertEqual(sum(row), 1000, name)

    def test_all_round_matches_existing_30k_score(self):
        total, _ = rescore(PARTS, "all_round")
        self.assertEqual(total, round(sum(p for _, p, _, _ in PARTS) / 100, 1))

    def test_battery_category_rewards_battery_phone_more(self):
        self.assertGreater(rescore(PARTS, "battery")[0], rescore(PARTS, "camera")[0])

    def test_unconfirmed_fact_still_scores_zero(self):
        _, parts = rescore(PARTS, "battery")
        self.assertEqual(parts[5][1], 0)


if __name__ == "__main__":
    unittest.main()
