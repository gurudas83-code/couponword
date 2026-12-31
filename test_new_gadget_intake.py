"""One entry in data/new_gadgets.json must be enough, and a poor entry must stop the release."""
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from xml.etree import ElementTree as ET

from python import new_gadget_intake as intake

DATA = json.loads(intake.SOURCE.read_text("utf-8"))
TV, BUDS = (dict(e, checked_on="2026-12-01") for e in DATA["examples"])
PUBLIC = Path(__file__).resolve().parent / "public"


def load(*entries):
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "new.json"
        path.write_text(json.dumps({"gadgets": list(entries)}), "utf-8")
        return intake.load(path)


class GadgetIntakeTests(unittest.TestCase):
    def test_examples_are_valid(self):
        self.assertEqual(len(load(TV, BUDS)), 2)

    def test_poor_entries_are_refused(self):
        for change in ({"type": "Fridge"}, {"name": ""}, {"model_code": ""}, {"maker_url": "https://www.flipkart.com/x"},
                       {"maker_url": "http://brand.com"}, {"checked_on": "2999-01-01"}, {"launch_date": "soon"},
                       {"buy": ["Costs ₹40,000"]}, {"sources": {"Battery": "https://x.com/a"}}, {"faqs": [["Q?", "A.", "x"]]},
                       {"specs": dict(TV["specs"], **{"Screen size": "large"})}):
            with self.assertRaises(ValueError, msg=str(change)):
                load(dict(TV, **change))
        for label in intake.TYPES["Earbuds"][3]:
            with self.assertRaises(ValueError, msg=label):
                load(dict(BUDS, specs={k: v for k, v in BUDS["specs"].items() if k != label}))
        with self.assertRaises(ValueError):
            load(TV, dict(TV, name="Another name, same code"))

    def test_page_hub_and_sitemap_are_written_and_repeats_refused(self):
        with tempfile.TemporaryDirectory() as folder:
            out = Path(folder)
            for hub in ("tvs", "accessories", "accessories/earbuds-20"):
                (out / hub).mkdir(parents=True, exist_ok=True)
                (out / hub / "index.html").write_text("<main></main>", "utf-8")
            (out / "sitemap.xml").write_text(f'<urlset xmlns="{intake.NS}"></urlset>', "utf-8")
            with patch.object(intake, "load", return_value=[TV, BUDS]):
                self.assertEqual(intake.publish(out), 2)
                listed = [e.text for e in ET.parse(out / "sitemap.xml").getroot().iter() if e.tag.endswith("loc")]
                for entry, hubs in ((TV, ["tvs"]), (BUDS, ["accessories", "accessories/earbuds-20"])):
                    page = (out / intake.route(entry).strip("/") / "index.html").read_text("utf-8")
                    self.assertIn(entry["maker_url"], page)
                    self.assertNotIn("₹", page)
                    self.assertIn(intake.SITE + intake.route(entry), listed)
                    for hub in hubs:
                        self.assertIn(intake.route(entry), (out / hub / "index.html").read_text("utf-8"))
                with self.assertRaises(ValueError):
                    intake.publish(out)
            (out / "tvs/brand-55x100b").mkdir()
            with patch.object(intake, "load", return_value=[dict(TV, name="Other", model_code="55X100B")]), self.assertRaises(ValueError):
                intake.publish(out)

    @unittest.skipUnless((PUBLIC / "sitemap.xml").is_file(), "build public/ first")
    def test_added_gadgets_are_live_pages(self):
        listed = (PUBLIC / "sitemap.xml").read_text("utf-8")
        for entry in intake.load():
            self.assertTrue((PUBLIC / intake.route(entry).strip("/") / "index.html").is_file(), entry["name"])
            self.assertIn(intake.route(entry), listed)


if __name__ == "__main__":
    unittest.main()
