import json
import re
import unittest
from pathlib import Path

from python.curated_answer_guides import DATA, ITEMS

PUBLIC = Path(__file__).parent / 'public'
ROUTES = {
    "samsung phone under 25000": ("samsung-phone-under-25000", 3),
    "ois camera phone under 25000": ("ois-camera-phone-under-25000", 3),
    "phone for bgmi under 25000": ("phone-for-bgmi-under-25000", 2),
    "phone with clean ui under 25000": ("phone-with-clean-ui-under-25000", 2),
    "phone for office use under 25000": ("phone-for-office-use-under-25000", 3),
    "phone for student under 25000": ("phone-for-student-under-25000", 3),
    '25000 tak 8gb ram mobile college use': ('25000-tak-8gb-ram-mobile-college-use', 3),
    '120hz amoled phone under 25000': ('120hz-amoled-phone-under-25000', 3),
    'phone for office use under 20000': ('phone-for-office-use-under-20000', 4),
    'phone under 25000 with amoled ois and 8gb ram': ('phone-under-25000-with-amoled-ois-and-8gb-ram', 3),
}

class CuratedAnswerTests(unittest.TestCase):
    def test_exact_prices_and_mobile_shortlists(self):
        for query, (slug, count) in ROUTES.items():
            for language in ('', '/hi'):
                route=f'{language}/answers/{slug}/'
                with self.subTest(route=route):
                    html=(PUBLIC / route.strip('/') / 'index.html').read_text()
                    self.assertIn(f'rel="canonical" href="https://coupon-world.in{route}"', html)
                    self.assertIn('name="robots" content="index,follow', html)
                    self.assertIn('curated-compare', html)
                    self.assertEqual(len(re.findall(r'<tr id="pick-', html)), count)
                    self.assertEqual(html.count('data-label='), 4 * count)
                    self.assertNotIn('utm_', html)
                    self.assertNotIn('data-live-price-check=', html)
                    for key,*_ in DATA[query][3]:
                        d=ITEMS[key]
                        self.assertIn(d['url'],html)
                        self.assertIn(f'₹{d["price"]:,} · {d["checked"]}',html)
                    for target in re.findall(r'href="(/(?:hi/)?phones/[^"#?]+)', html):
                        self.assertTrue((PUBLIC / target.strip('/') / 'index.html').exists(),target)

    def test_english_ois_headroom_uses_dated_prices_and_stays_scoped(self):
        slug = "answers/ois-camera-phone-under-25000/index.html"
        page = (PUBLIC / slug).read_text()
        block = page.split('id="ois-checkout-room"', 1)[1].split("</section>", 1)[0]
        for key in ("p3pro", "poco", "nothing"):
            self.assertIn(f'₹{25000 - ITEMS[key]["price"]:,}', block)
        self.assertIn("not discounts or current prices", block)
        self.assertIn('/phones/under-25000/#u25-cost', block)
        self.assertIn("Test the lens, not just the phone", page)
        self.assertNotIn('id="ois-checkout-room"', (PUBLIC / "hi" / slug).read_text())

    def test_combined_english_guide_answers_buyers_before_the_table(self):
        slug = "answers/phone-under-25000-with-amoled-ois-and-8gb-ram/index.html"
        en, hi = ((PUBLIC / prefix / slug).read_text() for prefix in ("", "hi"))
        quick = en.split('id="answer-quick"', 1)[1].split("</section>", 1)[0]
        for key in ("p3pro", "poco", "nothing"):
            self.assertIn(f'href="#pick-{key}"', quick)
            self.assertIn(ITEMS[key]["name"], quick)
            self.assertIn(f'₹{ITEMS[key]["price"]:,}', quick)
        self.assertEqual(quick.count("<li>"), 3)
        self.assertIn("10 Dec 2026", quick)
        self.assertIn("only ₹1 left", quick)
        self.assertIn("not live offers", quick)
        aid = en.split('id="combined-spec-checks"', 1)[1].split("</div>", 1)[0]
        for phrase in ("120 Hz LCD", "(EIS) alone", "4 GB + 4 GB virtual RAM", "/phones/under-25000/#u25-cost"):
            self.assertIn(phrase, aid)
        self.assertNotIn('id="combined-spec-picks"', hi)
        self.assertNotIn('id="combined-spec-checks"', hi)
        self.assertNotIn("What to check first, by need", en)

    def test_hindi_three_spec_guide_checks_the_exact_variant(self):
        slug = "answers/phone-under-25000-with-amoled-ois-and-8gb-ram/index.html"
        hi, en = ((PUBLIC / prefix / slug).read_text() for prefix in ("hi", ""))
        self.assertEqual(hi.count('id="three-spec-checks"'), 1)
        self.assertIn('href="#three-spec-checks"', hi)
        self.assertNotIn('id="three-spec-checks"', en)
        aid = hi.split('id="three-spec-checks"', 1)[1].split("</div>", 1)[0]
        self.assertEqual(aid.count("<li>"), 3)
        for phrase in ("AMOLED", "स्क्रीन LCD", "मुख्य रियर कैमरे", "EIS", "4 GB असली + 4 GB वर्चुअल"):
            self.assertIn(phrase, aid)
        for path in ("/hi/phones/poco-x7-pro/", "/hi/phones/nothing-phone-3a/"):
            self.assertEqual(hi.count(f'href="{path}"'), 2)
        self.assertIn('href="#pick-p3pro">realme P3 Pro 5G</a>', hi)
        p3 = hi.split('id="pick-p3pro"', 1)[1].split("</tr>", 1)[0]
        self.assertIn(ITEMS["p3pro"]["maker"], p3)
        self.assertEqual(hi.count("· 2026-12-10"), 2)
        self.assertIn("₹23,999 · 2026-12-20", hi)

    def test_under25_5g_exact_india_band_example_in_both_languages(self):
        for prefix in ("", "/hi"):
            route = f"{prefix}/answers/5g-mobile-under-25000/"
            body = (PUBLIC / route.strip("/") / "index.html").read_text()
            region = body.split('id="operator-band-check"', 1)[1].split("</section>", 1)[0]
            self.assertIn("www.jio.com/help/faq/mobile/jio-true-5g/", region)
            self.assertEqual(region.count("n28B, n78"), 2)
            self.assertIn("n28, n78", region)
            for link in re.findall(r'href="(/[^"]+)"', region):
                self.assertTrue((PUBLIC / link.strip("/") / "index.html").is_file(), link)
            compare = body.split('id="answer-compare"', 1)[1].split("</section>", 1)[0]
            self.assertNotRegex(compare, r"<td>[—–-]</td>")
            self.assertIn("3 Nov 2026", compare)
            self.assertIn('name="robots" content="index,follow', body)
            self.assertIn(f'rel="canonical" href="https://coupon-world.in{route}"', body)

    def test_household_durability_keeps_water_drop_and_warranty_separate(self):
        for prefix in ("", "/hi"):
            route = f"{prefix}/answers/bachon-wale-ghar-ke-liye-mazboot-phone-under-25000/"
            body = (PUBLIC / route.strip("/") / "index.html").read_text()
            self.assertIn(f'rel="canonical" href="https://coupon-world.in{route}"', body)
            self.assertIn('id="household-protection-check"', body)
            self.assertIn('id="answer-faq"', body)
            compare = body.split('id="answer-compare"', 1)[1].split("</section>", 1)[0]
            self.assertEqual(compare.count('<tr><th scope="row">'), 4)
            for value in ("IP66 / IP68 / IP69", "IP64", "₹16,999", "13 Dec 2026", "2026-11-03",
                          "₹17,420", "₹18,999", "₹24,999", "itm69060f73d27e8"):
                self.assertIn(value, compare)
            for href in re.findall(r'href="(/[^"]+)"', compare):
                self.assertTrue((PUBLIC / href.strip("/") / "index.html").is_file(), href)
            self.assertNotIn("data-live-price-check=", body)
            self.assertNotIn("largest first", body)

            if prefix == "/hi":
                aid = body.split('id="household-protection-check"', 1)[1].split("</section>", 1)[0]
                self.assertEqual(aid.count("<li>"), 3)
                for label in ("पानी के छींटे:", "गिरना:", "खरोंच:"):
                    self.assertIn(label, aid)
                checks = body.split('id="answer-checks"', 1)[1].split("</section>", 1)[0]
                self.assertIn("https://www.realme.com/in/realme-p3-5g/specs", checks)
                self.assertIn("तभी उसका खर्च जोड़ें", checks)
                self.assertIn("स्क्रीन टूटना कवर है या नहीं", checks)
            else:
                self.assertIn("Add the cost of the exact-model case", body)

    def test_hindi_college_model_names_open_specs(self):
        base = "answers/25000-tak-8gb-ram-mobile-college-use/index.html"
        hi = (PUBLIC / "hi" / base).read_text()
        en = (PUBLIC / base).read_text()
        for key, href, label in (
            ("p3", "https://www.realme.com/in/realme-p3-5g/specs", "realme P3 5G"),
            ("vivo", "/hi/phones/vivo-t4x-5g/", "vivo T4x 5G"),
            ("poco", "/hi/phones/poco-x7-pro/", "POCO X7 Pro"),
        ):
            self.assertIn(f'<article><h3>', hi)
            self.assertEqual(hi.count(f'<a href="{href}">{label}</a>'), 2)
            self.assertIn(f'<a href="#pick-{key}">{label}</a>', en)
        self.assertIn("4 GB वर्चुअल RAM", hi)
        self.assertNotRegex(hi, r'<td[^>]*>\s*[-—–]?\s*</td>')

    def test_samsung_preferred_battery_bilingual_shortlist(self):
        route = "answers/samsung-preferred-but-battery-more-important-under-25k/"
        for prefix in ("", "hi/"):
            with self.subTest(prefix=prefix):
                html = (PUBLIC / prefix / route / "index.html").read_text()
                self.assertIn(f'rel="canonical" href="https://coupon-world.in/{prefix}{route}"', html)
                top = html.split("data-battery-shortlist>", 1)[1].split("</table>", 1)[0]
                self.assertEqual(top.count('<th scope="row">'), 3)
                for label in ("₹18,999", "₹16,999", "₹23,290", "itmefbadbb2007d5"):
                    if label == "itmefbadbb2007d5":
                        self.assertNotIn(label, top)
                    else:
                        self.assertIn(label, top)
                self.assertIn("itm66836fc8ecc5e", top)
                self.assertIn("itm61c2a75f6c91f", top)
                self.assertNotIn("F70 Pro", top)
                self.assertIn("₹37,999", html)
                self.assertIn("₹4,291", html)
                self.assertIn('class="answer-price-archive"', html)
                self.assertNotIn("data-live-price-check=", top)
                self.assertNotIn('"@type":"Offer"', html)

    def test_fast_charging_25k_has_dated_exact_box_pairs(self):
        for pref in ("", "hi/"):
            route = pref + "answers/fast-charging-phone-under-25000/index.html"
            s = (PUBLIC / route).read_text()
            short = s.split("data-charging-25k>", 1)[1].split("</table>", 1)[0]
            self.assertEqual(short.count('<th scope="row">'), 3)
            for fact in ("₹20,999", "₹23,999", "₹16,999", "80 W SUPERVOOC", "90 W HyperCharge", "6,550 mAh"):
                self.assertIn(fact, short)
            self.assertIn("MOBH7YZ9PPS9ZCNF", short)
            self.assertIn("itme2d563c696f88", short)
            self.assertIn("itm69060f73d27e8", short)
            self.assertNotIn("Lava Agni 4", short)
            self.assertNotIn("data-live-price-check=", short)
            self.assertIn('class="answer-price-archive"', s)
            self.assertIn("20%", s)
            self.assertIn("80%", s)

    def test_hindi_compact_guide_prioritizes_width_and_exact_specs(self):
        hi = (PUBLIC / "hi/answers/40000-tak-compact-phone-mobile-daily-use/index.html").read_text()
        first = hi.split("data-compact-width>", 1)[1].split("</table>", 1)[0]
        self.assertEqual(first.count('<th scope="row">'), 3)
        for field in ("72.9 मिमी", "193.5 ग्राम", "75.24 मिमी", "195 ग्राम"):
            self.assertIn(field, first)
        old = hi.split('id="answer-compare"', 1)[1].split("</table>", 1)[0]
        self.assertEqual(old.count('<th scope="row">'), 15)
        self.assertNotIn('mobileResearchSearch', old)
        for aid in ("compact-lava-agni-4-specs", "compact-pixel-7a-specs"):
            self.assertEqual(hi.count(f'id="{aid}"'), 1)
            self.assertIn(f'href="#{aid}"', old)
        self.assertNotRegex(old, r'<td[^>]*>\s*[-—–]?\s*</td>')

    def test_ledger_retains_dated_not_live_references(self):
        ledger=json.loads((PUBLIC/'data/mobile_query_answer_coverage.json').read_text())['answers']
        for slug,count in ROUTES.values():
            row=next(x for x in ledger if x['route']==f'/answers/{slug}/')
            references=row['editorial_variant_references']
            self.assertEqual(len(references),count)
            self.assertFalse(any(r['live_offer'] for r in references))

    def test_buyer_notes_are_scoped_to_intent_and_localized(self):
        for prefix in ("", "/hi"):
            for query, (slug, count) in ROUTES.items():
                html = (PUBLIC / f"{prefix}/answers/{slug}".strip("/") / "index.html").read_text()
                ids = re.findall(r'data-buyer-note="([^"]+)"', html)
                expected = {
                    "120hz amoled phone under 25000": ["p3", "poco"],
                    "phone for office use under 20000": ["f16", "vivo"],
                    "phone for bgmi under 25000": ["p3pro", "poco"],
                    "phone with clean ui under 25000": ["nothing", "g45"],
                }.get(query, [])
                self.assertEqual(ids, expected)
                if query == "120hz amoled phone under 25000":
                    self.assertIn("poco-x7-and-x7-pro-review-7494414", html)
                    self.assertIn("32978953822609", html)
                    self.assertIn("अपने सॉफ़्टवेयर" if prefix else "your build", html)
                if "f16" in expected:
                    self.assertIn("sm-e166pzghins", html)
                    self.assertIn("skuId=19139", html)

    def test_samsung_budget_guide_distinguishes_listed_costs_and_dates(self):
        for prefix, dates in (("", ("31 Oct 2030", "31 Jan 2032", "31 Dec 2031")),
                              ("hi/", ("31 अक्टूबर 2030", "31 जनवरी 2032", "31 दिसंबर 2031"))):
            markup = (PUBLIC / (prefix + "answers/samsung-phone-under-25000/index.html")).read_text()
            prices = ("₹15,499", "₹18,999", "₹23,998")
            for variant, price, date in zip(("f16", "f70e", "f36"), prices, dates):
                row = markup.split(f'<tr id="pick-samsung-{variant}">', 1)[1].split("</tr>", 1)[0]
                self.assertIn(f'{price} · 2026-12-13', row)
                self.assertIn(date, row)
            self.assertIn("₹24,127", markup)
            self.assertIn("₹873", markup)
            self.assertIn('id="samsung-over-budget"', markup)
            self.assertNotIn('data-live-price-check=', markup)

    def test_samsung_hindi_budget_check_connects_remaining_support_and_delivered_cost(self):
        route = "hi/answers/samsung-phone-under-25000/index.html"
        html = (PUBLIC / route).read_text()
        starts = html.split('id="samsung-support-and-total"', 1)[1].split("</li>", 1)[0]
        for expected in ("दिसंबर 2031", "₹24,127", "₹873", "₹25,027",
                         "दर्ज दाम नहीं", "PD/PPS", "/hi/phones/under-25000/#u25-cost"):
            self.assertIn(expected, starts)
        for route in ("/hi/phones/model-specs/samsung-galaxy-f16-5g/",
                      "/hi/phones/samsung-galaxy-f70e-5g/", "/hi/phones/samsung-galaxy-f36-5g/"):
            self.assertIn(f'href="{route}"', html)
            self.assertTrue((PUBLIC / route.strip("/") / "index.html").is_file())
        for path in ("answers/samsung-phone-under-25000/index.html",
                     "hi/answers/samsung-only-phone-under-30000/index.html",
                     "hi/answers/phone-for-bgmi-under-25000/index.html"):
            self.assertNotIn('id="samsung-support-and-total"', (PUBLIC / path).read_text())

    def test_ois_camera_guide_preserves_lens_and_video_distinctions(self):
        for prefix in ("", "hi/"):
            html = (PUBLIC / (prefix + "answers/ois-camera-phone-under-25000/index.html")).read_text()
            self.assertIn("2×", html)
            self.assertIn("4K", html)
            self.assertIn("30 fps", html)
            self.assertIn("60 fps", html)
            self.assertIn('id="camera-related"', html)
            self.assertIn(f'href="/{prefix}answers/phone-under-25000-with-amoled-ois-and-8gb-ram/"', html)
            self.assertIn("दौड़ते बच्चे" if prefix else "cannot freeze a child", html)
            self.assertNotIn("FAQPage", html)

    def test_bgmi_distinguishes_game_settings_from_measured_fps(self):
        for prefix in ("", "hi/"):
            html = (PUBLIC / (prefix + "answers/phone-for-bgmi-under-25000/index.html")).read_text()
            self.assertIn('id="bgmi-game-settings"', html)
            self.assertIn("www.battlegroundsmobileindia.com/en/news/10665", html)
            self.assertIn("Ultra Extreme", html)
            self.assertIn("BGMI", html)
            self.assertIn("90 FPS", html)
            self.assertIn("6,550 mAh", html)
            self.assertLess(html.index('id="pick-p3pro"'), html.index('id="pick-poco"'))
            self.assertNotIn('FAQPage', html)

    def test_college_choices_only_use_8gb_physical_and_show_dates(self):
        from python.curated_answer_guides import COLLEGE
        for key, *_ in DATA[COLLEGE][3]:
            self.assertEqual(ITEMS[key]["ram"], 8)
        for prefix in ("", "/hi"):
            p = PUBLIC / f"{prefix}/answers/25000-tak-8gb-ram-mobile-college-use".strip("/") / "index.html"
            html = p.read_text()
            self.assertIn('id="college-faq"', html)
            self.assertIn(f'href="{prefix}/answers/phone-for-student-under-25000/"', html)
            self.assertNotIn("answer-requirements", html)
            self.assertIn("₹27,999", html)
            self.assertEqual(html.count("<details><summary>"), 3)

    def test_study_first_keeps_class_and_pdf_guidance_separate(self):
        for prefix in ("", "/hi"):
            html = (PUBLIC / f"{prefix}/answers/phone-for-student-under-25000".strip("/") / "index.html").read_text()
            self.assertIn('id="student-study-faq"', html)
            self.assertNotIn('id="college-faq"', html)
            self.assertNotIn("answer-requirements", html)
            self.assertEqual(html.count("<details><summary>"), 3)
            for slug in ("phone-for-student-under-18000", "25000-tak-8gb-ram-mobile-college-use"):
                self.assertIn(f'href="{prefix}/answers/{slug}/"', html)
            self.assertIn("6 GB", html)
            self.assertIn("PDF", html)
            self.assertIn("samsung-launches-galaxy-f16", html)

    def test_hindi_student_25k_has_charging_check_and_exact_specs_links(self):
        slug = "answers/phone-for-student-under-25000/index.html"
        hi, en = ((PUBLIC / prefix / slug).read_text() for prefix in ("hi", ""))
        self.assertEqual(hi.count('id="study-charging-check"'), 1)
        self.assertIn('href="#study-charging-check"', hi)
        self.assertNotIn('id="study-charging-check"', en)
        aid = hi.split('id="study-charging-check"', 1)[1].split("</div>", 1)[0]
        self.assertEqual(aid.count("<li>"), 3)
        for phrase in ("45 W अडैप्टर साथ", "44 W तक", "USB‑C लग जाने से", "अगली क्लास", "लिस्टिंग में अडैप्टर नहीं"):
            self.assertIn(phrase, aid)
        for route in ("model-specs/samsung-galaxy-f16-5g", "model-specs/realme-p3", "vivo-t4x-5g"):
            self.assertEqual(hi.count(f'href="/hi/phones/{route}/"'), 2)
            self.assertTrue((PUBLIC / "hi" / "phones" / route / "index.html").is_file())

    def test_hindi_office_20k_call_check_and_exact_specs_links(self):
        slug = "answers/phone-for-office-use-under-20000/index.html"
        hi, en = ((PUBLIC / prefix / slug).read_text() for prefix in ("hi", ""))
        self.assertEqual(hi.count('id="office-call-check"'), 1)
        self.assertNotIn('id="office-call-check"', en)
        self.assertLess(hi.index('id="office-call-check"'), hi.index('id="answer-compare"'))
        for phrase in ("Bluetooth", "Wi‑Fi और मोबाइल डेटा", "टेस्ट नहीं किया"):
            self.assertIn(phrase, hi)
        for name, route in (
            ("Samsung Galaxy F16 5G", "model-specs/samsung-galaxy-f16-5g"),
            ("realme P3 5G", "model-specs/realme-p3"),
            ("vivo T4x 5G", "vivo-t4x-5g"),
            ("Samsung Galaxy F70e 5G", "samsung-galaxy-f70e-5g"),
        ):
            self.assertEqual(hi.count(f'<a href="/hi/phones/{route}/">{name}</a>'), 2)
            self.assertTrue((PUBLIC / "hi" / "phones" / route / "index.html").is_file())
        for price in ("15,499", "16,999", "18,999"):
            self.assertIn(f"₹{price} · 2026-12-10", hi)

    def test_office_25k_has_exact_support_and_company_policy(self):
        for prefix in ("", "/hi"):
            page = PUBLIC / f"{prefix}/answers/phone-for-office-use-under-25000".strip("/") / "index.html"
            html = page.read_text()
            self.assertIn('id="office-25k-faq"', html)
            self.assertIn("sm-e166pzghins", html)
            if prefix == "/hi":
                self.assertEqual(html.count('id="office-login-check"'), 1)
                self.assertIn('href="#office-login-check"', html)
                aid = html.split('id="office-login-check"', 1)[1].split("</div>", 1)[0]
                self.assertEqual(aid.count("<li>"), 3)
                self.assertIn("OTP", aid)
                self.assertIn("तब तक पुराना फ़ोन अपने पास रखें", aid)
                self.assertIn("support.google.com/work/android/answer/7502354", aid)
                self.assertIn("support.microsoft.com/en-gb/authenticator/restore-account-credentials-from-microsoft-authenticator", aid)
                self.assertNotIn('id="office-call-check"', html)
            else:
                self.assertNotIn('id="office-login-check"', html)
            self.assertIn("2030", html)
            self.assertIn("support.google.com/work/android/answer/6191949", html)
            self.assertIn(f'href="{prefix}/answers/phone-for-office-use-under-20000/"', html)
            self.assertEqual(html.count("<details><summary>"), 3)

    def test_clean_ui_distinguishes_setup_from_update_support(self):
        for prefix in ("", "/hi"):
            page = PUBLIC / f"{prefix}/answers/phone-with-clean-ui-under-25000".strip("/") / "index.html"
            html = page.read_text()
            self.assertIn('id="clean-ui-faq"', html)
            self.assertIn("nothing.community/d/45348/8", html)
            self.assertIn("moto-g45-review-6645112", html)
            self.assertIn("₹11,999 · 2026-12-20", html)
            self.assertIn("₹24,999 · 2026-12-10", html)
            self.assertEqual(html.count("<details><summary>"), 3)
            self.assertNotIn("answer-requirements", html)
        ledger=json.loads((PUBLIC/'data/mobile_query_answer_coverage.json').read_text())['answers']
        row=next(x for x in ledger if x['route']=='/answers/phone-with-clean-ui-under-25000/')
        checked={r['key']:r['checked_at'] for r in row['editorial_variant_references']}
        self.assertEqual(checked, {"nothing": "2026-12-10", "g45": "2026-12-20"})
