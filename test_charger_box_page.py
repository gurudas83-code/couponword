"""The charger list never guesses, and says the same thing as the phone's own page."""
import re
import unittest
from pathlib import Path

from python.charger_box_page import ROUTE, answer, collect, iphone_need

PUBLIC = Path(__file__).resolve().parent / "public"


class Rules(unittest.TestCase):
    def test_oem_box_is_exact_and_independent_of_phone_limit(self):
        from python.charger_box_page import oem_pack
        phone = {"n": "OPPO K13 5G", "p": [None, "", "", "8 GB RAM / 128 GB"], "s": {"w": 80}}
        self.assertEqual(oem_pack(phone)[1:], ("CPH2729", "https://www.oppo.com/in/smartphones/series-k/k13-5g/specs/", ""))
        self.assertIsNone(oem_pack(phone | {"n": "OPPO K13 Turbo 5G"}))
        self.assertIsNone(oem_pack(phone | {"p": [None, "", "", "8 GB RAM / 256 GB"]}))
        self.assertIsNone(oem_pack(phone | {"o": [None, "", "8 GB + 256 GB"]}))
        self.assertIsNone(oem_pack(phone | {"p": [None, "", ""]}))
        self.assertEqual(oem_pack({"n": "realme GT 6T"})[-1], "120")
        self.assertEqual(oem_pack({"n": "vivo V40 Pro", "o": [None, "", "8 GB + 256 GB"]})[-1], "")

    def test_stock_uses_only_matching_dated_packs(self):
        from datetime import date
        from python.charger_box_page import _sold_out_date, INDIA_PACKS
        today = date(2026, 12, 30)
        for name, color, amount in (("Infinix Hot 50 5G", "Sleek Black", 9999),
                                    ("Lava Yuva 5G", "Mystic Green", 8699)):
            old = "2026-12-28"
            phone = {"n": name, "o": [amount, old, "4 GB + 128 GB"]}
            row = dict(topic="5G", store="Flipkart", item=f"{name} · 4/128 GB · {color}",
                       url=INDIA_PACKS[name][2], seen={"2026-12-30": amount, "2026-12-31": amount},
                       availability={"2026-12-30": "sold_out", "2026-12-31": "sold_out"})
            self.assertEqual(_sold_out_date(phone, [row], today), "2026-12-30")
            for mismatch in (dict(store="Croma"), dict(url="another"), dict(item=name),
                             dict(availability={"2026-12-30": "notify_only"})):
                self.assertEqual(_sold_out_date(phone, [row | mismatch], today), old)
            phone["o"][2] = "8 GB + 128 GB"
            self.assertEqual(_sold_out_date(phone, [row], today), old)

    def test_answers(self):
        self.assertEqual(answer(["33 W adapter", "USB cable"], []), ("yes", "33"))
        self.assertEqual(answer(["USB-C charge cable"], ["Power adapter and EarPods"]), ("no", ""))
        self.assertEqual(answer(["Quick Switch data-transfer adapter"], ["USB-C wall charger (sold separately)"]), ("no", ""))
        self.assertEqual(answer(["90 W TurboPower charger"], ["50 W wireless charger"]), ("yes", "90"))
        self.assertEqual(answer(["USB-C cable"], []), ("unlisted", ""))


