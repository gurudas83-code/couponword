import unittest
from python.phone_spec_completeness_reviews import enrich


class SourceAudit041To050(unittest.TestCase):
    def test_iqoo_15r_preserves_input_and_output_and_upgrade_units(self):
        wired = {"value": 100, "source_url": "https://www.iqoo.com/in/products/iqoo15r?id=70"}
        row = enrich({"model_key": "iqoo|15r", "specifications": {"wired_charging_max_w": wired}})
        self.assertEqual(row["specifications"]["wired_charging_max_w"], wired)
        extra = row["audit_extra_specifications"]
        self.assertIn("7.5 W output", extra["reverse_charging"]["value"])
        self.assertIn("2.0", extra["bypass_charging"]["value"])
        self.assertIn("Four generations of Android version upgrades", extra["comparison_software"]["value"])
        self.assertIn("six years of security updates", extra["comparison_software"]["value"])
        self.assertEqual(extra["comparison_software"]["source_url"], wired["source_url"])

    def test_bypass_claims_are_model_specific(self):
        for key in ("iqoo|13", "iqoo|15", "infinix|note 60 pro 5g"):
            fact = enrich({"model_key": key})["audit_extra_specifications"]["bypass_charging"]
            self.assertIn("bypass", fact["value"].lower())
        note = enrich({"model_key": "infinix|note 60 pro 5g"})["audit_extra_specifications"]
        self.assertIn("separate manufacturer ratings", note["battery_endurance"]["value"])
        self.assertNotIn("bypass_charging", enrich({"model_key": "infinix|note 50x"})["audit_extra_specifications"])
