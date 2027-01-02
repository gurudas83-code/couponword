"""The added answers fit their budget, stay readable and disappear when prices go stale."""
import json
import re
import unittest
from datetime import date, timedelta
from pathlib import Path

from python import query_sections as qs

PUBLIC = Path(__file__).resolve().parent / "public"
READY = (PUBLIC / "data/assistant_knowledge.json").is_file()


def page(route):
    path = PUBLIC / route.strip("/")
    return (path / "index.html" if route.endswith("/") else path).read_text("utf-8")


def block(markup, ident):
    start = re.search(r'<section\b[^>]*\bid="' + re.escape(ident) + r'"[^>]*>', markup).start()
    return markup[start:markup.index("</section>", start)]


@unittest.skipUnless(READY, "build public/ first")
class QuerySections(unittest.TestCase):
    def test_no_row_is_above_its_budget(self):
        for hi in (False, True):
            pg = qs.Page(PUBLIC, hi, date.today())
            for cap in (10000, 20000, 25000, 30000):
                self.assertTrue(all(p["p"][0] < cap for p in pg.under(cap)))
            for cap, route in ((20000, "/answers/5g-mobile-under-20000/"), (30000, "/answers/5g-mobile-under-30000/")):
                body = block(page(("/hi" if hi else "") + route), "cwq-brand")
                prices = [int(x.replace(",", "")) for x in re.findall(r"</a> · ₹([\d,]+)", body)]
                self.assertTrue(prices and max(prices) < cap, route)

    def test_sold_out_phones_are_never_offered(self):
        gone = {p["n"] for p in json.loads((PUBLIC / "data/assistant_knowledge.json").read_text("utf-8"))["phones"] if p.get("o")}
        body = block(page("/answers/5g-mobile-under-20000/"), "cwq-brand")
        self.assertFalse(gone & set(re.findall(r">([^<]+)</a>", body)))

    def test_each_section_once_and_every_jump_lands(self):
        for route in [*qs.ROUTES, *qs.ENGLISH, *("/hi" + r for r in qs.ROUTES), *qs.HINDI]:
            markup = page(route)
            self.assertEqual(markup.count('<div class="cwq">'), 1, route)
            for ident in re.findall(r'href="#(cwq-[\w-]+)"', markup):
                self.assertEqual(markup.count(f'id="{ident}"'), 1, f"{route} {ident}")

    def test_ps5_list_is_natively_120_hz(self):
        pg = qs.Page(PUBLIC, False, date.today())
        slow = {r["n"] for r in qs.tv_rows(pg) if qs.num_hz(r["hz"]) < 120}
        self.assertFalse(slow & set(re.findall(r">([^<]+)</a>", block(page("/tvs/"), "cwq-ps5"))))

    def test_stale_prices_leave_no_empty_table(self):
        later = qs.Page(PUBLIC, True, date.today() + timedelta(400))
        for build in {**qs.ROUTES, **qs.HINDI}.values():
            for found in build(later):
                if found:
                    self.assertNotIn("<tbody></tbody>", found[2])

    def test_every_oneplus_on_the_charger_page_has_one(self):
        from python.charger_box_page import collect
        states = {(r["phone"]["b"], r["state"]) for r in collect(PUBLIC)}
        for brand in ("OnePlus", "realme", "Redmi", "vivo", "OPPO"):
            self.assertNotIn((brand, "no"), states)

    def test_the_four_pages_to_lift_answer_first_and_are_linked(self):
        college = "/answers/25000-tak-8gb-ram-mobile-college-use/"
        for prefix in ("", "/hi"):
            markup = page(prefix + college)
            picks = re.findall(r'data-pick="([^"]+)"', markup)
            compared = markup.split('id="answer-compare"', 1)[1].split("</table>", 1)[0]
            self.assertEqual(len(picks), 4)
            self.assertEqual(compared.count('<tr id="'), 4)  # every pick is in the table
            self.assertIn("Nothing Phone (3a)", compared)
            for source in ("/", "/answers/", "/answers/5g-mobile-under-25000/", "/phones/nothing-phone-3a/"):
                self.assertIn(f'href="{prefix}{college}"', page(prefix + source), source)
            for inch in (42, 75):
                self.assertIn(f'href="{prefix}/tvs/{inch}-inch/"', page(prefix + "/tvs/tv-size-calculator/"))
                self.assertIn(f'href="{prefix}/tvs/tv-size-calculator/"', page(f"{prefix}/tvs/{inch}-inch/"))

    def test_college_page_is_one_short_read_with_an_end_date_for_updates(self):
        for prefix in ("", "/hi"):
            markup = page(prefix + "/answers/25000-tak-8gb-ram-mobile-college-use/")
            for gone in ('id="answer-quick"', 'class="amoled-guide"', 'id="cw-front-prices"', 'id="cw-indexed-price-reference"', "₹27,999", "2026-12-23"):
                self.assertNotIn(gone, markup)
            self.assertEqual(markup.count('class="cc-upd"'), 4)
            self.assertNotIn("vivo T4x 5G (44 W)", markup)
            self.assertIn("https://www.vivo.com/in/products/param/t4x-5g", markup)
            self.assertIn("अडैप्टर की वाट क्षमता नहीं लिखी" if prefix else "adapter rating not listed", markup)
            self.assertNotIn("पूरी डिग्री तक चले" if prefix else "Lasts the whole degree", markup)
            self.assertIn("खरीद से छह साल नहीं" if prefix else "not six years from your purchase", markup)
            for year in ("2031", "2029", "2028"):
                self.assertIn(year, block(markup, "answer-compare"))
            self.assertEqual(set(re.findall(r'"dateModified": ?"([\d-]+)"', markup)), {"2026-12-28"})
            self.assertLess(markup.index('id="top-picks"'), markup.index('id="answer-compare"'))
            # One answer under the price heading, the added buyer questions, and each caveat said once.
            self.assertIn("₹4,000", block(markup, "college-timing"))
            self.assertEqual(markup.count("/guides/phone-price-now-or-wait/"), 1)
            asked = re.findall(r"<summary>(.*?)</summary>", block(markup, "cw-asked"))
            self.assertEqual((len(asked), len(set(asked))), (9, 9))
            for gone in ("Prepared with AI assistance", "not a hands-on ranking", "हैंड्स-ऑन रैंकिंग"):
                self.assertNotIn(gone, markup)
            self.assertEqual(markup.count("As an Amazon Associate"), 1)

    def test_buyer_questions_added_on_31_december(self):
        apple = page("/accessories/apple-20w-usb-c-adapter/")
        self.assertIn("Not online", block(apple, "cwq-real"))
        self.assertIn("USB-C to Lightning", block(apple, "cwq-cable"))
        bank = page("/accessories/xiaomi-power-bank-4i-20000-33w/")
        self.assertIn("airindia.com/in/en/travel-information/baggage-guidelines/restricted-baggage.html", bank)
        self.assertIn("not in the overhead bin", bank)
        self.assertIn("5–35 °C", bank)
        self.assertIn("12 V/2.5 A", bank)
        self.assertIn("not measured 4i output", bank)
        self.assertIn("Slow Charger", apple)
        self.assertIn("100–240 V AC", apple)
        self.assertIn("MUVR3HN/A", apple)
        self.assertNotIn("at least 18 W also fast-charges an iPhone", apple)
        self.assertIn("6.9 hours", block(bank, "cwq-4i-qa"))
        typec = block(page("/accessories/"), "cwq-typec")
        self.assertIn("40 W or more", typec)
        self.assertNotIn("iPhone 15 or newer", typec)
        for prefix in ("", "/hi"):
            rooms = re.findall(r"<tr>.*?</tr>", block(page(prefix + "/tvs/tv-size-calculator/"), "cwq-rooms"))
            sizes = [[int(x) for x in re.findall(r"(\d+)″", r)] for r in rooms[1:]]
            self.assertEqual(sizes, sorted(sizes))
            for route, cap in (("/answers/camera-mast-hona-chahiye-20k-tak/", 20000), ("/answers/camera-sabse-acha-under-30k/", 30000)):
                markup = page(prefix + route)
                if 'id="cwq-sony"' in markup:  # goes away when the prices are old
                    self.assertTrue(all(int(x.replace(",", "")) < cap for x in re.findall(r"</a> · ₹([\d,]+)", block(markup, "cwq-sony"))))
            study = block(page(prefix + qs.COLLEGE_PAGE), "from-phone-for-student-under-25000")
            self.assertNotIn("Galaxy F16", study)  # a 4 GB phone among 8 GB picks

    def test_forum_questions_are_answered_in_both_languages(self):
        from python.forum_questions import SETS
        for route, topic in (("/tvs/tv-size-calculator/", "tv"), ("/seo/battery-mah-vs-real-runtime.html", "battery"), ("/guides/charger-in-box/", "charger"), (qs.COLLEGE_PAGE, "college")):
            for n, prefix in enumerate(("", "/hi")):
                markup = page(prefix + route)
                body = block(markup, "cwq-forum")
                self.assertEqual(body.count("<details>"), len(SETS[topic]), prefix + route)
                for question, answer in (pair[n] for pair in SETS[topic]):
                    self.assertEqual(markup.count(f"<summary>{question}</summary>"), 1, question)
                    self.assertLess(len(re.sub(r"<[^>]+>", "", answer).split()), 75, question)  # short enough for a phone screen
                self.assertEqual(bool(re.search("[\u0900-\u097f]", re.sub(r"<[^>]+>", "", body))), bool(prefix), prefix + route)
        english = page("/seo/battery-mah-vs-real-runtime.html")
        self.assertIn("15–21 hours", block(english, "answer-first") if '<section id="answer-first"' in english else english[:english.index("cwq-drain")])


if __name__ == "__main__":
    unittest.main()
