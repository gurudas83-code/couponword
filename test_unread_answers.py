"""The rewritten answers say only what is on file, and stay useful in both languages."""
import json
import re
import unittest
from datetime import date
from pathlib import Path

from python import budget_picks, unread_answers as ua, unread_answers_design as design
from python.retired_pages import merged

PUBLIC = Path(__file__).resolve().parent / "public"
BUILT = (PUBLIC / "answers/best-battery-phone-under-35000/index.html").is_file()
# Questions merged into another page are checked there (test_page_fixes.py).
KEPT = {route: row for route, row in ua.PAGES.items() if route not in merged()}


def page(route, hi=False):
    path = PUBLIC / (("hi" if hi else "") + route).strip("/")
    return (path if route.endswith(".html") else path / "index.html").read_text("utf-8")


class Data(unittest.TestCase):
    def test_every_pick_fits_its_budget(self):
        for route, (cap, picks, *_rest) in ua.PAGES.items():
            for name, *_ in picks:
                self.assertLess(budget_picks.seen(ua.KEYS[name])[0], cap, f"{name} on {route}")

    def test_phones_gone_from_the_shelf_are_not_picks(self):
        # 25 Dec 2026: no Galaxy A17 on Flipkart; the Redmi 15 and Z10x in stock cost ₹26,999.
        gone = {"Samsung Galaxy A17 5G", "Redmi 15 5G", "iQOO Z10x 5G"}
        for route, (cap, picks, *_rest) in ua.PAGES.items():
            if cap <= 30000:
                self.assertFalse(gone & {p[0] for p in picks}, route)

    def test_power_bank_estimate_stays_below_the_simple_division(self):
        self.assertEqual(ua.refills(5000), "2.8")
        for mah in (3561, 5000, 6500, 7000):
            self.assertLess(float(ua.refills(mah)), 20000 / mah)

    def test_charging_minutes_are_sorted_and_linked(self):
        for names in (ua.F25, ua.F30):
            times = [int(ua.MINUTES[n][2].split()[0]) for n in names]
            self.assertEqual(times, sorted(times))
        for _mah, _watts, _time, url in ua.MINUTES.values():
            self.assertTrue(url.startswith("https://www.91mobiles.com/"))

    def test_battery_picks_have_a_result_or_a_recorded_search(self):
        for route, (_cap, picks, *_rest) in ua.PAGES.items():
            if re.search("best-battery|[67]000mah", route):
                for name, *_ in picks:
                    self.assertTrue(name in ua.LAB or name in ua.NOT_TESTED, f"{name} on {route}")
        self.assertFalse(set(ua.LAB) & set(ua.NOT_TESTED))

    def test_longest_claims_agree_with_the_lab(self):
        def minutes(name):
            text = ua.LAB[name][1]
            return float(text.split()[0]) * 60 + (int(text.split()[2]) if "min" in text else 0)
        for route, (_cap, picks, *_rest) in ua.PAGES.items():
            tested = [p for p in picks if p[0] in ua.LAB]
            for name, role, *_ in tested:
                if "Longest" in role[0] and "runtime" in role[0]:
                    self.assertEqual(minutes(name), max(minutes(p[0]) for p in tested), f"{name} on {route}")

    def test_lab_hours_come_from_one_lab(self):
        for _mah, hours, url in ua.LAB.values():
            self.assertTrue(url.startswith("https://www.91mobiles.com/"))
            self.assertRegex(hours, r"^(\d+ h \d+ min|\d+\.\d h)$")


