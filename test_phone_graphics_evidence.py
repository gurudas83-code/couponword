import unittest

from python.phone_graphics_evidence import enrich, graphics_for, platform_key, short_gpu
from scripts.daily_phone_prices import render_spec_dialog

class PhoneGraphicsTest(unittest.TestCase):
    def card(self, chip, key="example|5g", source="https://www.oppo.com/in/smartphones/example/"):
        return {"model_key":key, "status":"RESEARCH_ONLY", "purchase_eligible":False,
                "specifications":{"chipset":{"value":chip,"source_url":source}},
                "missing_specifications":["gpu","ip_rating"],
                "available_specification_fields":["Chipset"]}

    def test_chip_maker_match_links_back_to_exact_phones_source(self):
        card = self.card("MediaTek Dimensity 6300, 6 nm, up to 2.4 GHz")
        enrich(card)
        self.assertEqual(card["specifications"]["gpu"]["value"], "Arm Mali-G57 MC2")
        self.assertEqual(card["specifications"]["gpu"]["chipset_source_url"], card["specifications"]["chipset"]["source_url"])
        self.assertEqual(card["missing_specifications"], ["ip_rating"])
        self.assertFalse(card["purchase_eligible"])
        self.assertIn("GPU source", render_spec_dialog("phone-specs-test","Phone 5G",card,{}))

    def test_qualcomm_family_is_not_filled_with_guessed_number(self):
        result = graphics_for(self.card("Qualcomm Snapdragon® 7s Gen 3 Mobile Platform"))
        self.assertEqual(result["precision"], "family_only")
        self.assertIn("not listed", short_gpu(result))

    def test_chip_variants_and_vendor_garbage_do_not_match(self):
        self.assertEqual("", platform_key("Snapdragon 8 Gen 3 varies by region"))
        for text in ("Dimensity 7500 Turbo", "Dimensity 7300 Ultimate", "Snapdragon 8 Elite Extreme Gen 9",
                     "UNISOC 98663a Octa-core Processor", "2.4 GHz", "Octa-core processor"):
            self.assertIsNone(graphics_for(self.card(text)), text)
        self.assertIsNone(graphics_for(self.card("MediaTek Dimensity 6300",source="https://www.amazon.in/dp/example")))
        self.assertIsNone(graphics_for(self.card("Snapdragon 8 Gen 3 for Galaxy",key="samsung|galaxy s24")))

    def test_authoritative_existing_phone_gpu_wins_over_chip_family(self):
        card = self.card("Snapdragon 7s Gen 3")
        original = {"label":"GPU","value":"Adreno 810","source_url":"https://www.oppo.com/in/model/"}
        card["specifications"]["gpu"] = original
        self.assertIs(graphics_for(card), original)
        self.assertIs(enrich(card)["specifications"]["gpu"], original)
