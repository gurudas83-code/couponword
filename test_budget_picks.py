"""Named picks on the budget pages, and the buy-now-or-wait page, say only what is on file."""
import json
import re
import unittest
from datetime import date, timedelta
from pathlib import Path

from python import budget_picks as picks
from python import price_moves_page as moves

PUBLIC = Path(__file__).resolve().parent / "public"
BUILT = (PUBLIC / "guides/phone-price-now-or-wait/index.html").is_file()


def page(route, hi):
    path = PUBLIC / (("hi/" if hi else "") + route.lstrip("/"))
    return (path / "index.html" if route.endswith("/") else path).read_text("utf-8")


class Data(unittest.TestCase):
    def test_under_ten_questions_respect_stock_and_adapter_costs(self):
        from python.search_questions import load
        questions = load()["pages"]["/seo/phones-under-10000.html"]
        faq = {q: (a, link) for q, a, link in questions}
        five_g, comparison = faq["Which 5G phone can I buy under ₹10,000?"]
        self.assertIn("sold out", five_g)
        self.assertTrue(comparison.endswith("#five-g-under-ten"))
        samsung, pack = faq["Which is the best Samsung phone under ₹10,000?"]
        self.assertIn("Notify Me", samsung)
        self.assertIn("adapter", samsung)
        self.assertTrue(pack.endswith("#box-samsung-galaxy-f05"))
        self.assertNotIn("₹2,500", samsung)
        self.assertNotIn("₹12,499", five_g)

    def test_f16_is_a_dated_comparison_outside_the_three_picks(self):
        from unittest.mock import patch
        from python.buyer_tools import guide_phone
        from python.hindi_under_ten import f16_comparison
        name, checked = "Samsung Galaxy F16 5G", date(2026, 12, 31)
        self.assertEqual([n for n, *_ in picks.UNDER_10],
                         ["Samsung Galaxy F05", "Redmi A3x", "Lava Bold N2 Lite"])
        earlier = [12499, "Flipkart", "2026-12-28", "4 GB RAM / 128 GB"]
        phone = dict(n=name, p=earlier)
        updated = guide_phone(phone, checked)
        self.assertEqual(updated["p"][:3], [15999, "Flipkart", str(checked)])
        self.assertEqual(phone["p"][0], 12499)
        for wrong in ([*earlier[:3], "6 GB RAM / 128 GB"], [12499, "Croma", *earlier[2:]],
                      [12499, "Flipkart", "2027-01-01", earlier[3]]):
            self.assertNotIn("guide_listing", guide_phone(dict(n=name, p=wrong), checked))
        for hi in (True, False):
            with patch("scripts.guide_daily.local_phones", return_value={name: ("", "PIN 110001", "MOBH9ASGZWYBDPUD")}):
                text = f16_comparison(hi, checked)
                for token in ("PIN 110001", "₹15,999", "₹16,128", "4/128 GB", "Bling Black", "#box-samsung-galaxy-f16-5g"):
                    self.assertIn(token, text)
                self.assertNotIn("data-pick", text)
            with patch("scripts.guide_daily.local_phones", return_value={name: ("", "PIN 110001", "other")}):
                self.assertNotIn("PIN 110001", f16_comparison(hi, checked))

    def test_over_budget_listing_keeps_the_price_and_fee_separate_from_pin(self):
        from unittest.mock import patch
        from python.hindi_under_ten import quick_table, listing
        name = "Lava Bold N2 Lite"
        checked = date(2027, 1, 1)
        old = picks.seen(picks.PHONES[name])
        observed = (11499, *old[1:4], str(checked), old[5], listing(old[6]))
        with patch("scripts.guide_daily.local_phones", return_value={name: (9299, "PIN 110001", "MOBHNSAGMSGG9AN2")}):
            text = quick_table({name: observed}, {name: "/phones/all/"}, checked)
        self.assertIn("PIN 110001", text)
        self.assertIn("बजट से बाहर", text)
        self.assertIn("₹11,628", text)
        self.assertIn("₹129", text)
        self.assertNotIn("₹9,428", text)

    def test_store_fee_can_take_a_phone_out_of_budget_before_the_adapter(self):
        from unittest.mock import patch
        from python.hindi_under_ten import quick_table, listing
        from python.buyer_tools import manual_listing
        from python.priority_price_front import LAVA
        checked = date(2027, 1, 2)
        name = "Samsung Galaxy F05"
        old = picks.seen(picks.PHONES[name])
        seen = (9999, *old[1:4], str(checked), old[5], listing(old[6]))
        entry = manual_listing(name, seen, checked)
        self.assertEqual((entry["amount"], entry["seller"], entry["fee"], entry["notify"]),
                         (9999, "mmkekin", 49, False))
        with patch("scripts.guide_daily.local_phones", return_value={}):
            text = quick_table({name: seen}, {name: "/phones/all/"}, checked)
        self.assertIn("बजट से बाहर · ₹10,048", text)
        self.assertNotIn("Notify Me", text)
        self.assertNotIn("inside this budget", picks.UNDER_10[0][2][0])
        self.assertNotIn("सबसे कम पैसे", picks.UNDER_10[0][1][1])
        gold = LAVA[2][0]
        series = json.loads((PUBLIC.parent / "data/guide_price_history.json").read_text())["series"]
        row = next(r for r in series if r["id"] == "MOBHNSAGKCHVH7ST")
        self.assertEqual((gold[2], gold[3]), (row["seen"][gold[4]], row["url"]))
        self.assertIn("Kolar Gold", gold[1])
        self.assertNotEqual(gold[3], manual_listing("Lava Bold N2 Lite", today=checked)["url"])

    def test_no_stale_5g_offer(self):
        from unittest.mock import patch
        from python.hindi_under_ten import f16_comparison
        row = dict(item="Samsung Galaxy F16 5G · 4/128 GB · Bling Black", store="Flipkart",
                   id="MOBH9ASGZWYBDPUD", url="https://www.flipkart.com/x?pid=MOBH9ASGZWYBDPUD",
                   seen={"2026-12-31": 15999})
        with patch.object(Path, "read_text", return_value=json.dumps({"series": [row]})), \
                patch("scripts.guide_daily.local_phones", return_value={}):
            self.assertIn("₹15,999", f16_comparison(True, date(2027, 1, 7)))
            self.assertEqual(f16_comparison(True, date(2027, 1, 8)), "")

    def test_every_pick_is_under_its_budget(self):
        for route, (cap, rows, *_rest) in picks.PAGES.items():
            for name, *_ in rows:
                price, _ram, _storage, _colour, seen, _store, url = picks.seen(picks.PHONES[name])
                if rows is picks.UNDER_25 and price >= cap:
                    self.assertEqual(name, "realme P4x")  # Explicitly marked comparison, not a budget pick.
                else:
                    self.assertLess(price, cap, f"{name} on {route}")
                self.assertTrue(url.startswith("https://www."), name)
                self.assertLessEqual(date.fromisoformat(seen), date.today() + timedelta(1))

    def test_college_picks_have_eight_gb(self):
        for name, *_ in picks.COLLEGE:
            self.assertGreaterEqual(picks.seen(picks.PHONES[name])[1], 8, name)

    def test_price_page_compares_known_pairs(self):
        rows = moves.rows()
        self.assertGreaterEqual(len(rows), 10)
        self.assertEqual(len({r["name"] for r in rows}), len(rows))
        for r in rows:
            self.assertTrue(r["launch_url"].startswith("https://") and r["now_url"].startswith("https://"), r["name"])


