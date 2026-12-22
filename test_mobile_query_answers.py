"""Publication guardrails: evidence, exact constraints, deduplication and SEO."""
import copy
import json
import re
import unittest
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit
from xml.etree import ElementTree as ET

from python.mobile_query_answers import historical_groups, load_groups, candidates, parsed_group, description, maker_url, brand_key, model_card, research_search_page
from python.answer_editorial import metric_value

ROOT=Path(__file__).resolve().parent
PUBLIC=ROOT/'public'
SITE='https://coupon-world.in'

class Page(HTMLParser):
    def __init__(self,text):
        super().__init__();self.tags=[];self.feed(text)
    def handle_starttag(self,tag,attrs):self.tags.append((tag,dict(attrs)))

class AnswersTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalogue=json.loads((PUBLIC/'data/mobile_research_catalogue.json').read_text(encoding='utf-8'))
        cls.cards=cls.catalogue['model_cards']
        cls.groups=load_groups()
        cls.report={'answers':[dict(query_ids=g['query_ids']) for g in cls.groups]}
        cls.sitemap={e.text for e in ET.parse(PUBLIC/'sitemap.xml').getroot().iter() if e.tag.endswith('}loc')}

    def test_english_under20k_battery_camera_tradeoffs_and_archive(self):
        route = "answers/phone-under-20k-camera-achha-but-battery-more-important/index.html"
        page = (PUBLIC / route).read_text(encoding="utf-8")
        section = page.split('id="answer-compare"', 1)[1].split("</section>", 1)[0]
        picks, archive = section.split('id="battery-camera-more"', 1)
        self.assertEqual(picks.count('<th scope="row">'), 3)
        self.assertIn("vivo T4x 5G", picks)
        self.assertIn("7,000 mAh · 15 W", picks)
        self.assertIn("rear 4K/30 fps", picks)
        self.assertIn("EIS at 1080p/60 fps", picks)
        self.assertNotIn("Highest-resolution main camera", page)
        self.assertIn('<td>6000 mAh</td><td>No</td><td>50 MP</td>', archive)
        self.assertNotIn("Not confirmed", archive)
        self.assertIn("Where we checked OIS", archive)
        prices = page.split('id="cw-front-prices"', 1)[1].split("</section>", 1)[0]
        for amount in ("₹18,999", "₹15,370", "₹16,999"):
            self.assertIn(amount, prices)
        self.assertNotRegex(prices, r"[\u0900-\u097F]")
        self.assertNotRegex(archive, r"[\u0900-\u097F]")
        names = re.findall(r'<th scope="row"><a[^>]*>([^<]+)</a></th>', archive)
        self.assertEqual(len(names), len(set(names)))
        self.assertGreater(len(names), 15)
        self.assertNotIn("more phones also match", archive)

    def test_english_under20k_charging_separates_modes_and_box(self):
        path = "answers/fast-charging-phone-under-20000/index.html"
        page = (PUBLIC / path).read_text(encoding="utf-8")
        section = page.split('id="answer-compare"', 1)[1].split("</section>", 1)[0]
        self.assertEqual(section.count("<table "), 2)
        picks, archive = section.split('id="charging-more"', 1)
        self.assertEqual(picks.count('<th scope="row">'), 3)
        self.assertIn("45 W adapter and USB-C cable listed", picks)
        self.assertEqual(picks.count("adapter rating not stated"), 2)
        self.assertEqual(picks.count("33 W PPS; 13.5 W USB-PD"), 2)
        self.assertGreater(archive.count('<th scope="row">'), 15)
        self.assertNotIn("more phones also match", archive)
        self.assertNotIn("Fastest wired charging:", page)
        self.assertNotIn("the difference is small for most people", page)
        self.assertNotIn("data-charging-20k", (PUBLIC / "hi" / path).read_text(encoding="utf-8"))

    def test_hindi_samsung_under_30000_explains_exact_series_without_reordering(self):
        slug = "samsung-only-phone-under-30000"
        page = (PUBLIC / f"hi/answers/{slug}/index.html").read_text()
        method = page.split('<section id="answer-method">', 1)[1].split("</section>", 1)[0]
        for token in ("M17 या M17e?", "FHD+ Super AMOLED", "HD+ LCD", "चार साल",
                      "/hi/phones/samsung-galaxy-m17-5g/", "/hi/phones/samsung-galaxy-m17e-5g/"):
            self.assertIn(token, method)
        table = page.split('id="answer-compare"', 1)[1].split("</table>", 1)[0]
        for token in ('/hi/phones/samsung-galaxy-f16-5g/',
                      '/hi/phones/samsung-galaxy-f06-5g/'):
            self.assertIn(token, table)
        self.assertIn("₹37,999: इस बजट से ऊपर", table)
        self.assertNotIn('mobileResearchSearch', table)
        self.assertIn('/phones/samsung-galaxy-a06-5g/', page)
        self.assertNotIn("M17 या M17e?", (PUBLIC / f"answers/{slug}/index.html").read_text())


    def test_phone_above_budget_never_leads_a_budget_answer(self):
        for prefix in ("", "hi/"):
            for slug in ("samsung-only-phone-under-30000", "samsung-ya-oneplus-phone-under-30000",
                         "120hz-amoled-phone-under-30000"):
                page = (PUBLIC / f"{prefix}answers/{slug}/index.html").read_text(encoding="utf-8")
                lead = page.split('class="quick-answer"', 1)[1].split("</section>", 1)[0]
                description = re.search(r'name="description" content="([^"]+)"', page)[1]
                for phone in ("Galaxy A36", "Galaxy F70 Pro"):
                    self.assertNotIn(phone, lead, prefix + slug)
                    self.assertNotIn(phone, description, prefix + slug)

    def test_hindi_parents_battery_guide_has_one_practical_setup_check(self):
        slug = "simple-phone-with-good-battery-for-parents"
        hi = (PUBLIC / "hi" / "answers" / slug / "index.html").read_text(encoding="utf-8")
        en = (PUBLIC / "answers" / slug / "index.html").read_text(encoding="utf-8")
        self.assertEqual(hi.count('id="answer-method"'), 1)
        self.assertIn('href="#answer-method">तीन छोटी जाँचें देखें', hi)
        self.assertIn("पुष्टि बाकी</td>", hi)
        self.assertIn("दर्ज बैटरी क्षमता के क्रम में पहले 15 रिकॉर्ड", hi)

        compare = hi.split('id="answer-compare"', 1)[1].split('</section>', 1)[0]
        paths = re.findall(r'<th scope="row"><a href="([^"]+)">', compare)
        self.assertEqual(len(paths), 15)
        for destination in paths:
            url = urlsplit(destination)
            self.assertTrue(url.path.startswith(("/hi/phones/", "/phones/")), destination)
            spec_page = (PUBLIC / url.path.lstrip("/") / "index.html").read_text(encoding="utf-8")
            if url.fragment:
                self.assertIn(f'id="{url.fragment}"', spec_page)
        method = hi.split('id="answer-method"', 1)[1].split('</section>', 1)[0]
        self.assertEqual(method.count("<li>"), 3)
        self.assertIn("support.google.com/accessibility/answer/11183305", method)
        self.assertIn("support.google.com/contacts/answer/7280886", method)
        self.assertIn("support.google.com/android/answer/9319337", method)
        self.assertIn("/hi/answers/long-software-updates-phone-under-18000-parents-ke-liye/", method)
        self.assertNotIn("9319337", en)
        self.assertIn('rel="canonical" href="' + SITE + "/hi/answers/" + slug + '/"', hi)

    def test_hindi_camera_30k_has_same_light_photo_check_and_exact_links(self):
        slug = "answers/camera-sabse-acha-under-30k/index.html"
        hi, en = ((PUBLIC / prefix / slug).read_text(encoding="utf-8") for prefix in ("hi", ""))
        self.assertEqual(hi.count('id="answer-method"'), 1)
        self.assertIn('href="#answer-method">कम रोशनी में दो फ़ोटो', hi)
        self.assertNotIn("ART174642", en)
        method = hi.split('id="answer-method"', 1)[1].split("</section>", 1)[0]
        self.assertEqual(method.count("<li>"), 2)
        for phrase in ("1×", "रोशनी और दूरी एक जैसी", "स्थिर चीज़", "चलता हुआ व्यक्ति", "ART174642", "9708795"):
            self.assertIn(phrase, method)
        table = hi.split('id="answer-compare"', 1)[1].split("</section>", 1)[0]
        paths = re.findall(r'<th scope="row"><a href="([^"]+)">', table)
        self.assertEqual(len(paths), 15)
        self.assertIn("पुष्टि बाकी</td>", table)
        self.assertNotIn("–</td>", table)
        for dest in paths:
            url = urlsplit(dest)
            self.assertTrue(url.path.startswith(("/hi/phones/", "/phones/")), dest)
            page = (PUBLIC / url.path.lstrip("/") / "index.html")
            self.assertTrue(page.is_file(), dest)
            if url.fragment:
                self.assertIn(f'id="{url.fragment}"', page.read_text(encoding="utf-8"))

    def test_hindi_battery_first_has_picks_filled_specs_and_direct_links(self):
        slug = "answers/phone-under-20k-camera-achha-but-battery-more-important/index.html"
        hi, en = ((PUBLIC / prefix / slug).read_text(encoding="utf-8") for prefix in ("hi", ""))
        self.assertEqual(hi.count('id="answer-method"'), 1)
        self.assertIn('href="#answer-method">दुकान पर ऐसे जाँचें', hi)
        self.assertNotIn("दुकान पर ऐसे जाँचें", en)
        method = hi.split('id="answer-method"', 1)[1].split("</section>", 1)[0]
        self.assertIn("सामान्य 1× कैमरे", method)
        section = hi.split('id="answer-compare"', 1)[1].split("</section>", 1)[0]
        picks, archive = section.split('id="battery-camera-more"', 1)
        self.assertEqual(picks.count('<th scope="row">'), 3)
        for phrase in ("7,000 mAh · 15 W", "6,500 mAh · 44 W", "6,000 mAh · 45 W",
                       "realme-narzo-100-lite-5g/specs", "products/param/t4x-5g", "realme-p3-5g/specs"):
            self.assertIn(phrase, picks)
        paths = re.findall(r'<th scope="row"><a href="([^"]+)">', archive)
        self.assertGreater(len(paths), 15)
        self.assertNotIn("–</td>", archive)
        self.assertIn("OIS कहाँ से जाँचा", archive)
        self.assertNotIn("जानकारी नहीं मिली", archive)
        for battery, ois, camera in re.findall(r"<td>([^<]*)</td><td>([^<]*)</td><td>([^<]*)</td>", archive):
            self.assertEqual(ois, "नहीं")
            self.assertRegex(battery, r"^\d+ mAh$")
            self.assertRegex(camera, r"^\d+ MP$")
        prices = hi.split('id="cw-front-prices"', 1)[1].split("</section>", 1)[0]
        for amount in ("₹18,999", "₹15,370", "₹16,999"):
            self.assertIn(amount, prices)
        for dest in paths:
            url = urlsplit(dest)
            self.assertTrue(url.path.startswith(("/hi/phones/", "/phones/")), dest)
            page = (PUBLIC / url.path.lstrip("/") / "index.html")
            self.assertTrue(page.is_file(), dest)
            if url.fragment:
                self.assertIn(f'id="{url.fragment}"', page.read_text(encoding="utf-8"))

    def test_hindi_camera_40k_adds_zoom_decision_without_an_english_change(self):
        slug = "answers/best-camera-phone-under-40000/index.html"
        hi, en = ((PUBLIC / prefix / slug).read_text(encoding="utf-8") for prefix in ("hi", ""))
        self.assertEqual(hi.count('id="answer-method"'), 1)
        self.assertIn('href="#answer-method">ज़ूम या चौड़ा फ़्रेम: कैसे चुनें?', hi)
        method = hi.split('id="answer-method"', 1)[1].split("</section>", 1)[0]
        for phrase in ("2× ऑप्टिकल ज़ूम", "8 MP अल्ट्रावाइड", "हमारे कैमरा टेस्ट का नतीजा नहीं",
                       "https://in.nothing.tech/products/phone-3a"):
            self.assertIn(phrase, method)
        self.assertNotIn("ज़ूम या चौड़ा फ़्रेम", en)
        table = hi.split('id="answer-compare"', 1)[1].split("</section>", 1)[0]
        paths = re.findall(r'<th scope="row"><a href="([^"]+)">', table)
        self.assertEqual(len(paths), 15)
        self.assertNotIn("–</td>", table)
        self.assertIn("पुष्टि बाकी</td>", table)
        for dest in paths:
            url = urlsplit(dest)
            self.assertTrue(url.path.startswith(("/hi/phones/", "/phones/")), dest)
            page = PUBLIC / url.path.lstrip("/") / "index.html"
            self.assertTrue(page.is_file(), dest)
            if url.fragment:
                self.assertIn(f'id="{url.fragment}"', page.read_text(encoding="utf-8"))

    def test_english_camera_40k_adds_verified_ois_and_zoom_tradeoffs(self):
        page = (PUBLIC / "answers/best-camera-phone-under-40000/index.html").read_text(encoding="utf-8")
        self.assertEqual(page.count('id="answer-method"'), 1)
        self.assertIn("separate 2× optical", page)
        self.assertIn("3× in-sensor zoom", page)
        self.assertIn('id="camera-more"', page)
        table = page.split('id="answer-compare"', 1)[1].split("</section>", 1)[0]
        self.assertNotIn("–</td>", table)
        for model in ("Redmi Note 15 5G", "Google Pixel 7a", "OnePlus 12R", "Lava Agni 4"):
            row = next(row for row in table.split("</tr>") if model in row)
            self.assertIn(">Yes</td>", row, model)
        result = re.search(r"(\d+) distinct models .*?; (\d+) have", table)
        self.assertEqual(int(result[1]), table.count('<th scope="row">'))
        self.assertEqual(int(result[2]), table.count(">Yes</td>"))

    def test_hindi_battery_20k_uses_full_checkout_cost(self):
        path = "answers/6000mah-battery-phone-under-20000/index.html"
        hi, en = ((PUBLIC / prefix / path).read_text(encoding="utf-8") for prefix in ("hi", ""))
        self.assertEqual(hi.count('id="answer-method"'), 1)
        self.assertIn('href="#answer-method">चार्जर जोड़कर बजट मिलाएँ', hi)
        method = hi.split('id="answer-method"', 1)[1].split("</section>", 1)[0]
        for phrase in ("डिलीवरी पहले से जुड़ी है तो दोबारा न जोड़ें", "₹19,500", "₹600", "₹20,100",
                       "₹19,900", "₹200 सस्ता", "ये किसी फ़ोन के ऑफ़र नहीं", "realme.com/in/realme-p3-5g/specs"):
            self.assertIn(phrase, method)
        self.assertNotIn("₹20,100", en)
        table = hi.split('id="answer-compare"', 1)[1].split("</section>", 1)[0]
        paths = re.findall(r'<th scope="row"><a href="([^"]+)">', table)
        self.assertEqual(len(paths), 9)
        self.assertNotIn("सबसे तेज़ वायर्ड चार्जिंग", table)
        self.assertIn("पुष्टि बाकी", table)
        for dest in paths:
            url = urlsplit(dest)
            self.assertTrue(url.path.startswith(("/hi/phones/", "/phones/")), dest)
            page = PUBLIC / url.path.lstrip("/") / "index.html"
            self.assertTrue(page.is_file(), dest)
            if url.fragment:
                self.assertIn(f'id="{url.fragment}"', page.read_text(encoding="utf-8"))

    def test_english_battery_capacity_guides_separate_runtime_and_ratings(self):
        fixtures = (
            ("6000mah-battery-phone-under-20000", "OnePlus N6 Lite (4G)", "OPPO K14x 5G", "realme P3 5G"),
            ("7000mah-battery-phone-under-30000", "both list 8,000 mAh", "iQOO Z11x", "80 W SUPERVOOC"),
        )
        for slug, quick_wording, first, second in fixtures:
            with self.subTest(slug=slug):
                page = (PUBLIC / f"answers/{slug}/index.html").read_text(encoding="utf-8")
                quick = page.split('id="answer-quick"', 1)[1].split("</section>", 1)[0]
                table = page.split('id="answer-compare"', 1)[1].split("</section>", 1)[0]
                method = page.split('id="answer-method"', 1)[1].split("</section>", 1)[0]
                self.assertIn(quick_wording, quick)
                self.assertIn("not measured refill times", table)
                self.assertEqual(table.count('<th scope="row">'), 9)
                self.assertIn(first, method)
                self.assertIn(second, method)
                self.assertIn("20–80%", method)
                self.assertNotIn("Stretching to ", page)
                self.assertNotIn("Galaxy F70 Pro", page)
                self.assertNotIn("Fastest wired charging", table)

    def test_hindi_battery_30k_compares_pocket_fit_and_links_exact_models(self):
        path = "answers/7000mah-battery-phone-under-30000/index.html"
        hi, en = ((PUBLIC / prefix / path).read_text(encoding="utf-8") for prefix in ("hi", ""))
        self.assertEqual(hi.count('id="answer-method"'), 1)
        self.assertIn('href="#answer-method">जेब में रखने की छोटी जाँच', hi)
        method = hi.split('id="answer-method"', 1)[1].split("</section>", 1)[0]
        for phrase in ("208 ग्राम", "224 ग्राम", "8.39 mm", "8.8 mm", "16 ग्राम",
                       "realme.com/in/realme-p4x-5g/specs", "realme.com/in/realme-narzo-100x-5g/specs"):
            self.assertIn(phrase, method)
        self.assertNotIn("224 ग्राम", en)
        table = hi.split('id="answer-compare"', 1)[1].split("</section>", 1)[0]
        paths = re.findall(r'<th scope="row"><a href="([^"]+)">', table)
        self.assertEqual(len(paths), 9)
        self.assertIn("/hi/phones/model-specs/realme-narzo-100x-5g-midnight/", paths)
        self.assertIn("/hi/phones/model-specs/realme-narzo-100-lite-5g-frost/", paths)
        for dest in paths:
            url = urlsplit(dest)
            self.assertTrue(url.path.startswith(("/hi/phones/", "/phones/")), dest)
            page = PUBLIC / url.path.lstrip("/") / "index.html"
            self.assertTrue(page.is_file(), dest)
            if url.fragment:
                self.assertIn(f'id="{url.fragment}"', page.read_text(encoding="utf-8"))

    def test_english_25k_charging_labels_dated_prices_and_rated_watts(self):
        page = (PUBLIC / "answers/fast-charging-phone-under-25000/index.html").read_text(encoding="utf-8")
        answer = page.split('id="answer-quick"', 1)[1].split("</section>", 1)[0]
        self.assertIn("13 December 2026 Flipkart check", answer)
        self.assertIn("current delivered price", answer)
        compare = page.split('id="answer-compare"', 1)[1].split("</section>", 1)[0]
        self.assertIn("Maker-rated wired charging", compare)
        self.assertIn("output rating, not a measurement", compare)
        self.assertIn("similar temperatures", compare)
        self.assertIn("Older specification records, not a price shortlist", compare)

    def test_hindi_25k_charging_checks_existing_charger_and_links_exact_records(self):
        path = "answers/fast-charging-phone-under-25000/index.html"
        hi, en = ((PUBLIC / prefix / path).read_text(encoding="utf-8") for prefix in ("hi", ""))
        self.assertIn('href="#answer-method">घर का चार्जर चलेगा? पहले ये देखें', hi)
        self.assertNotIn("निर्माता स्रोत</a> ·", en)
        method = hi.split('id="answer-method"', 1)[1].split("</section>", 1)[0]
        for phrase in ("KA-528013", "USB PD संगतता", "realme-p3-pro/specs", "80 W अडैप्टर", "स्पीड नहीं मापी"):
            self.assertIn(phrase, method)
        table = hi.split('id="answer-compare"', 1)[1].split("</section>", 1)[0]
        paths = re.findall(r'<th scope="row"><a href="([^"]+)">', table)
        cards = re.findall(r'<article class="answer-model"><h3><a href="([^"]+)">', hi)
        self.assertEqual(len(paths), 18)
        self.assertEqual(len(cards), 6)
        self.assertIn("/hi/phones/under-25000/#u25-p3pro", paths)
        for path in paths + cards:
            target = urlsplit(path)
            self.assertTrue(target.path.startswith(("/hi/phones/", "/phones/")), path)
            page = PUBLIC / target.path.lstrip("/") / "index.html"
            self.assertTrue(page.is_file(), path)
            if target.fragment:
                self.assertIn(f'id="{target.fragment}"', page.read_text(encoding="utf-8"))

    def test_english_ip_guides_distinguish_immersion_and_jet_tests(self):
        for slug, phrase in (("paani-se-bachne-wala-phone-under-30000", "Splashes or immersion?"),
                             ("ip68-phone-under-50000", "Compare the immersion limits")):
            with self.subTest(slug=slug):
                en = (PUBLIC / "answers" / slug / "index.html").read_text(encoding="utf-8")
                self.assertIn(phrase, en)
                self.assertIn("an IP69 label alone", en)
                self.assertIn("not establish IP68", en)
                self.assertIn("a wet port", en)
                self.assertIn("iec.ch/taxonomy/term/914", en)
                self.assertNotIn("toilet", en)
                self.assertNotIn("Rinse and dry", en)

    def test_english_5000mah_distinguishes_models_from_dated_variant_records(self):
        en = (PUBLIC / "answers/5000mah-battery-phone-under-20000/index.html").read_text(encoding="utf-8")
        quick = en.split('id="answer-quick"', 1)[1].split("</section>", 1)[0]
        table = en.split('id="battery-compare"', 1)[1].split("</section>", 1)[0]
        method = en.split('id="answer-method"', 1)[1].split("</section>", 1)[0]
        records = en.split('id="battery-models"', 1)[1].split('id="answer-checks"', 1)[0]
        self.assertIn("14 models across 15 dated variant records", quick)
        self.assertEqual(table.count('<th scope="row">'), 14)
        self.assertEqual(records.count('<article class="answer-model">'), 15)
        self.assertIn("same clip, brightness and network", method)
        self.assertIn("in.nothing.tech/products/cmf-phone-1", method)
        self.assertIn("sm-a066bzadins", method)
        self.assertNotIn("Fastest wired charging", table)
        self.assertNotIn("that fact does not establish an AMOLED screen", en)

    def test_hindi_5000mah_guide_compares_equal_capacity_and_links_models(self):
        path = "answers/5000mah-battery-phone-under-20000/index.html"
        hi, en = ((PUBLIC / prefix / path).read_text(encoding="utf-8") for prefix in ("hi", ""))
        self.assertIn('href="#answer-method">दो 5,000 mAh फ़ोन कैसे मिलाएँ?', hi)
        self.assertNotIn("Dimensity 7300 है;", en)
        method = hi.split('id="answer-method"', 1)[1].split("</section>", 1)[0]
        for phrase in ("120 Hz AMOLED", "90 Hz LCD", "Dimensity 7300", "Dimensity 6300",
                       "रनटाइम नहीं मापा", "in.nothing.tech/products/cmf-phone-1", "sm-a066bzadins"):
            self.assertIn(phrase, method)
        table = hi.split('id="battery-compare"', 1)[1].split("</section>", 1)[0]
        cards = hi.split('id="battery-models"', 1)[1].split('id="answer-checks"', 1)[0]
        table_links = re.findall(r'<th scope="row"><a href="([^"]+)">', table)
        card_links = re.findall(r'<article class="answer-model"><h3><a href="([^"]+)">', cards)
        self.assertEqual(len(set(table_links)), 14)
        self.assertEqual(len(set(card_links)), 14)  # both Galaxy A06 5G cards lead to its one page
        for dest in table_links + card_links:
            path = urlsplit(dest)
            self.assertTrue(path.path.startswith(("/hi/phones/", "/phones/")), dest)
            target = PUBLIC / path.path.lstrip("/") / "index.html"
            self.assertTrue(target.is_file(), dest)
            if path.fragment:
                self.assertIn(f'id="{path.fragment}"', target.read_text(encoding="utf-8"))
        self.assertNotRegex(table, r'>(—|–|-)</td>')

    def test_hindi_charging_30k_compares_the_same_topup_window(self):
        from urllib.parse import urlsplit
        path = "answers/fast-charging-phone-under-30000/index.html"
        hi, en = ((PUBLIC / prefix / path).read_text(encoding="utf-8") for prefix in ("hi", ""))
        self.assertEqual(hi.count('id="answer-method"'), 1)
        self.assertIn('href="#answer-method">एक जैसे 20% से 80%', hi)
        method = hi.split('id="answer-method"', 1)[1].split("</section>", 1)[0]
        for value in ("15 मिनट का ब्रेक", "20% से 80%", "कमरे का तापमान", "KA-528016", "ग्लोबल POCO X7 Pro",
                      "6,550 mAh", "7,000 mAh", "हमने चार्जिंग समय नहीं मापा"):
            self.assertIn(value, method)
        self.assertNotIn("KA-528016", en)
        table = hi.split('id="charging-compare"', 1)[1].split("</section>", 1)[0]
        self.assertNotIn("सबसे तेज़ वायर्ड चार्जिंग", table)
        self.assertNotIn("mobileResearchSearch", table)
        self.assertNotRegex(table, r'>(—|–|-)</td>')
        paths = re.findall(r'<th scope="row"><a href="([^"]+)">', table)
        self.assertGreaterEqual(len(set(paths)), 30)
        for dest in paths:
            target = urlsplit(dest)
            self.assertTrue(target.path.startswith(("/hi/phones/", "/phones/")), dest)
            local = PUBLIC / target.path.lstrip("/") / "index.html"
            self.assertTrue(local.is_file(), dest)
            if target.fragment:
                self.assertIn(f'id="{target.fragment}"', local.read_text(encoding="utf-8"))

    def test_hindi_ois_30k_has_walking_video_check_and_direct_spec_links(self):
        path = "answers/ois-camera-phone-under-30000/index.html"
        hi, en = ((PUBLIC / prefix / path).read_text(encoding="utf-8") for prefix in ("hi", ""))
        self.assertEqual(hi.count('id="answer-method"'), 1)
        self.assertIn('href="#answer-method">चलते हुए वीडियो की छोटी जाँच देखें', hi)
        method = hi.split('id="answer-method"', 1)[1].split("</section>", 1)[0]
        for phrase in ("15 सेकंड", "पिछला 1× कैमरा", "4K/30 FPS", "फ़्रेम कुछ कट सकता है",
                       "reno12/specs/", "sm-a366ezkjins/", "रिकॉर्डिंग नहीं मापी"):
            self.assertIn(phrase, method)
        self.assertNotIn("15 सेकंड", en)
        table = hi.split('id="answer-compare"', 1)[1].split("</section>", 1)[0]
        paths = re.findall(r'<th scope="row"><a href="([^"]+)">', table)
        self.assertEqual(len(set(paths)), 6)
        self.assertIn("/hi/phones/model-specs/oppo-reno12/", paths)
        for dest in paths:
            self.assertTrue(dest.startswith("/hi/phones/"), dest)
            self.assertTrue((PUBLIC / dest.lstrip("/") / "index.html").is_file(), dest)
            self.assertIn(f'<h3><a href="{dest}">', hi)
        self.assertNotIn("कम रोशनी और चलती चीज़ों के लिए आमतौर पर हाँ", hi)

    def test_hindi_battery_50k_checks_service_without_implying_stock(self):
        slug = "answers/best-battery-phone-under-50000/index.html"
        hi, en = ((PUBLIC / prefix / slug).read_text(encoding="utf-8") for prefix in ("hi", ""))
        self.assertEqual(hi.count('id="answer-method"'), 1)
        self.assertIn('href="#answer-method">सर्विस सेंटर से क्या पूछें?', hi)
        method = hi.split('id="answer-method"', 1)[1].split("</section>", 1)[0]
        for phrase in ("vivo.com/in/support/accessory", "realme.com/in/support/spare-parts-price",
                       "लगाने का शुल्क", "टैक्स", "भविष्य की उपलब्धता पक्की होना नहीं"):
            self.assertIn(phrase, method)
        self.assertNotIn("spare-parts-price", en)
        table = hi.split('id="answer-compare"', 1)[1].split("</section>", 1)[0]
        self.assertNotIn("सबसे तेज़ वायर्ड चार्जिंग", table)
        paths = re.findall(r'<th scope="row"><a href="([^"]+)">', table)
        self.assertEqual(len(paths), 15)
        self.assertIn("/hi/phones/all/#realme-narzo-100x-5g-midnight", paths)
        self.assertIn("9020 mAh", table)
        for dest in paths:
            url = urlsplit(dest)
            self.assertTrue(url.path.startswith(("/hi/phones/", "/phones/")), dest)
            page = PUBLIC / url.path.lstrip("/") / "index.html"
            self.assertTrue(page.is_file(), dest)
            if url.fragment:
                self.assertIn(f'id="{url.fragment}"', page.read_text(encoding="utf-8"))

    def test_hindi_battery_35k_uses_workload_and_preserves_exact_records(self):
        slug = "answers/best-battery-phone-under-35000/index.html"
        hi, en = ((PUBLIC / prefix / slug).read_text(encoding="utf-8") for prefix in ("hi", ""))
        self.assertEqual(hi.count('id="answer-method"'), 1)
        self.assertIn('href="#answer-method">अपने काम के हिसाब से बैटरी जाँचें', hi)
        method = hi.split('id="answer-method"', 1)[1].split("</section>", 1)[0]
        for phrase in ("स्क्रीन चमक", "उसी लैपटॉप", "स्क्रीन बंद", "शुरुआती चार्ज",
                       "छोटी जाँच से पूरे दिन के घंटे न निकालें", "answer/6090612"):
            self.assertIn(phrase, method)
        self.assertNotIn("अपने दिन का सबसे भारी काम", en)
        table = hi.split('id="answer-compare"', 1)[1].split("</section>", 1)[0]
        self.assertNotIn("सबसे तेज़ वायर्ड चार्जिंग", table)
        paths = re.findall(r'<th scope="row"><a href="([^"]+)">', table)
        self.assertEqual(len(paths), 15)
        self.assertIn("/hi/phones/all/#realme-narzo-100x-5g-midnight", paths)
        self.assertIn("8000 mAh", table)
        for dest in paths:
            url = urlsplit(dest)
            self.assertTrue(url.path.startswith(("/hi/phones/", "/phones/")), dest)
            page = PUBLIC / url.path.lstrip("/") / "index.html"
            self.assertTrue(page.is_file(), dest)
            if url.fragment:
                self.assertIn(f'id="{url.fragment}"', page.read_text(encoding="utf-8"))

    def test_all_historical_wordings_and_benchmarks_accounted_for(self):
        old=historical_groups()
        ids=[q for g in old for q in g['query_ids']]
        self.assertEqual(len(ids),1000);self.assertEqual(len(set(ids)),1000)
        covered={q for a in self.report['answers'] for q in a['query_ids']}
        self.assertTrue(set(ids)<=covered)
        for p in json.loads((ROOT/'data/mobile_query_benchmark_phase3.json').read_text(encoding='utf-8')):self.assertIn(p['id'],covered)
        self.assertEqual(len(self.report['answers']),len(self.groups))

    def test_only_reviewed_answer_hubs_are_published(self):
        coverage_path=PUBLIC/'data/mobile_query_answer_coverage.json'
        self.assertTrue(coverage_path.exists())
        coverage=json.loads(coverage_path.read_text(encoding='utf-8'))
        self.assertEqual(coverage['historical_wordings'],1000)
        self.assertEqual(coverage['answer_groups'],len(self.groups))
        # One historical reviewed wording is intentionally retired; the
        # current reviewed set therefore contains eleven indexable groups.
        # 2026-11-29 second reviewed batch adds 19 (one more is held as an
        # evidence duplicate), so 30 indexable groups in total.
        # 2026-12-01 third batch +13 (43), fourth batch +5 (48).
        self.assertEqual(coverage['indexable_groups'],48)
        self.assertEqual(coverage['noindex_groups'],len(self.groups)-48)
        self.assertTrue((PUBLIC/'answers').exists())
        self.assertTrue((PUBLIC/'hi/answers').exists())
        answer_urls={u for u in self.sitemap if '/answers/' in u and not u.endswith('/coverage/')}
        # 48 reviewed groups x EN/HI + both hubs (2026-12-01 third batch: +13, fourth batch: +5),
        # minus 4 duplicate ₹20k groups x EN/HI held noindex by crawl_focus (14 Dec 2026 spam-risk review).
        from python.crawl_focus import NOINDEX_ROUTES
        self.assertEqual(len(answer_urls),98-sum(1 for r in NOINDEX_ROUTES if '/answers/' in r))
        self.assertEqual(len(answer_urls),90)
        self.assertLessEqual(len(list((PUBLIC/'answers').iterdir())),53)
        self.assertLessEqual(len(list((PUBLIC/'hi/answers').iterdir())),53)

    def test_english_camera_shortlist_uses_newer_exact_price_and_oem_ois(self):
        page = (PUBLIC / "answers/camera-sabse-acha-under-30k/index.html").read_text(encoding="utf-8")
        comparison = page.split('id="answer-compare"', 1)[1].split("</section>", 1)[0]
        import re
        for model in ("Redmi Note 15 5G", "Lava Agni 4", "Nothing Phone (2a)", "Nothing Phone (3a)"):
            matching = [row for row in re.findall(r"<tr>.*?</tr>", comparison) if model in row]
            self.assertTrue(matching, model)
            self.assertIn("<td>Yes</td>", matching[0], model)
        self.assertNotIn("Galaxy F70 Pro 5G", page)
        self.assertNotIn("above this budget", comparison)
        self.assertIn("OIS helps with hand shake, not a moving subject", page)
        self.assertIn("Up to 15 documented models", comparison)
        self.assertIn('class="camera-30k"', page)
        self.assertIn("Show 17 more documented models", comparison)
        self.assertEqual(len(re.findall(r'<tr><th scope="row">', comparison)), 32)
        self.assertNotRegex(comparison, r"<td>[—–-]</td>")
        for name, status in (("OPPO K13 Turbo", "Yes"), ("Galaxy A06 5G", "No"),
                             ("CMF Phone 1", "Not confirmed"), ("iQOO Z11x", "Not confirmed")):
            matching = [row for row in re.findall(r"<tr>.*?</tr>", comparison)
                        if name.lower() in row.lower()]
            self.assertTrue(matching, name)
            self.assertIn(f"<td>{status}</td>", matching[0], name)

    def test_english_under_20k_camera_discloses_ois_and_links_to_real_next_step(self):
        page = (PUBLIC / "answers/camera-mast-hona-chahiye-20k-tak/index.html").read_text(encoding="utf-8")
        quick = page.split('id="answer-quick"', 1)[1].split("</section>", 1)[0]
        comparison = page.split('id="answer-compare"', 1)[1].split("</section>", 1)[0]
        self.assertIn("None of these 17 documented models", quick)
        self.assertNotIn("Sorted by OIS", quick)
        self.assertEqual(len(re.findall(r'<tr><th scope="row">', comparison)), 17)
        self.assertNotRegex(comparison, r"<td>[—–-]</td>")
        matching = [row for row in re.findall(r"<tr>.*?</tr>", comparison) if "Galaxy A06 5G" in row]
        self.assertEqual(len(matching), 1)
        self.assertIn("<td>No</td>", matching[0])
        self.assertIn("Three shots to compare before buying", page)
        faq = page.split('id="answer-faq"', 1)[1].split("</div>", 1)[0]
        self.assertIn('href="/answers/ois-camera-phone-under-25000/"', faq)
        self.assertNotIn("what ₹5,000 more adds", faq)

    def test_english_ois_30k_shortlist_is_strict_and_does_not_promise_frozen_motion(self):
        page = (PUBLIC / "answers/ois-camera-phone-under-30000/index.html").read_text(encoding="utf-8")
        quick = page.split('id="answer-quick"', 1)[1].split("</section>", 1)[0]
        compare = page.split('id="answer-compare"', 1)[1].split("</section>", 1)[0]
        self.assertIn("9 distinct models", quick)
        self.assertEqual(compare.count("<td>Yes</td>"), 9)
        self.assertNotIn("Galaxy A36", compare)  # ₹39,499 on 13 Dec
        self.assertNotIn("F70 Pro", compare)
        self.assertIn("₹37,999 on 13 Dec", page)
        self.assertNotIn("Highest-resolution", compare)
        self.assertIn("It cannot stop a child or pet from moving", page)
        self.assertIn("Electronic stabilisation is not confirmation", page)

    def test_english_charging_30k_counts_unique_budget_models_and_separates_context(self):
        page = (PUBLIC / "answers/fast-charging-phone-under-30000/index.html").read_text(encoding="utf-8")
        quick = page.split('id="answer-quick"', 1)[1].split("</section>", 1)[0]
        comparison = page.split('id="charging-compare"', 1)[1].split("</section>", 1)[0]
        top, other = comparison.split('id="charging-more"', 1)
        count = re.search(r"(\d+) of (\d+) documented models", quick)
        rows = lambda html: re.findall(r'<tr><th scope="row">.*?</tr>', html)
        self.assertEqual(int(count.group(1)), len(rows(top)))
        self.assertEqual(int(count.group(2)), len(rows(comparison)))
        self.assertNotIn("F70 Pro", comparison)
        self.assertIn("₹37,999", page)
        for name, watts, group in (("OPPO Reno12", 80, top), ("Nothing Phone (3a)", 50, other)):
            pair = [row for row in rows(group) if name in row]
            self.assertEqual(len(pair), 1)
            self.assertIn(f"<td>{watts} W</td>", pair[0])
        self.assertIn("Not confirmed", other)
        self.assertIn("20% to 80%", page)
        self.assertIn("13.5 W with USB PD", page)
        self.assertNotIn("35 matching phones", page)
        self.assertNotIn("Galaxy M17 5G Mobile Sapphire", comparison)

    def test_english_hub_retains_answer_directory_and_quick_answers(self):
        from html.parser import HTMLParser
        class Links(HTMLParser):
            def __init__(self):
                super().__init__()
                self.links = set()

            def handle_starttag(self, tag, attrs):
                if tag == "a":
                    self.links.add(dict(attrs).get("href"))

        hub = (PUBLIC / "answers/index.html").read_text(encoding="utf-8")
        hi = (PUBLIC / "hi/answers/index.html").read_text(encoding="utf-8")
        coverage = json.loads((PUBLIC / "data/mobile_query_answer_coverage.json").read_text(encoding="utf-8"))
        parser = Links()
        parser.feed(hub)
        expected = {entry["route"] for entry in coverage["answers"] if entry["indexable"]}
        linked = {link for link in parser.links if link and link.startswith("/answers/")}
        self.assertEqual(linked, expected | {"/answers/", "/answers/coverage/"})
        for marker in ('id="cw-answer-links"', 'id="cw-answer-starters"', 'id="answers-method"',
                       'id="cw-answer-query"', 'aria-controls="cw-answer-links"',
                       'href="#answers-use"', 'href="#answers-other"'):
            self.assertIn(marker, hub)
        self.assertNotIn('id="cw-answer-starters"', hi)

    def test_price_and_memory_stay_on_the_same_reference(self):
        g=parsed_group('8GB RAM 256GB phone under 20000','T')
        base=copy.deepcopy(next(c for c in self.cards if c.get('research_budget_reference') and len(c.get('specifications',{}))>=8))
        ref=base['research_budget_reference'];ref.update(ram_gb=8,storage_gb=128,reference_price_inr=19000)
        self.assertEqual(candidates(g,[base]),[])
        ref['storage_gb']=256
        self.assertEqual(len(candidates(g,[base])),1)
        ref['reference_price_inr']=20000
        self.assertEqual(candidates(g,[base]),[])
        ref['reference_price_inr']=19999;ref['stock_indication']='OUT_OF_STOCK'
        self.assertEqual(candidates(g,[base]),[])

    def test_battery_answer_exposes_exact_variant_live_price_checks(self):
        page=(PUBLIC/'answers'/'best-battery-phone-under-35000'/'index.html').read_text(encoding='utf-8')
        self.assertEqual(page.count('data-live-price-check="'), 6)
        self.assertIn('https://couponword.onrender.com/api/price-observation', (ROOT/'assets'/'answer-live-price.js').read_text(encoding='utf-8'))
        self.assertIn('/assets/answer-live-price.js', page)
        self.assertIn('/assets/answer-live-price.css', page)
        self.assertNotIn('reference_price_inr', page)

    def test_brand_exclusions_and_soft_preferences_remain_distinct(self):
        g=parsed_group('Redmi nahi chahiye phone under 20000','T')
        self.assertTrue(all(brand_key(c['brand'])!='redmi' for c in candidates(g,self.cards)))
        soft=parsed_group('Samsung preferred but battery more important under 25k','T')
        self.assertTrue(any(brand_key(c['brand'])!='samsung' for c in candidates(soft,self.cards)))
        hard=parsed_group('Samsung only phone under 30000','T')
        self.assertTrue(all(brand_key(c['brand'])=='samsung' for c in candidates(hard,self.cards)))

    def test_zero_results_do_not_claim_market_absence(self):
        g=next(g for g in self.groups if g['query']=='best Apple phone under 7000')
        self.assertEqual(candidates(g,self.cards),[])
        self.assertIn('not proof',description(g,[]))

    def test_source_hosts_and_exact_comparison_are_preserved(self):
        self.assertFalse(maker_url('https://samsung.com.evil.test/spec'))
        self.assertFalse(maker_url('http://www.samsung.com/in/'))
        g=parsed_group('Galaxy A36 vs Galaxy A56','T')
        self.assertEqual({c['model_key'] for c in candidates(g,self.cards)},set(g['pair']))
        exact=parsed_group('Galaxy A36 8GB 256GB','T')
        self.assertEqual(exact['target'],'galaxy a36 5g')

    def test_answer_rows_link_every_phone_and_reuse_sourced_descriptive_facts(self):
        card = {
            'brand': 'Lava', 'model': 'Bold N2',
            'specifications': {
                'battery_and_charging': {'value': '5000mAh battery with Type-C port and 10W charging.', 'source_url': 'https://www.lavamobiles.com/smartphones/bold-n2'},
                'display_size_description': {'value': '17.13cm (6.75-inch) HD+ display.', 'source_url': 'https://www.lavamobiles.com/smartphones/bold-n2'},
            },
        }
        self.assertEqual(metric_value(card, 'battery', lambda c, k: None), 5000.0)
        self.assertEqual(metric_value(card, 'screen', lambda c, k: None), 6.75)
        self.assertEqual(research_search_page(card), '/?q=Lava+Bold+N2#mobileResearchSearch')
        rendered = model_card(card, hi=True)
        self.assertIn('href="/?q=Lava+Bold+N2#mobileResearchSearch"', rendered)

    def test_literal_ois_and_regional_alias_do_not_leak_into_matches(self):
        g=parsed_group('phone under 25000 with AMOLED OIS and 8GB RAM','T')
        self.assertIn('ois',g['must'])
        rows=candidates(g,self.cards)
        self.assertTrue(rows)
        self.assertTrue(all(str(c['specifications'].get('ois',{}).get('value')).lower() in {'yes','true','supported'} for c in rows))
        self.assertFalse(any(c['model_key']=='cmf|phone 1' for c in rows))
        poco=[c for c in rows if c['model_key'] in {'poco|x7 pro','poco|x7 pro 5g'}]
        self.assertEqual(len(poco),1)
        self.assertEqual(poco[0]['specifications']['battery_mah_typical']['value'],6550)


    def test_original_corpus_1000_answer_regression_and_latency(self):
        """Exercise all original query texts against current parsed answers and source-gated candidates."""
        import time
        corpus=json.loads((ROOT/'data/mobile_query_corpus_1000.json').read_text(encoding='utf-8'))
        cases=[row for split in ('train','validation','test') for row in corpus['splits'][split]]
        self.assertEqual(len(cases),1000)
        self.assertEqual(len({c['id'] for c in cases}),1000)
        latencies=[]
        counts={'nonempty':0,'honest_incomplete':0,'parser_mismatch':0,'exceptions':0}
        failures=[]
        for row in cases:
            start=time.perf_counter()
            try:
                group=parsed_group(row['query'],row['id'])
                if group['cap'] != row['budget_context']:
                    counts['parser_mismatch']+=1
                    failures.append((row['id'],'budget',group['cap'],row['budget_context']))
                matches=candidates(group,self.cards)
                answer=description(group,matches)
                if not isinstance(answer,str) or not answer.strip():
                    failures.append((row['id'],'empty answer'))
                if matches:
                    counts['nonempty']+=1
                else:
                    counts['honest_incomplete']+=1
                for candidate in matches:
                    reference=candidate.get('research_budget_reference') or {}
                    price=reference.get('reference_price_inr')
                    if not isinstance(price,(int,float)) or not price < row['budget_context']:
                        failures.append((row['id'],'invalid budget match',candidate.get('model_key')))
            except Exception as exc:
                counts['exceptions']+=1
                failures.append((row['id'],'exception',str(exc)))
            latencies.append((time.perf_counter()-start)*1000)
        ordered=sorted(latencies)
        print('CORPUS_1000_ANSWER_REPORT '+json.dumps({
            'total':len(cases),'nonempty':counts['nonempty'],
            'honest_incomplete':counts['honest_incomplete'],
            'parser_mismatch':counts['parser_mismatch'],
            'exceptions':counts['exceptions'],
            'mean_ms':round(sum(latencies)/len(latencies),3),
            'p95_ms':round(ordered[int(.95*(len(ordered)-1))],3),
            'max_ms':round(max(latencies),3),
            'failed_examples':failures[:30]
        },ensure_ascii=False))
        self.assertFalse(failures[:30],str(failures[:30]))


    def test_voice_transcript_modulation_1000_and_variants(self):
        """Measure actual JS voice-transcript parser, not microphone/STT accuracy."""
        import subprocess
        import time
        corpus=json.loads((ROOT/'data/mobile_query_corpus_1000.json').read_text(encoding='utf-8'))
        originals=[r for key in ('train','validation','test') for r in corpus['splits'][key]]
        variants=[]
        for row in originals:
            q=row['query']
            variants.extend((q, q.replace('phone','mobile').replace('under','below'),
                             q.replace('mobile','phone').replace('below','under')))
        # Spoken number, Hindi, and mixed-language transcript samples.
        spoken=[
            ('दस हजार में अच्छा मोबाइल',10000),
            ('पंद्रह हजार में कैमरा फोन',15000),
            ('बीस हजार में गेमिंग मोबाइल',20000),
            ('पच्चीस हजार के अंदर फोन',25000),
            ('तीस हजार में बैटरी वाला फोन',30000),
            ('20k phone under',20000),
            ('mobile under 15000',15000),
            ('phone below 25000',25000)
        ]
        js=r"""
const fs=require('fs'), vm=require('vm');
const source=fs.readFileSync('assets/cw-query-parser.js','utf8');
const sandbox={window:{}};vm.runInNewContext(source,sandbox);
const parser=sandbox.window.CouponWorldQueryParser;
const items=JSON.parse(fs.readFileSync(0,'utf8'));
const durations=[],answers=[];
for(const item of items){
 const t=process.hrtime.bigint();
 try{const result=parser.modulate(item);answers.push({budget:result.budget,query:result.query,category:result.category});}
 catch(e){answers.push({error:String(e)});}
 durations.push(Number(process.hrtime.bigint()-t)/1e6);
}
process.stdout.write(JSON.stringify({durations,answers}));
"""
        started=time.perf_counter()
        result=subprocess.run(['node','-e',js],input=json.dumps(variants+[q for q,_ in spoken]),
                              text=True,encoding='utf-8',capture_output=True,cwd=ROOT,timeout=90,check=True)
        elapsed=round((time.perf_counter()-started)*1000,2)
        values=json.loads(result.stdout)
        times=sorted(values['durations'])
        failures=[i for i,x in enumerate(values['answers']) if 'error' in x or not x.get('query')]
        missing_budget=[originals[i]['id'] for i in range(len(originals))
                        if values['answers'][3*i].get('budget')!=originals[i]['budget_context']]
        spoken_mismatches=[(q,b,values['answers'][len(variants)+i].get('budget'))
                           for i,(q,b) in enumerate(spoken)
                           if values['answers'][len(variants)+i].get('budget')!=b]
        print('VOICE_TRANSCRIPT_1000_REPORT '+json.dumps({
            'original_queries':len(originals),'total_transcripts':len(variants)+len(spoken),
            'parser_failures':len(failures),'original_budget_mismatches':len(missing_budget),
            'spoken_budget_mismatches':spoken_mismatches,
            'mean_parser_ms':round(sum(values['durations'])/len(times),4),
            'p95_parser_ms':round(times[int(.95*(len(times)-1))],4),
            'max_parser_ms':round(times[-1],4),'batch_wall_ms':elapsed,
            'budget_mismatch_examples':missing_budget[:20]
        },ensure_ascii=False))
        self.assertEqual(len(failures),0,str(failures[:12]))


    def test_diagnostic_623_unanswered_against_232_models(self):
        """Classify gaps without inventing missing prices or manufacturer evidence."""
        from collections import Counter
        from python.mobile_query_answers import documented, regional_records, brand_key, norm, model_title, supported
        raw=json.loads((ROOT/'data/mobile_query_corpus_1000.json').read_text(encoding='utf-8'))
        cases=[r for split in ('train','validation','test') for r in raw['splits'][split]]
        models=regional_records(self.cards)
        summary=Counter()
        by_brand=Counter()
        by_budget=Counter()
        examples={}
        detail=[]
        for row in cases:
            group=parsed_group(row['query'],row['id'])
            matched=candidates(group,self.cards)
            if matched:continue
            # Identity filter: never mix an explicit model or prohibited brand.
            avoid={brand_key(x.removeprefix('brand_')) for x in group['avoid'] if x.startswith('brand_')}
            soft={brand_key(x[6:]) for x in group['preferred'] if x.startswith('brand_')}
            allow={brand_key(x) for x in group['brands']}-avoid-soft
            identity=[]
            for c in models:
                b=brand_key(c['brand'])
                if b in avoid or (allow and b not in allow):continue
                if group['target']:
                    eq=norm(c['model'])==norm(group['target']) or norm(model_title(c))==norm(group['target'])
                    if group['action']=='compare_against_model':
                        if eq:continue
                    elif not eq:continue
                if group.get('pair') and c['model_key'] not in group['pair']:continue
                identity.append(c)
            sourced=[c for c in identity if documented(c)]
            budgeted=[]
            for c in sourced:
                ref=c.get('research_budget_reference') or {}
                p=ref.get('reference_price_inr')
                if isinstance(p,(int,float)) and ref.get('checked_at') and ref.get('live_offer') is False and ref.get('ranking_weight')==0 and p<group['cap'] and (group['lower'] is None or p>=group['lower']):
                    if not __import__('re').search(r'OUT.OF.STOCK|UNAVAILABLE|SOLD.OUT|DISCONTINUED',str(ref.get('stock_indication','')),__import__('re').I):
                        budgeted.append(c)
            ready=[c for c in budgeted if all(supported(c,c.get('research_budget_reference') or {},feature) for feature in group['must'])]
            if not identity: reason='NO_IDENTITY_IN_232'
            elif not sourced: reason='INSUFFICIENT_MANUFACTURER_SPECS'
            elif not budgeted: reason='MISSING_OR_OUT_OF_BAND_PRICE'
            elif not ready: reason='HARD_SPEC_VARIANT_GATE'
            else:reason='OTHER'
            summary[reason]+=1
            by_budget[str(row['budget_context'])]+=1
            by_brand[row.get('brand_context') or 'unrestricted']+=1
            if len(examples.get(reason,[]))<8:examples.setdefault(reason,[]).append({'id':row['id'],'query':row['query'],'identity':len(identity),'sourced':len(sourced),'priced':len(budgeted)})
            detail.append({'id':row['id'],'query':row['query'],'category':reason,'matching_catalogue_models':len(identity),'manufacturer_documented_models':len(sourced),'historical_price_eligible_models':len(budgeted)})
        print('UNANSWERED_623_EVIDENCE_AUDIT '+json.dumps({
            'total_unanswered':len(detail),'catalogue_models':len(self.cards),
            'reason_counts':dict(summary),'by_budget':dict(sorted(by_budget.items())),
            'by_brand':dict(by_brand),'examples':examples,
            'can_show_identity_matched_unpriced':sum(x['matching_catalogue_models']>0 for x in detail),
            'has_manufacturer_documented_unpriced':sum(x['manufacturer_documented_models']>0 for x in detail),
            'query_detail_first_30':detail[:30]
        },ensure_ascii=False))
        for offset in range(0,len(detail),40):
            print('UNANSWERED_623_AUDIT_CHUNK '+json.dumps({'offset':offset,'rows':detail[offset:offset+40]},ensure_ascii=False))
        self.assertEqual(len(detail),623)
        self.assertEqual(sum(summary.values()),623)

if __name__=='__main__':unittest.main()

