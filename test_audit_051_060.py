import unittest

from python.phone_spec_completeness_reviews import enrich


class SourceAudit051To060(unittest.TestCase):
    def test_z11x_charging_output_is_not_input_or_lite_sku(self):
        wired = {"value": 44}
        row = enrich({"model_key": "iqoo|z11x", "specifications": {"wired_charging_max_w": wired}})
        extra = row["audit_extra_specifications"]
        self.assertEqual(row["specifications"]["wired_charging_max_w"], wired)
        self.assertIn("7.5 W output (5 V / 1.5 A)", extra["reverse_charging"]["value"])
        self.assertIn("separate", extra["reverse_charging"]["value"])
        self.assertIn("bypass", extra["bypass_charging"]["value"])
        lite = enrich({"model_key": "iqoo|z11 lite 5g"})["audit_extra_specifications"]
        self.assertIn("6 W output", lite["reverse_charging"]["value"])

    def test_exact_india_update_policies(self):
        expected = {
            "iqoo|z10r": "up to three years of security updates",
            "iqoo|z10x 5g": "three years of security updates",
            "iqoo|z11 5g": "five years of security patches",
            "iqoo|z11x": "four years of security updates",
        }
        for key, expected_text in expected.items():
            with self.subTest(key=key):
                extra = enrich({"model_key": key})["audit_extra_specifications"]
                self.assertIn(expected_text, extra["comparison_software"]["value"])
        neo = enrich({"model_key": "iqoo|neo 10"})["audit_extra_specifications"]
        self.assertIn("in game mode", neo["bypass_charging"]["value"])
        self.assertIn("Three Android upgrades", neo["comparison_software"]["value"])
