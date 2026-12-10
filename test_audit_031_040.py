import unittest
from python.phone_spec_completeness_reviews import enrich
from python.phone_spec_completeness_reviews import source_manifest


class NumberedAudit031To040(unittest.TestCase):
    def test_google_policy_is_not_from_purchase_or_a_pixel_drop_guarantee(self):
        source = "https://support.google.com/pixelphone/answer/4457705?hl=en-IN"
        for name in ("pixel 10", "pixel 10a", "pixel 11", "pixel 11 pro"):
            item = enrich({"model_key": "google|" + name})["audit_extra_specifications"]["comparison_software"]
            self.assertEqual(item["source_url"], source)
            self.assertIn("OS and security updates from first US Google Store availability", item["value"])
            self.assertIn("Pixel Drop features may be included", item["value"])

    def test_india_infinix_sources_and_charging_direction(self):
        gt = enrich({"model_key": "infinix|gt 30 pro"})["audit_extra_specifications"]
        hot = enrich({"model_key": "infinix|hot 70 pro 5g"})["audit_extra_specifications"]
        self.assertEqual(gt["reverse_charging"]["value"], "Up to 10 W wired output.")
        self.assertIn("while gaming", gt["bypass_charging"]["value"])
        self.assertIn("output", hot["reverse_charging"]["value"])
        self.assertIn("three years of OS updates and five years of security patches", hot["comparison_software"]["value"])
        self.assertEqual(gt["bypass_charging"]["source_url"], "https://infinixmobiles.in/products/gt-30-pro-5g?variant=51354096140564")

    def test_hot_30i_physical_details_do_not_invent_dimensions_or_fps(self):
        fields = enrich({"model_key": "infinix|hot 30i"})["audit_extra_specifications"]
        for key in ("usb_otg", "audio_jack", "rear_video", "camera_flash"):
            self.assertEqual(fields[key]["source_url"], "https://infinixmobiles.in/products/hot-30i")
        self.assertIn("X669C", fields["usb_otg"]["value"])
        self.assertIn("diameter not specified", fields["audio_jack"]["value"])
        self.assertIn("frame rate not specified", fields["rear_video"]["value"])
        self.assertIn("both the front and rear", fields["camera_flash"]["value"])
        rows = source_manifest()["models"]
        self.assertNotIn("bypass_charging", rows["infinix|hot 50 5g"]["fields"])
