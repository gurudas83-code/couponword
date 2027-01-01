"""Upcoming India phones: confirmed-only data, no prices, automatic move to 'Launched'."""
import json
import re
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
        # Only models without their own dated price page say the price is still to come.
        self.assertEqual(page.count("Announced at launch"), sum("page" not in m for m in self.data["models"]))
        self.assertIn("Illustration · not a photo of this model", page)

    def test_news_is_labelled_unconfirmed_and_kept_apart(self):
        page = self.render("2026-12-30")
        block = page.split('id="news"', 1)[1].split("</section>", 1)[0]
        for item in self.data["news"]:
            self.assertNotIn("₹", item["text"])
            self.assertTrue(item["source"][1].startswith("https://"))
            self.assertIn(item["kind"], ("Leak", "Teaser", "Report"))
        shown = watch.upcoming_news(self.data, datetime(2026, 12, 30).date())
        self.assertEqual(block.count("not confirmed</span>"), len(shown))
        listed = {row["name"] for row in watch.render_upcoming_schema(self.data, datetime(2026, 12, 30).date())["itemListElement"]}
        self.assertFalse(listed & {n["phone"] for n in shown})
        one = {"models": [{"name": "Brand X"}], "news": [{"phone": "Brand X", "published": "2026-12-29"}, {"phone": "Brand Y", "published": "2026-12-29"},
                                                         {"phone": "Brand Z", "published": "2026-11-01"}]}
        self.assertEqual([n["phone"] for n in watch.upcoming_news(one, datetime(2026, 12, 30).date())], ["Brand Y"])
        self.assertNotIn('id="news"', self.render("2028-01-01"))

    def test_every_phone_name_opens_a_complete_pamphlet(self):
        page = self.render("2026-12-26")
        ids = re.findall(r'<dialog class="uc-pamphlet" id="(details-[a-z0-9-]+)"', page)
        self.assertEqual(len(ids), len(self.data["models"]))
        self.assertEqual(len(ids), len(set(ids)))
        self.assertEqual(set(re.findall(r'data-uc-open="([^"]+)"', page)), set(ids))
        for model in self.data["models"]:
            block = page.split(f'id="details-{watch._anchor(model["model_key"])}"', 1)[1].split("</dialog>", 1)[0]
            shown = [v for k, v in model["confirmed"] if k not in watch._DATE_LABELS]
            shown += [v for _, v in (model.get("global_specs") or {}).get("rows", [])] + model.get("unknown", [])
            for value in shown + [url for _, url in model["sources"]]:
                self.assertIn(watch.esc(value), block, model["name"])

    def test_schema_and_title_list_only_phones_still_to_launch(self):
        day = datetime(2026, 12, 26).date()
        names = [row["name"] for row in watch.render_upcoming_schema(self.data, day)["itemListElement"]]
        self.assertNotIn("Motorola Signature 27", names)
        launched = [m for m in self.data["models"] if m.get("launch_date", "9999") <= day.isoformat()]
        self.assertEqual(len(names), len(self.data["models"]) - len(launched))
        # The title names the month of the nearest launch still to come, whatever is on the list.
        ahead = min(m["launch_date"] for m in self.data["models"] if m.get("launch_date", "") > day.isoformat())
        self.assertIn(f"({datetime.fromisoformat(ahead):%B %Y})", watch.upcoming_title(self.data, day))
        two = {"models": [{"launch_date": "2027-01-05"}, {"launch_date": "2026-12-28"}]}
        self.assertIn("(December 2026)", watch.upcoming_title(two, day))
        self.assertIn("(January 2027)", watch.upcoming_title(two, datetime(2026, 12, 28).date()))
        self.assertNotIn("(", watch.upcoming_title(self.data, datetime(2027, 6, 1).date()))

    def test_launched_and_overseas_price_are_not_india_offer(self):
        page = self.render("2027-01-01")
        nothing = page.split('id="details-nothing-phone-4c"', 1)[1].split("</dialog>", 1)[0]
        self.assertIn("8 January 2027", nothing)
        self.assertIn("See dated launch sources below", nothing)
        self.assertNotIn("Announced at launch", nothing)
        malaysia = page.split('id="details-iqoo-16s"', 1)[1].split("</dialog>", 1)[0]
        self.assertIn("MYR 2,999", malaysia)
        self.assertIn("Not an India price", malaysia)
        self.assertIn("Announced at launch", malaysia)
        self.assertNotIn("MYR", json.dumps(watch.render_upcoming_schema(self.data, datetime(2027, 1, 1).date())))

    def test_model_moves_to_launched_after_its_date(self):
        before = self.render("2026-12-08")
        after = self.render("2026-12-09")
        self.assertNotIn("Launched in India · December 2026", before)
        self.assertIn("Upcoming · 9 Dec 2026", before)
        self.assertIn("Launched in India · December 2026", after)
        self.assertIn("Launched · 9 Dec 2026", after)


if __name__ == "__main__":
    unittest.main()
