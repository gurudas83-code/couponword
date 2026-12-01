import unittest

from scripts.cuelinks_phone_deals import URGENCY, strip_urgency


class CuelinksUrgencyTests(unittest.TestCase):
    def test_urgency_sentences_are_dropped(self):
        text = "Get 53% off the realme P4s Lite. Hurry, this offer is for a short time only! Valid on select bank cards."
        self.assertEqual(strip_urgency(text), "Get 53% off the realme P4s Lite. Valid on select bank cards.")
        self.assertEqual(strip_urgency("Limited stock. Grab it now!"), "")
        self.assertEqual(strip_urgency("Flat Rs. 2,500 off on exchange."), "Flat Rs. 2,500 off on exchange.")

    def test_rupee_abbreviation_is_not_a_sentence_end(self):
        self.assertEqual(strip_urgency("Claim your savings and pay just Rs. 7,999."), "Claim your savings and pay just Rs. 7,999.")
        self.assertEqual(strip_urgency("Get the realme C100x. Purchase it for only Rs. 8,499 for a limited time."), "Get the realme C100x.")
        self.assertEqual(strip_urgency("Buy now and pay just Rs."), "")
        self.assertFalse(strip_urgency("Claim your savings and pay just Rs. 6,999. Hurry!").endswith("Rs."))

    def test_pattern_matches_common_pressure_phrases(self):
        for phrase in ("Hurry!", "Ends soon", "Only 3 left", "Don't miss this", "limited time offer", "Selling fast"):
            self.assertRegex(phrase, URGENCY)


if __name__ == "__main__":
    unittest.main()
