"""One entry in data/new_phones.json must be enough, and a poor entry must stop the release."""
import copy
import json
import re
import tempfile
import unittest
from pathlib import Path

from python import new_phone_intake as intake

EXAMPLE = json.loads(intake.SOURCE.read_text("utf-8"))["example"]
PUBLIC = Path(__file__).resolve().parent / "public"


def load(*entries):
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "new.json"
        path.write_text(json.dumps({"phones": list(entries)}), "utf-8")
        return intake.load(path)


class IntakeTests(unittest.TestCase):
    def test_example_is_a_valid_entry(self):
        self.assertEqual(load(dict(EXAMPLE, checked_on="2026-12-01"))[0]["name"], EXAMPLE["name"])

    def test_poor_entries_are_refused(self):
        base = dict(EXAMPLE, checked_on="2026-12-01")
        for change in ({"maker_url": "https://www.amazon.in/dp/X"}, {"maker_url": "http://brand.com"}, {"checked_on": "soon"}, {"checked_on": "2999-01-01"}, {"name": ""}):
            with self.assertRaises(ValueError, msg=str(change)):
                load(dict(base, **change))
        for label in intake.REQUIRED:
            poor = copy.deepcopy(base)
            del poor["specs"][label]
            with self.assertRaises(ValueError, msg=label):
                load(poor)
        with self.assertRaises(ValueError):
            load(base, base)

    @unittest.skipUnless((PUBLIC / "data/assistant_knowledge.json").is_file(), "build public/ first")
    def test_added_phones_reach_every_part_of_the_site(self):
        known = {p["u"] for p in json.loads((PUBLIC / "data/assistant_knowledge.json").read_text("utf-8"))["phones"]}
        lists = [(PUBLIC / r / "index.html").read_text("utf-8") for r in ("phones/all", "hi/phones/all")]
        search = (PUBLIC / "data/home_search_index.json").read_text("utf-8")
        for entry in intake.load():
            self.assertIn(intake.route(entry), known)
            self.assertIn(intake.route(entry), search)
            for page in lists:
                self.assertIn(f'id="{intake.slug(entry["name"])}"', page)

    def test_extra_pages_must_be_https_and_match_a_specification(self):
        base = dict(EXAMPLE, checked_on="2026-12-01")
        for change in ({"sources": {"Battery": "http://x.com"}}, {"sources": {"Not listed": "https://x.com/a"}}, {"faqs": [["Q?", "A.", "x"]]}):
            with self.assertRaises(ValueError, msg=str(change)):
                load(dict(base, **change))

    @unittest.skipUnless((PUBLIC / "data/assistant_knowledge.json").is_file(), "build public/ first")
    def test_advice_versions_and_answers_reach_the_page(self):
        for entry in intake.load():
            page = (PUBLIC / intake.route(entry).strip("/") / "index.html").read_text("utf-8")
            for key, anchor in (("buy", "buyer-verdict"), ("versions", "buyer-variants"), ("faqs", "buyer-faq")):
                self.assertEqual(page.count(f'id="{anchor}"'), int(key in entry), entry["name"])

    @unittest.skipUnless((PUBLIC / "data/assistant_knowledge.json").is_file(), "build public/ first")
    def test_assistant_and_list_say_the_same_price(self):
        from python.site_flow import _key
        said = {_key(p["n"]): p["p"][0] for p in json.loads((PUBLIC / "data/assistant_knowledge.json").read_text("utf-8"))["phones"] if p.get("p")}
        page = (PUBLIC / "phones/all/index.html").read_text("utf-8")
        for anchor, price in re.findall(r'<article class="repo-phone"[^>]*\bid="([^"]+)"[^>]*\bdata-price="(\d+)"', page):
            self.assertEqual(said.get(_key(anchor)), int(price), anchor)


if __name__ == "__main__":
    unittest.main()