@unittest.skipUnless(BUILT, "build public/ first")
class Built(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.phones = {p["n"]: p for p in json.loads((PUBLIC / "data/assistant_knowledge.json").read_text("utf-8"))["phones"]}

    def test_figures_match_the_recorded_specifications(self):
        for _cap, picks, *_rest in ua.PAGES.values():
            for name, _role, why, _skip in picks:
                spec, facts = dict(self.phones[name]["s"]), self.phones[name].get("x") or {}
                for (phone, field), (value, url) in ua.MAKER_FACTS.items():
                    if phone == name:
                        self.assertTrue(url.startswith("https://www."))
                        spec[field] = value
                for text in why:
                    for found in re.findall(r"(\d{4}) mAh", text):
                        if "8000 mAh OnePlus" in text or "8000 mAh वाले OnePlus" in text:
                            self.assertIn(int(found), (int(spec["mah"]), 8000), name)
                        else:
                            self.assertEqual(int(found), int(spec["mah"]), name)
                    for found in re.findall(r"(\d+) W\b", text):
                        self.assertEqual(int(found), int(spec["w"]), name)
                    for found in re.findall(r"IP\d\d", text):
                        self.assertIn(found, spec["ip"], name)
                    for found in re.findall(r"(\d) (?:years of security|साल के security)", text):
                        self.assertEqual(int(found), spec["sec"], name)
                    for found in re.findall(r"(\d{3}) (?:g\b|ग्राम)", text):
                        self.assertIn(found, str(facts.get("Weight")), name)
                if "OIS" in why[0]:
                    self.assertEqual(spec["ois"], "YES", name)
                for found in re.findall(r"(\d+) MP ultrawide", why[0]):
                    self.assertEqual(int(found), spec["uw"], name)
                if "AMOLED" in why[0]:
                    self.assertRegex(spec["panel"], "AMOLED|OLED", name)

    def test_answer_then_picks_then_the_extra(self):
        for route, (_cap, picks, _extra, titles, _desc, heads, _short) in KEPT.items():
            for hi in (False, True):
                markup, n = page(route, hi), int(hi)
                from python.ten_pages import PAGES as TEN  # these carry the month of their newest price
                if ("/hi" if hi else "") + route not in TEN:
                    self.assertIn(f"<title>{titles[n]}</title>", markup)
                self.assertLessEqual(len(titles[n]), 65)
                self.assertEqual(re.findall(r"<h1[^>]*>(.*?)</h1>", markup), [heads[n]])
                self.assertEqual(re.findall(r'data-pick="([^"]+)"', markup.split('class="cw-merged"')[0]), [p[0] for p in picks], route)
                order = [markup.index(f'id="{i}"') for i in ("answer-quick", "top-picks", "answer-extra", "answer-checks")]
                self.assertEqual(order, sorted(order))
                self.assertNotIn("in our records", markup.split('id="top-picks"')[0])

    def test_extras_repeat_recorded_specifications(self):
        for name, chip, cameras, years in ua.BESIDES[0]:
            spec = next(p["s"] for n, p in self.phones.items() if n.replace(" 5G", "") == name)
            self.assertIn(chip, spec["chip"])
            self.assertIn(f'{int(spec["front"])} MP front', cameras)
            self.assertIn(chip.split()[0], ("Dimensity", "Snapdragon"))
            self.assertEqual(years, f'{spec["sec"]} years' if spec.get("sec") else "Not confirmed")

    def test_no_result_is_claimed_only_after_a_recorded_search(self):
        for route in ua.PAGES:
            for said in re.findall(r"found no (?:result|time)[^.]*", page(route)):
                self.assertTrue(any(n.removesuffix(" 5G").removeprefix("Samsung ").removeprefix("Galaxy ") in said for n in ua.NOT_TESTED), said)

    def test_water_page_names_the_p3_and_keeps_the_warranty_limit(self):
        route = "/answers/paani-se-bachne-wala-phone-under-30000/"
        for hi, warranty in ((False, "not covered by the warranty"), (True, "वारंटी में नहीं आती")):
            markup = page(route, hi)
            for text in (warranty, ua.REALME_P3, ua.REALME_14X, "iec.ch/taxonomy/term/914"):
                self.assertIn(text, markup)
        self.assertIn("IP66, IP68, IP69", page("/hi/answers/5g-mobile-under-20000/", False))
        twenty = (PUBLIC / "seo/phones-under-20000.html").read_text("utf-8")
        self.assertIn("rated IP66, IP68 and IP69 against water", twenty)
        self.assertIn("warranty does not cover water damage", twenty)

    def test_gaming_page_shows_the_fan_comparison_after_its_picks(self):
        for hi in (False, True):
            markup = page("/answers/gaming-phone-under-30000/", hi)
            self.assertLess(markup.index('id="answer-quick"'), markup.index('id="answer-extra"'))
            for value in ("95.6", "114.6", "40.5°C", "35.6°C"):
                self.assertIn(value, markup)

    def test_every_internal_link_on_these_pages_opens(self):
        pages = [page(r, hi) for r in KEPT for hi in (False, True)] + [page(r) for r in ua.ACCESSORIES]
        for markup in pages:
            for link in re.findall(r'href="(/[^"#?]*)"', markup.split("<main", 1)[1].split("</main>", 1)[0]):
                target = PUBLIC / link.strip("/")
                self.assertTrue(target.is_file() or (target / "index.html").is_file(), link)
            for anchor in re.findall(r'href="#([^"]+)"', markup.split("<main", 1)[1]):
                self.assertIn(f'id="{anchor}"', markup)

    def test_accessories_answer_before_the_specifications(self):
        for route in ua.ACCESSORIES:
            markup = page(route)
            self.assertLess(markup.index('id="fit"'), markup.index("maker specifications"))
            self.assertIn("We have not tested these products ourselves", markup)
        self.assertIn("40 W or more", page("/accessories/apple-20w-usb-c-adapter/"))
        self.assertIn("74 Wh", page("/accessories/xiaomi-power-bank-4i-20000-33w/"))

    def test_buying_comes_before_sharing_on_all_twenty_answers(self):
        gaming = "/answers/gaming-phone-under-30000/"
        pages = [("/hi" if hi else "") + r for r in (*KEPT, gaming) for hi in (False, True)] + list(ua.ACCESSORIES)
        self.assertEqual(len(pages), 2 * len(KEPT) + 2 + len(ua.ACCESSORIES))
        for route in pages:
            markup = page(route)
            self.assertEqual(markup.count('class="cwg-share"'), 1, route)
            self.assertEqual(markup.count('class="cw-go"'), 1, route)
            self.assertLess(markup.index('class="cw-go"'), markup.index('class="cwg-share"'), route)
            self.assertIn(design.SHEET, markup)
        for route, (_cap, picks, *_rest) in KEPT.items():
            for hi in (False, True):
                self.assertEqual(page(route, hi).split('class="cw-merged"')[0].count('class="cw-buy"'), len(picks), route)
        for route in ua.ACCESSORIES:
            self.assertIn("open a search, not a checked listing", page(route))


class BoxParts(unittest.TestCase):
    """The layout step moves parts of a page and may not drop a word."""

    BEFORE = ('<html><body data-x=""><main id="main"><h1>T</h1><section id="answer-quick"><h2>Short</h2><p>Yes.</p></section>'
              '<nav class="answer-toc"><a href="#a">Jump</a></nav><h2>Odd heading</h2><p>Kept text</p>'
              '<section id="answer-compare"><h2>Table</h2><p>Rows</p></section></main></body></html>')

    def test_unknown_parts_go_to_the_last_box_and_nothing_is_lost(self):
        from python import box_pages as bp
        after = bp.boxes(self.BEFORE, "/answers/gaming-phone-under-30000/", False)
        self.assertFalse(bp.lost(self.BEFORE, after))
        self.assertIn("Kept text", after.split('id="bx-questions"')[1])
        self.assertIn("Rows", after.split('id="bx-rank"')[1].split('id="bx-questions"')[0])
        self.assertLess(after.index("Yes."), after.index('id="bx-boxes"'))
        self.assertNotIn("Jump", after)
        self.assertTrue(bp.lost(self.BEFORE, after.replace("Kept text", "")))


@unittest.skipUnless(BUILT, "Build public first")
class GuidePagesInBoxes(unittest.TestCase):
    def test_answer_first_then_boxes_with_the_whole_page_in_the_html(self):
        from python import box_pages as bp
        for route in bp.PAGES:
            for hi in (False, True):
                markup = page(route, hi)
                nav = re.search(r'<nav class="bx-nav".*?</nav>', markup, re.S)[0]
                targets = re.findall(r'href="#([^"]+)"', nav)
                self.assertGreaterEqual(len(targets), 4, route)
                self.assertEqual(targets, re.findall(r'<section class="bx-panel" id="([^"]+)"', markup), route)
                self.assertLess(markup.index('class="bx-short"'), markup.index('class="bx-nav"'), route)
                self.assertEqual(len(re.findall(r"<h1[ >]", markup)), 1, route)
                ids = re.findall(r'\sid="([^"]+)"', markup[markup.index("<main"):markup.index("</main>")])
                self.assertEqual(len(ids), len(set(ids)), (route, hi))
                for target in set(re.findall(r'href="#([^"]+)"', markup[markup.index("<main"):])):
                    self.assertIn(f'id="{target}"', markup, (route, hi))


@unittest.skipUnless(BUILT, "Build public first")
class IndexedBuyerBoxes(unittest.TestCase):
    def test_visible_boxes_and_native_section_links(self):
        for route in design.INDEXED_BOX_ROUTES:
            markup = page(route)
            self.assertIn(design.INDEXED_BOX_SHEET, markup)
            self.assertIn("data-cw-indexed-boxes", markup)
            nav = re.search(r'<nav class="ib-jump".*?</nav>', markup, re.S).group(0)
            targets = re.findall(r'href="#([^"]+)"', nav)
            self.assertEqual(len(targets), 5)
            for target in targets:
                self.assertEqual(markup.count(f'id="{target}"'), 1, (route, target))
            self.assertGreaterEqual(markup.count("ib-panel"), 4)
            self.assertEqual(len(re.findall(r"<h1[ >]", markup)), 1)
            self.assertIn(f'https://coupon-world.in{route}', markup)
            self.assertNotRegex(markup, r'<meta name="robots" content="[^"]*noindex')

    def test_buyer_information_remains_in_initial_html(self):
        markers = (
            ("Find your iPhone", "100–240 V AC", "Keep your current charger or upgrade?", "Before you order", "maker specifications"),
            ("How many times will it fill your phone?", "74 Wh", "Can you take it on a flight in India?", "Will it fast-charge your phone?", "maker specifications"),
            ("Viewing distance to TV size: quick table", "55, 65 or 75 inches", "data-reference-angle", "How to use this result"),
            ("hi-home-decisions", "budget-picks", "hub-questions", "top-answers", "new-phones"),
        )
        for route, values in zip(design.INDEXED_BOX_ROUTES, markers):
            markup = page(route)
            # No extra fetch is needed to obtain any of the main answers.
            main = re.search(r"<main.*?</main>", markup, re.S).group(0)
            for marker in values:
                self.assertIn(marker, main, route)
        css = (PUBLIC / "assets/indexed-buyer-boxes.css").read_text("utf-8")
        self.assertNotRegex(re.sub(r"/\*.*?\*/", "", css, flags=re.S), r"display\s*:\s*none")


class LaunchGap(unittest.TestCase):
    ROW = {"phone": {"launch": 14999, "now": 18999, "memory": "8/128 GB", "date": "2026-12-20", "store": "Flipkart", "launch_url": "https://www.vivo.com/in"}}

    def row(self, today="2026-12-24", hi=False, **change):
        seen = dict(price=18999, ram=8, storage=128, colour="", when="2026-12-20", store="Flipkart", url="https://www.flipkart.com/x") | change
        return design.price_row("Phone 5G", tuple(seen.values()), self.ROW, hi, date.fromisoformat(today))[0]

    def test_gap_needs_the_same_memory_day_store_and_a_fresh_price(self):
        self.assertIn("₹4,000 above launch", self.row())
        self.assertIn("लॉन्च से ₹4,000 महँगा", self.row(hi=True))
        for change in ({"storage": 256}, {"store": "Croma"}, {"when": "2026-12-21"}, {"price": 17999}):
            self.assertNotIn("launch", self.row(**change))
        old = self.row(today="2027-01-10")
        self.assertNotIn("₹", old)
        self.assertNotIn("launch", old)


if __name__ == "__main__":
    unittest.main()