@unittest.skipUnless((PUBLIC / "guides/charger-in-box/index.html").is_file(), "build public/ first")
class Built(unittest.TestCase):
    def test_pages(self):
        rows = collect(PUBLIC)
        states = {r["phone"]["n"]: r["state"] for r in rows}
        self.assertEqual(states["Samsung Galaxy A56 5G"], "no")
        self.assertEqual(states["Apple iPhone 16"], "no")
        for phone in ("Google Pixel 9a", "CMF Phone 1", "Apple iPhone 16e"):
            self.assertEqual(states[phone], "no")
        self.assertEqual(states["OnePlus 13"], "yes")
        for name in ("Lava Yuva 5G", "Lava Bold N2"):
            self.assertEqual(states[name], "yes")
            self.assertFalse(next(r["watts"] for r in rows if r["phone"]["n"] == name))
        self.assertEqual(states["Samsung Galaxy F16 5G"], "unlisted")
        for name in ("Nothing Phone (3a)", "Nothing Phone (3a) Pro"):  # Croma: the later CMF Phone 2 Pro was Nothing's first with one
            self.assertEqual(states[name], "no")
        self.assertIn("40 W", iphone_need("Apple iPhone 17 Pro", False))
        self.assertIn("60 W", iphone_need("Apple iPhone 18 Pro", True))
        for name in ("Apple iPhone 17e", "Apple iPhone 16", "Apple iPhone Air"):
            self.assertEqual(iphone_need(name, False), "")
        for prefix in ("", "/hi"):
            markup = (PUBLIC / (prefix + ROUTE).strip("/") / "index.html").read_text("utf-8")
            self.assertNotIn("<!--cb:", markup)
            self.assertNotIn(f"{len(rows)} {len(rows)}", markup)
            self.assertIn(str(len(rows)), re.search(r"<title>(.*?)</title>", markup).group(1))
            for r in rows:
                self.assertIn(r["phone"]["n"], markup)
            self.assertIn(f"https://coupon-world.in{prefix}{ROUTE}<", (PUBLIC / "sitemap.xml").read_text("utf-8"))


@unittest.skipUnless((PUBLIC / "guides/charger-in-box/index.html").is_file(), "build public/ first")
class BuyerJourneys(unittest.TestCase):
    """Run with the scheduled Pages release gate. No network or paid API access."""
    def test_six_guides(self):
        from python.buyer_tools import anchor, PACKS
        from python.tv_size_calculator import size_for
        from collections import Counter
        self.assertEqual([size_for(x) for x in (5.75, 6, 6.5, 8, 9, 10, 12)], [42,43,48,55,65,65,85])
        def page(route):
            path = PUBLIC / route.strip("/")
            markup = ((path / "index.html") if route.endswith("/") else path).read_text("utf-8")
            self.assertEqual(len(re.findall(r"<h1\b", markup)), 1, route)
            self.assertIn("https://coupon-world.in" + route, markup)
            self.assertNotIn('name="robots" content="noindex', markup)
            return markup
        rows = collect(PUBLIC)
        stats = Counter(r["state"] for r in rows)
        names = [anchor(r['phone']['n']) for r in rows]
        self.assertEqual(len(set(names)), len(names))
        for prefix in ("", "/hi"):
            guide = page(prefix + ROUTE)
            self.assertEqual(guide.count('data-box-state="'), len(rows))
            for identifier in names:
                self.assertEqual(guide.count(f'id="{identifier}"'), 1, identifier)
            self.assertIn('id="cb-pending"', guide)
            self.assertIn("my-device-displays-a-water-drop-icon-and-will-not-charge/", guide)
            self.assertIn("Just Scan", page(prefix+"/tvs/42-inch/"))
            self.assertIn('id="tv-all-in"', page(prefix+"/tvs/42-inch/"))
            self.assertIn('id="cw-42-compare"', page(prefix+"/tvs/42-inch/"))
        calc = page("/hi/tvs/tv-size-calculator/")
        self.assertIn("10 फ़ुट पर 65 इंच", calc)
        self.assertNotIn("10 फ़ुट पर 75 इंच", calc)
        budget = page("/hi/seo/phones-under-10000.html")
        self.assertIn('id="bp-total"', budget)
        self.assertIn("open-box-delivery-flipkart-customer-trust", budget)
        for word in ("21:9", "61.7", "71.2", "articles/00031431"):
            self.assertIn(word, calc)
        for name in PACKS:
            self.assertIn(f'/hi{ROUTE}#{anchor(name)}', budget)
            self.assertIn(anchor(name), names)
        print("Charger evidence by status:", dict(stats))


if __name__ == "__main__":
    unittest.main()
