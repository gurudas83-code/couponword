"""Budget lists and search must use the newest price on file, and plain words must keep every figure."""
import copy
import json
import re
import unittest
from pathlib import Path

from python import newest_catalogue_price as newest
from python.plain_words import convert, hindi_line

PUBLIC = Path(__file__).resolve().parent / "public"


class NewestCataloguePriceTests(unittest.TestCase):
    def card(self, key, **ref):
        return {"model_key": key, "research_budget_reference": {"reference_price_inr": 24999, "ram_gb": 6, "storage_gb": 128, "retailer": "Flipkart",
                "checked_at": "IST 2026-11-03 16:09:56", "source_url": "https://www.flipkart.com/x", "stock_indication": "STOCK_NOT_CONFIRMED", **ref}}

    def test_later_check_replaces_the_saved_price(self):
        card = self.card("samsung|galaxy f70 pro 5g")
        self.assertEqual(newest.refresh([card]), 1)
        self.assertGreater(card["research_budget_reference"]["reference_price_inr"], 25000)
        self.assertEqual(newest.refresh([card]), 0)

    def test_newer_or_unknown_price_is_kept(self):
        for card in (self.card("samsung|galaxy f70 pro 5g", checked_at="IST 2099-01-01 00:00:00"), self.card("samsung|galaxy m47 5g", checked_at="IST 2026-12-28 00:00:00"), self.card("nobody|unknown phone")):
            before = copy.deepcopy(card)
            newest.refresh([card])
            self.assertEqual(card, before)

    def test_sold_out_phone_is_not_suggested(self):
        card = self.card("oppo|k13 turbo", checked_at="IST 2026-11-03 16:09:56")
        newest.refresh([card])
        self.assertNotIn("research_budget_reference", card)

    @unittest.skipUnless((PUBLIC / "data/mobile_research_catalogue.json").is_file(), "build public/ first")
    def test_published_catalogue_holds_no_superseded_price(self):
        cards = json.loads((PUBLIC / "data/mobile_research_catalogue.json").read_text("utf-8"))["model_cards"]
        self.assertEqual(newest.refresh(cards), 0)


class PlainWordsTests(unittest.TestCase):
    def test_figures_survive_translation(self):
        for line in ("6.7-inch FHD+ Super AMOLED display with up to 120 Hz refresh rate", "50 MP OIS main, 8 MP ultra-wide and 5 MP macro cameras",
                     "Four Android upgrades and five years of security updates", "6.3-inch Actua OLED display with Smooth Display from 60 Hz to 120 Hz"):
            made = hindi_line(line)
            self.assertRegex(made, "[ऀ-ॿ]")
            for figure in re.findall(r"\d[\d.]*", made):
                self.assertTrue(figure in line or figure in "45", (figure, line))
        self.assertIsNone(hindi_line("50 MP main with OIS"))
        self.assertIn("120 Hz", hindi_line("6.3-inch Actua OLED display with Smooth Display from 60 Hz to 120 Hz"))
        self.assertIsNone(hindi_line("6.78-inch 1.5K 120Hz display with 6000-nit peak brightness."))

    def test_only_visible_text_changes(self):
        page = '<a href="/x?q=India SKU" title="India SKU">Check the India SKU</a><script>"SKU"</script>'
        self.assertEqual(convert(page, False), '<a href="/x?q=India SKU" title="India SKU">Check the India model</a><script>"SKU"</script>')
        self.assertEqual(convert("<p>IP68 and IP69 water and dust resistance.</p>", True), "<p>IP68 और IP69: पानी और धूल से बचाव</p>")


if __name__ == "__main__":
    unittest.main()
