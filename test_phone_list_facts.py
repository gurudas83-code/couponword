"""The filters, the comparison and the phone checker must see what the pages print."""
import json
import re
import unittest
from pathlib import Path

from python.phone_list_facts import complete, read
from python.site_flow import _headline_facts, _key

ROOT = Path(__file__).resolve().parent
PUBLIC = ROOT / "public"


class ReaderTests(unittest.TestCase):
    def test_reads_plain_sentences(self):
        facts = read([("Battery", "7,000 mAh typical; 6,790 mAh rated"), ("Wired charging", "Up to 80 W SUPERVOOC or 44 W UFCS"),
                      ("Display", "6.78″ IPS LCD, 2460×1080, 120 Hz, 288 Hz touch"), ("Ingress protection", "IP68 and IP69"),
                      ("Front camera", "10.5 MP, f/2.2"), ("Optical stabilization", "OIS on the 50 MP main camera"),
                      ("Software / security support", "Two upgrades and four years of security updates")])
        self.assertEqual(facts, {"mah": 7000, "w": 80, "hz": 120, "ip": "IP68 / IP69", "front": 10.5, "ois": "YES", "sec": 4, "inch": 6.78})

    def test_typical_capacity_wins_over_rated(self):
        self.assertEqual(read([("Battery capacity", "7,605 mAh minimum rated (7,800 mAh typical)")])["mah"], 7800)

    def test_batteries_in_the_specification_audit_are_read(self):
        from python.phone_list_facts import audited_batteries
        sizes = {key: read([row])["mah"] for key, row in audited_batteries().items()}
        self.assertEqual((sizes["apple|iphone 18 pro max"], sizes["apple|iphone air"]), (5391, 3149))
        self.assertEqual(sizes["poco|x8 5g"], 9000)  # India, not the smaller global model

    @unittest.skipUnless((PUBLIC / "data/assistant_knowledge.json").is_file(), "build public/ first")
    def test_batteries_once_missing_from_the_comparison_stay_filled(self):
        once_blank = {"Apple iPhone " + n for n in ("11", "13", "15", "15 Plus", "16 Plus", "16 Pro Max", "16e", "17e", "18 Pro Max", "Air",
                                                    "SE 2022 (iPhone SE 3)")} | {"POCO M8 Power 5G", "POCO X8 Power 5G"}
        phones = json.loads((PUBLIC / "data/assistant_knowledge.json").read_text("utf-8"))["phones"]
        self.assertEqual([p["n"] for p in phones if p["n"] in once_blank and not (p.get("s") or {}).get("mah")], [])

    def test_hedged_or_unrelated_figures_stay_blank(self):
        for row in (("Charging", "MagSafe up to 25 W with a 30 W or higher adapter"), ("Charging", "15 W wireless"),
                    ("Wired reverse charging", "18 W wired reverse charging"), ("Charging", "50% in 15 min with a 60 W or higher adapter"),
                    ("Ingress protection", "Reports disagree between IP54 and IP64; neither is confirmed"),
                    ("Optical stabilization", "Lists OIS; the hands-on reports no OIS"), ("Rear ultrawide", "No dedicated ultrawide; 2 MP depth")):
            self.assertEqual(read([row]), {}, row)

    def test_centimetres_become_inches(self):
        self.assertEqual(read([("Display", "16.69 cm AMOLED; FHD+ 2372 × 1080")])["inch"], 6.57)
        self.assertNotIn("inch", read([("Display", "13.84 cm cover display")]))

    def test_hand_filled_facts_name_a_maker_or_store_page(self):
        from python.phone_list_facts import FILLS, READERS, hand_checked
        self.assertTrue(hand_checked())
        for name, items in json.loads(FILLS.read_text("utf-8"))["phones"].items():
            self.assertLessEqual(set(items), set(READERS) | {"net", "panel"}, name)

    def test_a_recorded_number_is_never_replaced(self):
        self.assertEqual(complete({"s": {"mah": 5000}, "x": {"Battery": "6000 mAh"}}, [], [])["mah"], 5000)

    def test_an_amazon_source_is_tagged_and_marked_sponsored(self):
        card = '<ul class="repo-facts"><li><span>Battery</span> 6,000 mAh</li></ul>'
        row = {"s": {"mah": 6000}}
        amazon = _headline_facts(card, row, "https://www.amazon.in/dp/B0HMRW4MT9")
        self.assertIn('href="https://www.amazon.in/dp/B0HMRW4MT9?tag=guru07cc-21" rel="sponsored nofollow noopener noreferrer">amazon.in</a>', amazon)
        maker = _headline_facts(card, row, "https://www.samsung.com/in/x/")
        self.assertIn('href="https://www.samsung.com/in/x/" rel="nofollow noopener noreferrer">samsung.com</a>', maker)

    def test_4g_and_5g_phones_with_one_name_stay_apart(self):
        self.assertNotEqual(_key("Lava Bold N2"), _key("Lava Bold N2 5G"))
        self.assertNotEqual(_key("Lava Virat V1"), _key("Lava Virat V1 5G"))


@unittest.skipUnless((PUBLIC / "phones/all/index.html").is_file(), "build public/ first")
class PublishedTests(unittest.TestCase):
    def test_a_battery_shown_on_a_card_can_be_filtered(self):
        for route in ("phones/all", "hi/phones/all"):
            page = (PUBLIC / route / "index.html").read_text("utf-8")
            for tag, body in re.findall(r'(<article class="repo-phone"[^>]*>)(.*?)</article>', page, re.S):
                shown = re.search(r"<span>(?:Battery|बैटरी)</span>\s*([\d,]{4,6})\s*mAh", body)
                if shown:
                    self.assertIn("data-mah=", tag, tag[:200])

    def test_hand_filled_facts_are_published(self):
        from python.phone_list_facts import FILLS
        known = {_key(p["n"]): p.get("s", {}) for p in json.loads((PUBLIC / "data/assistant_knowledge.json").read_text("utf-8"))["phones"]}
        for name, items in json.loads(FILLS.read_text("utf-8"))["phones"].items():
            self.assertIn(_key(name), known, name)
            self.assertLessEqual(set(items), set(known[_key(name)]), name)

    def test_phone_checker_has_each_phone_once_with_a_real_refresh_rate(self):
        phones = json.loads((PUBLIC / "data/phone_chooser.json").read_text("utf-8"))["phones"]
        names = [_key(p["name"]) for p in phones]
        self.assertEqual(len(names), len(set(names)))
        for phone in phones:
            self.assertIn(phone["facts"]["refresh_hz"], (None, 60, 90, 120, 144, 165, 185), phone["name"])

    def test_repeated_store_rows_carry_the_phone_name(self):
        cards = json.loads((PUBLIC / "data/mobile_research_catalogue.json").read_text("utf-8"))["model_cards"]
        named = {c["model_key"]: c.get("canonical_name") for c in cards}
        self.assertEqual(named["apple|iphone 15 512gb"], "Apple iPhone 15")
        self.assertIsNone(named["apple|iphone 15"])


if __name__ == "__main__":
    unittest.main()
