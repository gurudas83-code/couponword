"""Upcoming India phones: confirmed-only data, no prices, automatic move to 'Launched'."""
import json
import sys
import unittest
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent
sys.path[:0] = [str(ROOT), str(ROOT / "python")]
from scripts import daily_phone_prices as watch  # noqa: E402

IST = ZoneInfo("Asia/Kolkata")


class UpcomingIndiaPhonesTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads((ROOT / "data/india_upcoming_phones.json").read_text(encoding="utf-8"))
        cls.reviewed = json.loads((ROOT / "data/india_phone_launch_review.json").read_text(encoding="utf-8"))

    def render(self, day):
        return watch.render_upcoming_page(self.data, self.reviewed, datetime.fromisoformat(day + "T10:00").replace(tzinfo=IST))[0]

    def test_every_model_has_sources_and_no_price(self):
        for model in self.data["models"]:
            self.assertTrue(model["sources"], model["name"])
            self.assertTrue(all(url.startswith("https://") for _, url in model["sources"]))
            self.assertNotIn("₹", json.dumps(model, ensure_ascii=False))
        page = self.render("2026-12-01")
        self.assertNotIn("₹", page)
        self.assertEqual(page.count("To be provided soon"), 2 * len(self.data["models"]))
        self.assertIn("Original generic artwork · NOT an actual model photo", page)

    def test_model_moves_to_launched_after_its_date(self):
        before = self.render("2026-12-08")
        after = self.render("2026-12-09")
        self.assertNotIn("Launched in India · December 2026", before)
        self.assertIn("Upcoming · India launch 9 Dec 2026", before)
        self.assertIn("Launched in India · December 2026", after)
        self.assertIn("Launched · 9 Dec 2026", after)


if __name__ == "__main__":
    unittest.main()
