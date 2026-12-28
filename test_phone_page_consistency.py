"""No phone page may contradict itself about a fact or a price."""
import html
import json
import re
import unittest
from pathlib import Path

PUBLIC = Path(__file__).resolve().parent / "public"
FACTS = PUBLIC / "data/assistant_knowledge.json"


@unittest.skipUnless(FACTS.is_file(), "build public/ first")
class PhonePageConsistencyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pages = []
        for row in json.loads(FACTS.read_text("utf-8"))["phones"]:
            for prefix in ("", "/hi"):
                path = PUBLIC / (prefix + row["u"]).strip("/") / "index.html"
                if "#" not in row["u"] and path.is_file() and 'http-equiv="refresh"' not in path.read_text("utf-8")[:900]:  # a forward is not a phone page
                    cls.pages.append((prefix + row["u"], row, html.unescape(path.read_text("utf-8"))))

    def test_every_phone_shows_a_dated_or_launch_price(self):
        for route, _, page in self.pages:
            if route.endswith("samsung-galaxy-a37-5g/"):  # this page has its own price block
                continue
            top = page.split('class="pc-money', 1)[1].split('class="pc-nav', 1)[0]
            self.assertIn("₹", top, route)
            self.assertIn("<time datetime=", top, route)

    def test_recorded_facts_are_not_called_missing(self):
        labels = {"wired charging power": "w", "optical stabilisation": "ois", "a water rating": "ip", "security update years": "sec"}
        for route, row, page in self.pages:
            for listed in re.findall(r"Not found on the maker’s pages so far: (.*?)\. Ask", page):
                for label in listed.split(", "):
                    self.assertFalse((row.get("s") or {}).get(labels[label]), f"{route}: {label}")
            self.assertFalse("still appears in that page" in page, route)
            self.assertFalse(row.get("p") and "Current price unavailable" in page, route)

    def test_hindi_a27_does_not_doubt_its_own_updates(self):
        page = next(p for r, _, p in self.pages if r == "/hi/phones/samsung-galaxy-a27-5g/")
        self.assertNotIn("पक्की नहीं हुईं", page)


if __name__ == "__main__":
    unittest.main()