@unittest.skipUnless(BUILT, "build public/ first")
class Built(unittest.TestCase):
    def test_figures_match_the_recorded_specifications(self):
        phones = {p["n"]: p for p in json.loads((PUBLIC / "data/assistant_knowledge.json").read_text("utf-8"))["phones"]}
        for _cap, rows, *_rest in picks.PAGES.values():
            for name, _role, why, skip in rows:
                spec = phones[name]["s"]
                for text in why + skip:
                    for found in re.findall(r"(\d{4}) mAh", text):
                        self.assertEqual(int(found), int(spec["mah"]), name)
                    for found in re.findall(r"(\d+) W\b", text):
                        self.assertEqual(int(found), int(spec["w"]), name)
                    for found in re.findall(r"IP\d\d", text):
                        self.assertIn(found, spec["ip"], name)
                    for found in re.findall(r"(\d) (?:years of security|साल के security|update years from)", text):
                        self.assertEqual(int(found), spec["sec"], name)
                if "OIS" in why[0]:
                    self.assertEqual(spec["ois"], "YES", name)
                if "AMOLED" in why[0]:
                    self.assertIn("AMOLED", spec["panel"], name)

    def test_picks_come_first_in_both_languages(self):
        for route, (_cap, rows, titles, *_rest) in picks.PAGES.items():
            for hi in (False, True):
                markup = page(route, hi)
                self.assertEqual(re.findall(r'data-pick="([^"]+)"', markup), [r[0] for r in rows], route)
                self.assertEqual(markup.count("<h1"), 1)
                self.assertLessEqual(len(titles[int(hi)]), 65)
                if 'id="cw-front-prices"' in markup:
                    self.assertLess(markup.index('id="top-picks"'), markup.index('id="cw-front-prices"'), route)
                self.assertNotIn('class="answer-rail"', markup)
        self.assertNotIn("₹9,749", page("/seo/phones-under-10000.html", False))

    def test_price_page_is_filled_and_linked(self):
        for hi in (False, True):
            markup = page(moves.ROUTE, hi)
            self.assertNotIn("<!--pm:body-->", markup)
            self.assertEqual(markup.count('scope="row"'), len(moves.rows()))
            self.assertIn(moves.ROUTE, page("/", hi))

    def test_main_hubs_answer_first_from_the_record(self):
        from python import main_pages as hubs
        phones = {p["n"]: p for p in json.loads((PUBLIC / "data/assistant_knowledge.json").read_text("utf-8"))["phones"]}
        rows = [(name, f"{why} {skip}") for _need, name, why, skip in hubs.UNDER_15 + hubs.UNDER_25] + [(name, f"{why} {skip}") for _cap, name, why, skip in hubs.HINDI]
        for name, words in rows:
            spec = phones[name]["s"]
            for found in re.findall(r"([\d,]{4,}) mAh", words):
                self.assertEqual(int(found.replace(",", "")), int(spec["mah"]), name)
            for found in re.findall(r"(\d+) W\b", words):
                self.assertEqual(int(found), int(spec["w"]), name)
            for found in re.findall(r"IP\d\d", words):
                self.assertIn(found, spec["ip"], name)
            for found in re.findall(r"(?:लॉन्च से (\d) साल)", words):
                self.assertEqual(int(found), spec["sec"], name)
            for word, years in (("three", 3), ("four", 4), ("six", 6)):
                if re.search(rf"{word} years of security", words, re.I):
                    self.assertEqual(spec["sec"], years, name)
        for route in ("/phones/", "/phones/all/", "/phones/under-15000/", "/seo/phones-under-20000.html", "/phones/under-25000/", "/tvs/43-inch/", "/tvs/55-inch/"):
            markup = page(route, False)
            self.assertEqual(markup.count("<h1"), 1, route)
            self.assertEqual(markup.count('id="answer-first"'), 1, route)
            title = re.search(r"<title>(.*?)</title>", markup).group(1)
            about = re.search(r'<meta name="description" content="([^"]*)"', markup).group(1)
            self.assertLessEqual(len(title), 65, route)
            self.assertLessEqual(len(about), 165, route)
        self.assertIn('id="budget-picks"', page("/", True))
        twenty = page("/seo/phones-under-20000.html", False)
        self.assertNotIn("Above ₹15k reference", twenty)
        self.assertNotIn("POCO X7 Pro", twenty)

    def test_main_hub_prices_stay_inside_their_budget(self):
        for route, cap in (("/phones/under-15000/", 15000), ("/phones/under-25000/", 25000), ("/seo/phones-under-20000.html", 20000)):
            for block in re.findall(r'<section id="(?:answer-first|cwq-need|cwq-brand)">.*?</section>', page(route, False), re.S):
                for price in re.findall(r"</a> · ₹([\d,]+)", block):
                    self.assertLess(int(price.replace(",", "")), cap, route)

    def test_hindi_under_ten_compares_first_and_is_honest_about_5g(self):
        from python import hindi_under_ten as ten
        markup = page("/seo/phones-under-10000.html", True)
        quick = markup.split('id="budget-band"', 1)[1].split("</section>", 1)[0]
        self.assertLess(markup.index('id="budget-band"'), markup.index("data-pick="))
        for name, *_ in picks.UNDER_10:
            self.assertIn(name, quick)
        self.assertEqual(markup.count("Kolar Gold"), 0)  # the leftover one-card list
        phones = {p["n"]: p for p in json.loads((PUBLIC / "data/assistant_knowledge.json").read_text("utf-8"))["phones"]}
        for name, _url, (price, *_), _facts in ten.NEAR:
            self.assertGreaterEqual(price, 10000, name)
        for name, key, *_ in ten.GONE:
            self.assertNotIn("p", phones[name], f"{name} has a current price again; move it out of the sold-out rows")
        for heading in ("क्या ₹10,000 से कम में 5G फ़ोन मिलता है?", "फ़ोन अभी लें या सेल का इंतज़ार करें?"):
            self.assertEqual(markup.count(heading), 1)
        self.assertLessEqual(len(re.search(r'<meta name="description" content="([^"]*)"', markup).group(1)), 165)

    def test_under_25k_5g_page_compares_its_own_picks(self):
        from python import under_25k_5g as five
        phones = {p["n"]: p for p in json.loads((PUBLIC / "data/assistant_knowledge.json").read_text("utf-8"))["phones"]}
        names = [row[0] for row in picks.UNDER_25]
        self.assertEqual(set(names), set(five.FACTS))
        self.assertEqual(set(names), set(five.BANDS))
        for name, (_role, facts, _charger) in five.FACTS.items():
            for text in facts:
                for found in re.findall(r"([\d,]{5,}) mAh", text):
                    self.assertEqual(int(found.replace(",", "")), int(phones[name]["s"]["mah"]), name)
                for found in re.findall(r"IP\d\d", text):
                    self.assertIn(found, phones[name]["s"]["ip"], name)
        for hi in (False, True):
            markup = page("/answers/5g-mobile-under-25000/", hi)
            for ident in ("picks-compared", "picks-bands", "picks-specs", "buy-or-wait", "more-research", "answer-requirements", "cw-asked"):
                self.assertEqual(markup.count(f'id="{ident}"'), 1, ident)
            self.assertLess(markup.index('id="picks-compared"'), markup.index("data-pick="))
            self.assertIn('data-pick="realme P4x" data-over-budget="true"', markup)
            self.assertIn("बजट से बाहर" if hi else "Over budget", markup)
            self.assertIn("₹26,999", markup)
            folded = markup.split('id="more-research"', 1)[1].split('id="cw-asked"', 1)[0]
            self.assertIn('id="answer-requirements"', folded)
            for gone in ("operator-band-check", "answer-compare", "cw-indexed-k14x-launch", "Full sourced specs", "Prepared with AI assistance"):
                self.assertNotIn(gone, markup)
            self.assertEqual(re.findall(r'data-pick-spec="([^"]+)"', markup), names)
            for block in re.findall(r'<section id="cwq-(?:need|brand)">.*?</section>', markup, re.S):
                for price in re.findall(r"</a> · ₹([\d,]+)", block):
                    self.assertTrue(18000 <= int(price.replace(",", "")) < 25000, price)
            self.assertNotIn("<details open", folded)

    def test_hubs_answer_searched_questions_and_take_new_ones(self):
        from python import hub_questions as hubs
        for route in [*hubs.PLACES, "/hi/"]:
            markup = page(route.removeprefix("/hi") or "/", route.startswith("/hi"))
            self.assertEqual(markup.count('id="hub-questions"'), 1, route)
            block = markup.split('id="hub-questions"', 1)[1].split("</section>", 1)[0]
            asked = re.findall(r"<summary>(.*?)</summary>", block)
            self.assertGreaterEqual(len(asked), 7, route)
            self.assertEqual(len(asked), len(set(asked)), route)
            self.assertTrue(all(q.endswith("?") for q in asked), route)
            self.assertNotRegex(block, r"<p>\s*</p>|>None<|\bnan\b")
            self.assertIn("/#cwAssistant?ask=", block)
            for link in re.findall(r'href="(/[^"#?]*)', block):
                target = PUBLIC / link.strip("/")
                self.assertTrue((target / "index.html").is_file() or target.is_file(), f"{route} -> {link}")
        for route, cap in (("/phones/under-15000/", 15000), ("/seo/phones-under-20000.html", 20000), ("/phones/under-25000/", 25000)):
            block = page(route, False).split('id="hub-questions"', 1)[1].split("</section>", 1)[0]
            for answer in re.findall(r"</summary><p>(.*?)</p>", block):
                inside = answer.split("The cheapest")[0]
                for price in re.findall(r"</a> · ₹([\d,]+)", inside):
                    self.assertLess(int(price.replace(",", "")), cap, route)
        script = (PUBLIC / "assets/cw-research-assistant.js").read_text("utf-8")
        self.assertIn("askFromLink", script)


if __name__ == "__main__":
    unittest.main()
