"""Facts found on 31 Dec 2026 must reach the pages that used to say "not confirmed"."""
import json
import re
import unittest
from pathlib import Path

from python.charger_box_page import ADAPTERS, collect
from python.tv_earbuds_workbook_pages import NO_DB_FIGURE, load_catalogue, public_specs

ROOT = Path(__file__).resolve().parent
PUBLIC = ROOT / "public"


class NotConfirmedFills(unittest.TestCase):
    def test_every_adapter_has_an_https_source_and_date(self):
        for name, row in json.loads(ADAPTERS.read_text("utf-8"))["phones"].items():
            self.assertTrue(row["source"].startswith("https://"), name)
            self.assertRegex(row["checked"], r"^\d{4}-\d\d-\d\d$")
            self.assertGreater(row["watts"], 0)

    def test_store_and_press_facts_are_not_called_maker_facts(self):
        for item in load_catalogue()["records"]:
            if item["category"] != "accessories":
                continue
            for spec in public_specs(item):
                if re.search(r"fonearena|croma|reliancedigital|flipkart|digit\.in", spec["source_url"]):
                    self.assertFalse(spec["source_type"].startswith("Manufacturer page"), (item["id"], spec["label"]))

    @unittest.skipUnless((PUBLIC / "guides/charger-in-box/index.html").is_file(), "needs a built site")
    def test_built_pages_show_the_facts(self):
        page = (PUBLIC / "guides/charger-in-box/index.html").read_text("utf-8")
        self.assertRegex(page, r"Infinix Hot 50 5G.{0,900}Yes, 10 W")
        watts = {r["phone"]["n"]: r["watts"] for r in collect(PUBLIC)}
        self.assertEqual(watts["Lava Virat V1 5G"], "10")
        for path in sorted((PUBLIC / "accessories/earbuds-20").glob("eb*/index.html")):
            self.assertNotIn("eb-missing", path.read_text("utf-8").replace(".eb-missing", ""), path.parent.name)
        self.assertEqual(len(NO_DB_FIGURE), 7)


if __name__ == "__main__":
    unittest.main()
