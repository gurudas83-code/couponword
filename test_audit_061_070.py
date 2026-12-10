import unittest
from python.phone_spec_completeness_reviews import enrich


class SourceAudit061To070(unittest.TestCase):
    def test_virat_pro_capabilities_and_interpolation(self):
        e = enrich({"model_key":"lava|virat v1 pro 5g"})["audit_extra_specifications"]
        self.assertIn("1 TB", e["storage_expansion"]["value"])
        self.assertIn("Hybrid", e["sim_type"]["value"])
        self.assertIn("550 nits", e["display_brightness"]["value"])
        self.assertIn("software-interpolated", e["front_camera_detail"]["value"])
        self.assertIn("two years of security updates", e["comparison_software"]["value"])
        self.assertEqual(e["display_resolution"]["value"], "1600 × 720 pixels")

    def test_shark_policy_is_reported_and_not_the_earlier_four_g_model(self):
        e = enrich({"model_key":"lava|shark 2 5g"})["audit_extra_specifications"]
        fact=e["comparison_software"]
        self.assertEqual(fact["source_kind"], "independent_model_review")
        self.assertIn("one major Android upgrade", fact["value"])
        self.assertNotIn("comparison_software", enrich({"model_key":"lava|shark 2"}).get("audit_extra_specifications", {}))
