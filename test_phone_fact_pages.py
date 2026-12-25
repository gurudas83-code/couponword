"""Phone pages made from recorded facts: complete, sourced and unlike each other."""
import csv
import itertools
import json
import os
import re
import unittest
from pathlib import Path

from python.phone_fact_pages import alternatives, chip_name, ready, rupees, standouts, tier

ROOT = Path(__file__).resolve().parent
BUILT = Path(os.environ.get("CW_PUBLIC", ROOT / "public"))


def phone(name, price=None, chip="Snapdragon 7 Gen 3", **facts):
    row = {"n": name, "b": name.split()[0], "u": f"/phones/{name.lower().replace(' ', '-')}/", "s": {"chip": chip, "inch": 6.7, "hz": 120, "mah": 5000, "w": 45, **facts}}
    if price:
        row["p"] = [price, "Flipkart", "2026-12-21", ""]
    return row


class Rules(unittest.TestCase):
    def test_a_missing_headline_figure_means_no_page(self):
        facts = {"chip": "Dimensity 7300", "inch": 6.7, "hz": 120, "mah": 5000, "main": 50, "front": 16, "w": 45, "net": "5G", "ip": "IP64"}
        self.assertTrue(ready("OPPO X", facts))
        self.assertFalse(ready("OPPO X", {k: v for k, v in facts.items() if k != "front"}))
        self.assertFalse(ready("OPPO X", {**facts, "chip": "4.74 GHz, 3.6 GHz"}))

    def test_only_a_clear_lead_is_praised_and_weakness_is_told(self):
        others = [phone(f"Brand{i} One", 20000, mah=5000 + i) for i in range(12)]
        notes = standouts(phone("Big Phone", 20000, mah=7000, w=18), others)
        self.assertEqual([x[1] for x in notes["good"]], ["mah"])
        self.assertEqual([x[1] for x in notes["weak"]], ["w"])
        self.assertIn("12", notes["good"][0][2])
        self.assertEqual(standouts(phone("Same Phone", 20000, mah=5006), others)["good"], [])

    def test_rivals_match_in_class_and_price(self):
        me = phone("Top Phone", chip="Snapdragon 8 Elite")
        self.assertEqual(alternatives(me, [me, phone("Small One", chip="Helio G85")]), [])
        priced = phone("Mid Phone", 20000)
        near, far = phone("Near One", 21000), phone("Far One", 45000)
        self.assertEqual([p["n"] for p in alternatives(priced, [priced, near, far])], ["Near One"])

    def test_words(self):
        self.assertEqual(rupees(134999), "₹1,34,999")
        self.assertEqual(chip_name("Qualcomm Snapdragon 8 Gen 3 Mobile Platform"), "Snapdragon 8 Gen 3")
        self.assertGreater(tier("Snapdragon 8 Elite"), tier("MediaTek Dimensity 6300"))


@unittest.skipUnless((BUILT / "data/phones.json").is_file(), "needs a built site")
class Published(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pages = {p: p.read_text("utf-8") for p in BUILT.glob("**/phones/*/index.html") if '<main id="main" class="pf ' in p.read_text("utf-8")}
        cls.phone_pages = {p: m for p, m in cls.pages.items() if p.parent.name != "open-data"}

    def test_every_page_is_finished_and_sourced(self):
        self.assertGreater(len(self.phone_pages), 150)
        for path, markup in self.phone_pages.items():
            self.assertNotIn("<!--pf:", markup, path)
            self.assertEqual(markup.count("<h1"), 1, path)
            self.assertRegex(markup, r'spec-sheet-sources"><a href="https://', path)

    def test_titles_and_descriptions_are_unique(self):
        for pattern in (r"<title>(.*?)</title>", r'name="description" content="([^"]*)"'):
            found = [re.search(pattern, m).group(1) for m in self.phone_pages.values()]
            self.assertEqual(len(found), len(set(found)))

    def test_pages_do_not_read_alike(self):
        def shingles(markup):
            # Buttons, fact tiles, panel titles and store rows are the same controls on every phone page; compare the writing.
            markup = re.sub(r'<nav class="pc-nav.*?</nav>|<div class="pc-head">.*?</div>|<a [^>]*class="pc-back">.*?</a>|<ul class="pc-prices">.*?</ul>|<p class="pc-hint">.*?</p>|<div role="group" class="pc-offers.*?</div>|<div class="pc-actions">.*?</div>|<div class="pc-money.*?</div>|<dl class="pc-facts.*?</dl>', " ", markup, flags=re.S)
            words = re.findall(r"[\w\u0900-\u097f]+", re.sub(r"<[^>]+>", " ", markup[markup.index("<h1"):markup.index("</main>")]).lower())
            return set(zip(words, words[1:], words[2:], words[3:], words[4:]))
        for hindi in (False, True):
            sets = [(p, shingles(m)) for p, m in self.phone_pages.items() if ("/hi/phones/" in p.as_posix()) == hindi]
            for (a, x), (b, y) in itertools.combinations(sets, 2):
                self.assertLess(len(x & y) / min(len(x), len(y)), .8, f"{a} and {b}")

    def test_data_files_agree(self):
        data = json.loads((BUILT / "data/phones.json").read_text("utf-8"))
        rows = list(csv.DictReader((BUILT / "data/phones.csv").read_text("utf-8").splitlines()))
        self.assertEqual(data["count"], len(rows))
        self.assertGreater(len(rows), 240)
        for row in data["phones"]:
            self.assertTrue(row["price_inr"] is None or row["price_date"], row["name"])
        self.assertIn("/llms-full.txt", (BUILT / "llms.txt").read_text("utf-8"))


if __name__ == "__main__":
    unittest.main()
