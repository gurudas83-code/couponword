"""Generated artifact contract for the 18-model research audit (no network)."""
import re
import json
from pathlib import Path
import unittest
from xml.etree import ElementTree as ET

from python.india_18_budget_phone_audit import (
    AUDIT_IMAGE, AUDIT_IMAGE_ALT, AUDIT_IMAGE_LABEL, BUYER_FLOW, HUB, SITE, bucket,
    validate_audit, load_audit, _spec_sources, _ensure_visual_asset,
    _availability_text, _listing_note,
)
from scripts.sitemap_canonical_audit import inspect_url
from python.tecno_pova_curve_price_first import supports as tecno_pova_curve_price_first_supported
from python.moto_g45_price_first import supports as moto_g45_price_first_supported
from python.realme_p1_price_first import supports as realme_p1_price_first_supported
from python.poco_x6_neo_price_first import supports as poco_x6_neo_price_first_supported
from python.infinix_note_40x_price_first import supports as note_40x_price_first_supported
from python.infinix_note_40_price_first import supports as note_40_price_first_supported
from python.under_15000_buyer_panel import listing_observation
from python.galaxy_a16_price_first import supports as galaxy_a16_price_first_supported
from python.galaxy_m36_price_first import supports as galaxy_m36_price_first_supported
from python.redmi_15_price_first import supports as redmi_15_price_first_supported


class IndiaBudgetAuditTests(unittest.TestCase):
    def test_poco_m7_unlocked_links_and_old_prices_are_separate(self):
        page = (Path(__file__).parent / "public/phones/under-15000/poco-m7-5g/index.html").read_text(encoding="utf-8")
        section = page.split('id="india-price-availability"', 1)[1].split("</section>", 1)[0]
        table = section.split('<table>', 1)[1].split("</table>", 1)[0]
        self.assertNotIn("₹", table)
        self.assertNotIn("itm413f09c80c1c9", table)
        rows = table.split("<tbody>", 1)[1].split("</tr>")
        self.assertEqual(len(rows), 3)
        for row, variant, listing in zip(rows, ("6 GB + 128 GB", "8 GB + 128 GB"),
                                         ("itm6bd5e3075275f", "itmfcda6248f1fdd")):
            self.assertIn(variant, row)
            self.assertIn(listing, row)
        for amount, date in (("₹12,499", "2026-12-20"), ("₹13,499", "2026-12-05")):
            self.assertEqual(section.count(amount), 1)
            record = next(line for line in section.splitlines() if amount in line)
            self.assertIn(f'datetime="{date}"', record)
        self.assertIn("not current checkout prices", section)
        self.assertIn("Airtel prepaid-locked Satin Black", page)
        self.assertIn("itm413f09c80c1c9", page)
        self.assertIn("not current prices", section)
        self.assertNotIn('"@type": "Offer"', page)

    def test_poco_c85_5g_keeps_exact_variant_links_apart_from_saved_prices(self):
        page = (Path(__file__).parent / "public/phones/under-15000/poco-c85-5g/index.html").read_text(encoding="utf-8")
        section = page.split('id="india-price-availability"', 1)[1].split("</section>", 1)[0]
        table = section.split("</table>", 1)[0]
        self.assertNotIn("₹", table)
        rows = table.split("<tbody>", 1)[1].split("</tr>")
        self.assertEqual(len(rows), 5)
        for row, variant, listing in zip(rows, (
            "4 GB + 128 GB · Power Black", "6 GB + 128 GB · Power Black",
            "6 GB + 128 GB · Black", "8 GB + 128 GB · Power Black",
        ), ("itm1f62dee4df0ad", "itm2003fa46382ff", "mj70to-9690586", "itm6d362ee1eec68")):
            self.assertIn(variant, row)
            self.assertIn(listing, row)
        for amount, day in (("₹16,050", "2026-12-13"), ("₹17,999", "2026-12-12"), ("₹15,880", "2026-12-05")):
            self.assertEqual(page.count(amount), 1)
            record = next(line for line in section.splitlines() if amount in line)
            self.assertIn(f'="{day}"', record)
        self.assertIn("not current checkout prices", section)
        self.assertIn("#compare-poco-c85-5g", page)
        self.assertNotIn('"@type": "Offer"', page)

    def test_oppo_a6x_links_to_exact_manufacturer_gallery_without_wrong_model_photo(self):
        page = (Path(__file__).parent / "public/phones/under-15000/oppo-a6x-5g/index.html").read_text(encoding="utf-8")
        self.assertIn('href="https://www.oppo.com/in/smartphones/series-a/a6x-5g/">See photos of the A6x 5G on OPPO India', page)
        self.assertNotIn("oppo-reno16-5g", page)
        self.assertNotIn(AUDIT_IMAGE, page)

    def test_oppo_a6x_preserves_exact_listing_links_without_manual_amazon_prices(self):
        page = (Path(__file__).parent / "public/phones/under-15000/oppo-a6x-5g/index.html").read_text(encoding="utf-8")
        page = re.sub(r'<section class="cw-faqs" id="buyer-questions">.*?</section>', "", page, flags=re.S)  # names other phones with their own prices
        prices = page.split('id="india-price-availability"', 1)[1].split("</section>", 1)[0]
        table = prices.split("</table>", 1)[0]
        self.assertNotIn("₹", table)
        self.assertNotIn("No matching price verified", table)
        rows = table.split("<tbody>", 1)[1].split("</tr>")
        for row, variant, links in zip(rows, ("4 GB + 64 GB", "4 GB + 128 GB", "6 GB + 128 GB"), (
            ("B0HRPPWP4L", "B0HRQ5FWTF"), ("5011110388",), ("B0G3XH5M9M", "319723"),
        )):
            self.assertIn(variant, row)
            for link in links:
                self.assertIn(link, row)
        for amount in ("₹17,680", "₹17,999"):
            self.assertNotIn(amount, page)
        self.assertNotIn("₹26,999", prices, "No manual Amazon amount in the legacy store block")
        self.assertNotIn("Dated Amazon store prices", page)
        self.assertIn("Check the exact variant at the store:", prices)
        self.assertIn("total at checkout before buying", prices)
        self.assertEqual(prices.count("tag=guru07cc-21"), 3)
        self.assertNotIn("₹12,999", page, "Do not show a market reference without a dated exact store variant")
        detail = page.split('id="source-linked-specs"', 1)[1].split("</div>\n<p>", 1)[0]
        for label in ("Display", "Chipset", "GPU", "Memory and storage", "Rear camera", "Front camera",
                      "Battery", "Charging", "Network", "Connectivity", "Audio", "Unlocking",
                      "Sensors and positioning", "OS", "Weight", "Dimensions", "Colours",
                      "Touch sampling", "Screen-to-body ratio"):
            self.assertIn(f"<dt>{label}</dt><dd>", detail)
        self.assertNotIn("croma.com", detail, "Prefer maker specs; retain Croma only as a store link")
        comparison = page.split('id="buyer-comparison"', 1)[1].split("</section>", 1)[0]
        self.assertIn("/phones/under-15000/realme-14x-5g/", comparison)
        self.assertIn("/phones/under-15000/moto-g45-5g/", comparison)
        self.assertNotIn("₹", comparison, "Rival prices belong on the rival pages")
        practical = page.split('id="box-and-protection"', 1)[1].split("</section>", 1)[0]
        for label in ("Box contents", "Software updates", "Dust and water"):
            self.assertIn(f"<dt>{label}</dt><dd>", practical)
        self.assertIn("Search Flipkart for OPPO A6x 5G", prices)
        self.assertNotIn('"@type": "Offer"', page)

    def test_moto_g37_power_variant_links_do_not_inherit_the_old_price(self):
        path = Path(__file__).parent / "public/phones/under-15000/moto-g37-power/index.html"
        page = path.read_text(encoding="utf-8")
        prices = page.split('id="india-price-availability"', 1)[1].split("</section>", 1)[0]
        table = prices.split("</table>", 1)[0]
        rows = table.split("<tbody>", 1)[1].split("</tr>")
        for row, variant, links in zip(rows, ("4 GB + 64 GB", "4 GB + 128 GB", "8 GB + 128 GB"), (
            ("itmde5e2403ff964",), ("itm30e95f8678f47",), ("itme156c3f7d6280", "B0H2X3K2BP"),
        )):
            self.assertIn(variant, row)
            for link in links:
                self.assertIn(link, row)
        self.assertNotIn("₹", table)
        self.assertNotIn("₹14,499", prices, "Omit a market reference without an exact variant and store")
        self.assertIn("cw-final-highlights", page)
        self.assertLess(page.index('id="buyer-verdict"'), page.index('id="prices"'))
        self.assertIn("not a second camera", page)
        self.assertIn("30 W charging limit", page)
        self.assertIn("33 W included adapter", page)
        detail = page.split('id="source-linked-specs"', 1)[1].split("</details>", 1)[0]
        self.assertEqual(detail.count('<th scope="row">'), 22)
        self.assertNotIn('"@type": "Offer"', page)

    def test_mivi_variant_links_are_separate_from_the_dated_market_reference(self):
        from re import findall
        path = Path(__file__).parent / "public/phones/under-15000/mivi-one-5g/index.html"
        page = path.read_text(encoding="utf-8")
        prices = page.split('id="india-price-availability"', 1)[1].split("</section>", 1)[0]
        rows = findall(r'<tr><th scope="row">([^<]+)</th><td><a [^>]+href="([^"]+)"[^>]*>([^<]+)</a>', prices)
        self.assertEqual([(variant, href.rsplit("/", 1)[-1], label) for variant, href, label in rows], [
            ("4 GB + 128 GB", "itm596121720eed0", "Check Flipkart · Green"),
            ("6 GB + 128 GB", "itm85a0ca1efac46", "Check Flipkart · Dark Blue"),
            ("8 GB + 128 GB", "itmc4fe391b356ab", "Check Flipkart · Dark Blue"),
        ])
        self.assertNotIn("₹", prices.split("</table>", 1)[0])
        self.assertNotIn("₹14,999", prices, "Omit a market reference without an exact variant and store")
        self.assertIn("cw-final-highlights", page)
        self.assertLess(page.index('id="buyer-verdict"'), page.index('id="prices"'))
        detail = page.split('id="source-linked-specs"', 1)[1].split("</details>", 1)[0]
        self.assertEqual(detail.count('<th scope="row">'), 22)
        self.assertNotIn('"@type": "Offer"', page)

    def test_poco_x6_neo_price_first_retains_only_exact_old_astral_black_observation(self):
        import re
        from python.india_18_budget_phone_audit import _detail
        audit = load_audit()
        model = next(m for m in audit["models"] if m["slug"] == "poco-x6-neo-5g")
        self.assertTrue(poco_x6_neo_price_first_supported(model, audit["date_ist"]))
        page = (Path(__file__).parent / "public/phones/under-15000/poco-x6-neo-5g/index.html").read_text()
        ids = ("buyer-verdict", "india-price-availability", "bank-offers", "specs", "buyer-comparison", "buyer-faqs")
        positions = [page.index(f'id="{key}"') for key in ids]
        self.assertEqual(positions, sorted(positions))
        self.assertNotIn(AUDIT_IMAGE, page)
        for wanted in ("2312FRAFDI", "₹13,880", "2026-12-05", "out of stock at that check",
                       "175 g handset", "33 W charger", "1080p at 30 fps", "12 GB + 256 GB",
                       'id="india-phone-evidence-audit"', '/p/itm92b6e8a77371b'):
            self.assertIn(wanted, page)
        prices = page.split('id="india-price-availability"', 1)[1].split('id="bank-offers"', 1)[0]
        listings, history = prices.split('id="x6neo-recorded-prices"', 1)
        for token in ("itm62ea93415afb4", "itm92b6e8a77371b", "Check 8/128 GB on Flipkart", "Check 12/256 GB on Flipkart"):
            self.assertIn(token, listings)
        for token in ("₹13,880", "Recorded prices, not live offers", "There is no saved 12/256 GB price", 'id="x6neo-launch-prices"'):
            self.assertIn(token, history)
        self.assertNotIn("Amazon price", listings)
        self.assertNotIn("₹13,880", listings)
        self.assertNotIn("Box contents not verified for this India pack", page)
        self.assertNotIn('"@type": "Offer"', page)
        self.assertFalse(poco_x6_neo_price_first_supported(model, "2026-12-15"))
        for wrong in (dict(model, exact_variant="8/128 Horizon Blue (2312FRAFDI)"),
                      dict(model, listing=model["listing"]+"?other-variant"),
                      dict(model, observed_inr=24999)):
            self.assertFalse(poco_x6_neo_price_first_supported(wrong, audit["date_ist"]))
            self.assertNotIn('id="price-first-specs"', _detail(wrong, audit["date_ist"]))

    def test_realme_p1_price_first_only_uses_exact_dated_feather_blue(self):
        import re
        from python.india_18_budget_phone_audit import _detail
        audit = load_audit()
        model = next(m for m in audit["models"] if m["slug"] == "realme-p1-5g")
        observation = listing_observation("realme-p1-5g")
        page = (Path(__file__).parent / "public/phones/under-15000/realme-p1-5g/index.html").read_text()
        if not realme_p1_price_first_supported(model, observation):
            self.assertNotIn('id="price-first-specs"', page)
            return
        self.assertEqual(re.findall(r'<section id="([^"]+)"><h2>', page), [
            "buyer-verdict", "india-price-availability", "bank-offers", "specs", "buyer-comparison",
        ])
        for expected in ("₹13,999", "2026-12-20", "RMX3870", "5,000 mAh typical",
                         "does not state the adapter’s wattage", "shared tray and up to 2 TB", "Dynamic RAM uses storage"):
            self.assertIn(expected, page)
        price_section = page.split('id="india-price-availability"', 1)[1].split("</section>", 1)[0]
        price_table = price_section.split("</table>", 1)[0]
        self.assertNotIn("₹13,999", price_table)
        self.assertIn("itmae4447062b5b5", price_table)
        self.assertIn("itm855b3041eb227", price_table)
        self.assertIn("Search on Amazon", price_table)
        self.assertIn('id="recorded-price"', price_section)
        self.assertIn('<time datetime="2026-12-20">', price_section)
        self.assertEqual(price_section.count("₹13,999"), 1)
        self.assertIn("This is not the current price", price_section)
        self.assertNotIn("4,880 mAh rated", page, "Do not display a rated capacity absent from the India manufacturer and exact variant listing")
        self.assertIn('realme-14x-5g/#prices', page)
        self.assertIn('poco-m7-pro-5g/#india-price-availability', page)
        self.assertNotIn('2026-12-05', page)
        self.assertNotIn('"@type": "Offer"', page)
        self.assertFalse(realme_p1_price_first_supported(model, ("8 GB / 256 GB", *observation[1:])))
        self.assertFalse(realme_p1_price_first_supported(model, None))
        wrong = dict(model, exact_variant="6/128 Peacock Green (RMX3870)")
        self.assertNotIn('id="price-first-specs"', _detail(wrong, audit["date_ist"]))

    def test_note_40_price_first_separates_wireless_and_box_evidence(self):
        import re
        from python.india_18_budget_phone_audit import _detail
        audit = load_audit()
        model = next(m for m in audit["models"] if m["slug"] == "infinix-note-40-5g")
        page = (Path(__file__).parent / "public/phones/under-15000/infinix-note-40-5g/index.html").read_text()
        if not note_40_price_first_supported(model, audit["date_ist"]):
            self.assertNotIn('id="price-first-specs"', page)
            return
        ids = ("buyer-verdict", "india-price-availability", "bank-offers", "specs", "buyer-comparison", "buyer-faqs")
        positions = [page.index(f'id="{key}"') for key in ids]
        self.assertEqual(positions, sorted(positions))
        self.assertNotIn(AUDIT_IMAGE, page)
        for expected in ("₹17,999", "₹19,999", "2026-12-05", "Notify me", "X6852", "X6838",
                         "15 W wireless", "33 W wired", "Colour not recorded.",
                         "Check price on Flipkart", "Search on Amazon", 'datetime="2024-06-21"',
                         'datetime="2024-06-26"', "This is not the current price.",
                         "Adapter wattage is not listed", "a wireless charging pad is not listed"):
            self.assertIn(expected, page)
        self.assertLess(page.index('id="india-price-availability"'), page.index("₹17,999"))
        self.assertEqual(page.count("₹17,999"), 1)
        self.assertEqual(page.count("Check today’s price at retailers"), 3)
        self.assertNotIn("See dated records above", page)
        self.assertNotIn('"@type": "Offer"', page)
        for changes in ({"observed_inr": 14999}, {"exact_variant": "8/256 Titan Gold"},
                        {"checkout_pin_verified": True}, {"listing_notes": ""}, {"secondary_listing": ""}):
            edited = dict(model, **changes)
            self.assertFalse(note_40_price_first_supported(edited, audit["date_ist"]))
            self.assertNotIn('id="price-first-specs"', _detail(edited, audit["date_ist"]))

    def test_note_40x_price_first_preserves_exact_india_history(self):
        import re
        from python.india_18_budget_phone_audit import _detail
        audit = load_audit()
        model = next(m for m in audit["models"] if m["slug"] == "infinix-note-40x-5g")
        page = (Path(__file__).parent / "public/phones/under-15000/infinix-note-40x-5g/index.html").read_text()
        if not note_40x_price_first_supported(model, audit["date_ist"]):
            self.assertNotIn('id="price-first-specs"', page)
            return
        ids = ("buyer-verdict", "india-price-availability", "bank-offers", "specs", "buyer-comparison", "buyer-faqs")
        values = [page.index(f'id="{name}"') for name in ids]
        self.assertEqual(values, sorted(values))
        self.assertNotIn(AUDIT_IMAGE, page)
        for expected in ("₹12,999", "₹13,749", "2026-12-05", "X6838", "X6852",
                         "15 W wireless charging", "adapter without a wattage", "Check price on Flipkart",
                         "Search on Amazon", "not live offers", "These are not current prices.",
                         'datetime="2024-08-05"', 'datetime="2024-08-09"',
                         "The Starlit Black 8/256 GB pack is not confirmed", "X6838"):
            self.assertIn(expected, page)
        self.assertNotIn("108 MP main with OIS", page)
        self.assertLess(page.index('id="india-price-availability"'), page.index("₹12,999"))
        self.assertEqual(page.count("₹12,999"), 1)
        self.assertEqual(page.count("₹13,749"), 1)
        self.assertEqual(page.count("Check today’s price at retailers"), 3)
        self.assertNotIn("See dated records above", page)
        self.assertNotIn('"@type": "Offer"', page)
        for override in ({"observed_inr": 15999}, {"exact_variant": "8/256 Blue"},
                         {"availability": "In stock"}, {"checkout_pin_verified": True}, {"listing": ""}):
            edited = dict(model, **override)
            self.assertFalse(note_40x_price_first_supported(edited, audit["date_ist"]))
            self.assertNotIn('id="price-first-specs"', _detail(edited, audit["date_ist"]))
        self.assertFalse(note_40x_price_first_supported(model, "2026-12-15"))

    def test_g45_price_first_uses_verified_variant_and_distinct_charging_ratings(self):
        from re import findall
        model = next(m for m in load_audit()["models"] if m["slug"] == "moto-g45-5g")
        obs = listing_observation("moto-g45-5g")
        self.assertTrue(moto_g45_price_first_supported(model, obs))
        self.assertFalse(moto_g45_price_first_supported(model, ("4 GB / 128 GB · Viva Magenta", *obs[1:])))
        page = (Path(__file__).parent / "public/phones/under-15000/moto-g45-5g/index.html").read_text()
        self.assertEqual(findall(r'<section id="([^"]+)"><h2>', page), [
            "buyer-verdict", "india-price-availability", "bank-offers", "specs", "buyer-comparison",
        ])
        for text in ("₹11,999", "2026-12-20", "Brilliant Green", "20 W box adapter",
                     "18 W phone input", "Smart Connect for 8 GB only", "tilted dripping water"):
            self.assertIn(text, page)
        area = page.split('id="india-price-availability"', 1)[1].split("</section>", 1)[0]
        self.assertEqual(area.count("₹11,999"), 1)
        table = area.split("</table>", 1)[0]
        self.assertIn("4 GB + 128 GB · Viva Magenta", table)
        self.assertIn("8 GB + 128 GB · Brilliant Green", table)
        self.assertEqual(table.count("Check price on Flipkart"), 2)
        self.assertNotIn("₹", table)
        self.assertIn("Earlier Flipkart store price ★", area)
        self.assertIn("Historical launch prices ★", area)
        self.assertIn("20 Dec 2026 IST", area)
        self.assertNotIn("2026-12-05", page)
        self.assertNotIn('"@type": "Offer"', page)
        self.assertNotIn("india-budget-audit-3d.webp", page)
        self.assertNotIn("not a photo of this model", page)
        self.assertIn("PB3W0009IN / PB3W0002IN", page)
        self.assertIn("Search Amazon for Moto G45 5G", page)
        self.assertLess(area.index("Search Amazon for Moto G45 5G"), area.index("₹11,999"))
        self.assertIn('id="g45-ownership"', page)
        faq = page.split('id="buyer-faqs"', 1)[1].split("</div>", 1)[0]
        self.assertEqual(faq.count("<summary>"), 5)
        self.assertIn("doesn't guarantee coverage", faq)

    def test_a16_dated_oos_record_and_india_sku_specific_updates(self):
        from re import findall
        from python.india_18_budget_phone_audit import _detail
        audit = load_audit()
        model = next(m for m in audit["models"] if m["slug"] == "samsung-galaxy-a16-5g")
        page = (Path(__file__).parent / "public/phones/under-15000/samsung-galaxy-a16-5g/index.html").read_text()
        if not galaxy_a16_price_first_supported(model, audit["date_ist"]):
            self.assertNotIn('id="price-first-specs"', page)
            return
        ids = ("buyer-verdict", "india-price-availability", "bank-offers", "specs", "buyer-comparison", "buyer-faqs")
        values = [page.index(f'id="{name}"') for name in ids]
        self.assertEqual(values, sorted(values))
        self.assertNotIn(AUDIT_IMAGE, page)
        for text in ("₹13,047", "2026-12-05", "out of stock", "31 October 2030", "30 September 2030",
                     "the 25 W wall charger is sold separately", "No checkout PIN was verified"):
            self.assertIn(text, page)
        prices = page.split('id="india-price-availability"', 1)[1].split('id="bank-offers"', 1)[0]
        current, archive = prices.split('<details id="a16-saved-store-price">', 1)
        for token in ("Check price on Flipkart", "sm-a166plghins/buy/", "sm-a166pzdiins/buy/"):
            self.assertIn(token, current)
        for amount in ("₹13,047", "₹18,999", "₹21,999"):
            self.assertNotIn(amount, current)
            self.assertIn(amount, archive)
        self.assertIn("Not a current offer.", archive)
        self.assertEqual(page.count(">Check today’s store price</a>"), 3)
        for variant in ("sm-a166plgbins/", "sm-a166plghins/"):
            self.assertIn(variant, page)
        self.assertNotIn('"@type": "Offer"', page)
        for delta in ({"availability": "In stock"}, {"observed_inr": 12999}, {"exact_variant": "8/128 Light Green"}):
            changed = dict(model, **delta)
            self.assertFalse(galaxy_a16_price_first_supported(changed, audit["date_ist"]))
            self.assertNotIn('id="price-first-specs"', _detail(changed, audit["date_ist"]))

    def test_pova_curve_buyer_order_and_selector_caveat(self):
        from re import findall
        audit = load_audit()
        model = next(m for m in audit["models"] if m["slug"] == "tecno-pova-curve-5g")
        page = (Path(__file__).parent / "public/phones/under-15000/tecno-pova-curve-5g/index.html").read_text()
        if not tecno_pova_curve_price_first_supported(model, audit["date_ist"]):
            self.assertNotIn('id="price-first-specs"', page)
            return
        ids = ("buyer-verdict", "india-price-availability", "bank-offers", "specs", "buyer-comparison", "buyer-faqs")
        values = [page.index(f'id="{name}"') for name in ids]
        self.assertEqual(values, sorted(values))
        self.assertNotIn(AUDIT_IMAGE, page)
        for text in ("2026-12-05", "Magic Silver, 8 GB / 256 GB", "Charger not confirmed for Neon Cyan",
                     "No checkout PIN was verified", "Up to 144 Hz refresh", "IP64"):
            self.assertIn(text, page)
        for rival in ("poco-m7-pro-5g", "iqoo-z10x-5g"):
            self.assertIn(f'href="{HUB}{rival}/"', page)
        availability = page.split('id="india-price-availability"', 1)[1].split("</section>", 1)[0]
        links = availability.split("</table>", 1)[0]
        self.assertIn('6 GB + 128 GB · Neon Cyan', links)
        self.assertIn('Choose variant on Flipkart', links)
        self.assertIn('8 GB + 128 GB · Magic Silver', links)
        self.assertIn('/dp/B0F79ZX5XG', links)
        self.assertNotIn('B0F79GXPG2', page)
        self.assertNotIn('₹', links)
        self.assertIn('Earlier Flipkart listing check ★', availability)
        self.assertIn('Historical launch prices ★', availability)
        self.assertIn('5 Dec 2026 IST', availability)
        for rival in ("poco-m7-pro-5g", "iqoo-z10x-5g"):
            self.assertIn(f'href="{HUB}{rival}/#india-price-availability"', page)
        self.assertNotIn('₹14,999', page)
        self.assertNotIn('"@type": "Offer"', page)

    def test_pova_curve_new_retail_record_uses_existing_fallback(self):
        from python.india_18_budget_phone_audit import _detail
        model = next(m for m in load_audit()["models"] if m["slug"] == "tecno-pova-curve-5g")
        for patch, date in (({"observed_inr": 14000}, "2026-12-05"), ({}, "2026-12-15"),
                            ({"exact_variant": "8/256 Magic Silver"}, "2026-12-05"),
                            ({"listing": "https://example.com/"}, "2026-12-05")):
            with self.subTest(patch=patch, date=date):
                changed = dict(model, **patch)
                self.assertFalse(tecno_pova_curve_price_first_supported(changed, date))
                self.assertNotIn('id="price-first-specs"', _detail(changed, date))

    def test_m36_prices_and_buyer_evidence_are_model_scoped(self):
        audit = load_audit()
        model = next(m for m in audit["models"] if m["slug"] == "samsung-galaxy-m36-5g")
        page = (Path(__file__).parent / "public/phones/under-15000/samsung-galaxy-m36-5g/index.html").read_text()
        if not galaxy_m36_price_first_supported(model, audit["date_ist"]):
            self.assertNotIn('id="price-first-specs"', page)
            return
        sections = ("buyer-verdict", "india-price-availability", "bank-offers", "specs", "buyer-comparison", "buyer-faqs")
        offsets = [page.index(f'id="{key}"') for key in sections]
        self.assertEqual(offsets, sorted(offsets))
        for text in ("₹23,999", "2026-12-05", "not today's price", "31 December 2031",
                     "25 W wall adapter is sold separately", "4,905 mAh rated", "No checkout PIN was verified"):
            self.assertIn(text, page)
        for rival in ("samsung-galaxy-m35-5g", "poco-m7-pro-5g"):
            self.assertIn(f'href="{HUB}{rival}/"', page)
        links = page.split('id="india-price-availability"', 1)[1].split('id="m36-saved-store-price"', 1)[0]
        for exact in ("itm1e7be51802033", "B0FDB9H277", "mpqw4w-10129084", "sm-m366blggins/buy/"):
            self.assertIn(exact, links)
        self.assertNotIn("₹23,999", links)
        self.assertIn('id="m36-launch-prices"><summary>Historical launch prices ★', page)
        self.assertIn('href="/phones/under-15000/samsung-galaxy-m35-5g/#india-price-availability"', page)
        self.assertNotIn("Checked observation:", page)

    def test_m36_revised_listing_uses_safe_fallback(self):
        from python.india_18_budget_phone_audit import _detail
        model = next(m for m in load_audit()["models"] if m["slug"] == "samsung-galaxy-m36-5g")
        for patch in ({"exact_variant": "6/128 Velvet Black"}, {"listing": "https://example.com"},
                      {"observed_inr": 8999}):
            with self.subTest(patch=patch):
                changed = dict(model, **patch)
                self.assertFalse(galaxy_m36_price_first_supported(changed, "2026-12-05"))
                self.assertNotIn('id="price-first-specs"', _detail(changed, "2026-12-05"))

    def test_redmi_15_stays_over_budget_and_separates_power_directions(self):
        page = (Path(__file__).parent / "public/phones/under-15000/redmi-15-5g/index.html").read_text(encoding="utf-8")
        audit = load_audit()
        model = next(m for m in audit["models"] if m["slug"] == "redmi-15-5g")
        if not redmi_15_price_first_supported(model, audit["date_ist"]):
            self.assertNotIn('id="price-first-specs"', page)
            return
        for text in ('₹21,995', '₹26,441', '₹14,999', '2026-12-05', '33 W in-box charger',
                     '18 W refers to reverse charging', '8 GB / 128 GB was reported at launch'):
            self.assertIn(text, page)
        self.assertEqual(page.count('id="box-and-protection"'), 1)
        variants = page.split('id="india-price-availability"', 1)[1].split('</section>', 1)[0]
        table, archived = variants.split('id="recorded-price"', 1)
        self.assertIn("mev4jf-9347780", table)
        self.assertIn("mev4pr-9347782", table)
        self.assertIn("Open the Flipkart variant selector", table)
        self.assertNotIn("₹21,995", table)
        self.assertNotIn("₹26,441", table)
        self.assertIn("₹21,995", archived)
        self.assertIn("₹26,441", archived)

    def test_redmi_15_revised_retail_record_falls_back_without_breaking_build(self):
        from copy import deepcopy
        from python.india_18_budget_phone_audit import _detail
        model = deepcopy(next(m for m in load_audit()["models"] if m["slug"] == "redmi-15-5g"))
        for variant, stamp in (("8/256 Midnight Black", "2026-12-05"),
                               (model["exact_variant"], "2026-12-14")):
            with self.subTest(variant=variant, date=stamp):
                model["exact_variant"] = variant
                self.assertFalse(redmi_15_price_first_supported(model, stamp))
                self.assertNotIn('id="price-first-specs"', _detail(model, stamp))

    def test_redmi_15c_price_first_does_not_relabel_recorded_prices(self):
        page = (Path(__file__).parent / "public/phones/under-15000/redmi-15c-5g/index.html").read_text(encoding="utf-8")
        prices = page.split('id="india-price-availability"', 1)[1].split('</section>', 1)[0]
        table = prices.split('</table>', 1)[0]
        saved = prices.split('id="redmi-15c-saved-prices"', 1)[1].split('</details>', 1)[0]
        self.assertEqual(table.count('<td>128 GB</td>'), 3)
        self.assertNotIn("₹", table)
        self.assertNotIn("No exact price verified", prices)
        for record in ("Dusk Purple: ₹17,263", "Midnight Black: ₹20,185", "Moonlight Blue: ₹20,334"):
            self.assertIn(record, saved)
            self.assertEqual(page.count(record), 1)
        self.assertIn('datetime="2026-12-05"', saved)
        self.assertIn("above ₹15,000", saved)
        self.assertIn("not current checkout prices", saved)
        self.assertIn("Launch prices are not current offers", prices)
        self.assertIn("Check price on Flipkart", page)
        self.assertNotIn("Prime Edition on Amazon", page)
        self.assertIn("up to 1 TB", page)
        self.assertEqual(page.count('id="box-and-protection"'), 1)

    def test_virat_v1_price_first_keeps_base_and_pro_evidence_separate(self):
        from re import findall
        path = Path(__file__).parent / "public/phones/under-15000/lava-virat-v1-5g/index.html"
        page = path.read_text(encoding="utf-8")
        ids = ["buyer-verdict", "india-price-availability", "bank-offers", "specs", "buyer-comparison", "buyer-faqs"]
        positions = [page.index(f'id="{name}"') for name in ids]
        self.assertEqual(positions, sorted(positions))
        for value in ("LXX528", "itm11c9a497c9644", "itm3ccc431ccf8aa", "₹12,999", "₹13,999",
                      "not confirmed checkout prices", "10 W", "18 W", "up to 2.3 GHz",
                      "does not state the adapter wattage", "Full India specifications by category"):
            self.assertIn(value, page)
        self.assertIn('href="/phones/under-15000/lava-virat-v1-pro-5g/"', page)
        self.assertLess(page.index('id="before-you-pay"'), page.index('id="box-and-protection"'))
        prices = page.split('id="india-price-availability"', 1)[1].split("</section>", 1)[0]
        self.assertIn("itm371b7f48b3eb1", prices.split("</tr>")[1])
        self.assertIn("itm11c9a497c9644", prices.split("</tr>")[2])
        self.assertLess(prices.index("itm371b7f48b3eb1"), prices.index("₹12,999"))
        self.assertEqual(prices.count("₹13,999"), 1)
        self.assertIn("These are not current prices.", prices)

    def test_virat_shopper_panel_does_not_claim_unverified_market_data(self):
        path = Path(__file__).parent / "public/phones/under-15000/lava-virat-v1-5g/index.html"
        page = path.read_text(encoding="utf-8")
        panel = page.split('id="bank-offers"', 1)[1].split("</section>", 1)[0]
        for entry in ("itm371b7f48b3eb1", "itm11c9a497c9644", "Search Amazon India for LXX528", "No exact match verified here"):
            self.assertIn(entry, panel)
        self.assertNotIn("₹", panel)
        self.assertNotIn("aggregateRating", page)
        self.assertIn("dedicated memory-card slot", page)
        self.assertIn("six months for in-box accessories", page)
        self.assertIn("n1/n3/n5/n8/n28/n40/n77/n78", page)
        self.assertIn("https://www.lavamobiles.com/smartphones/virat-v1-5g", page)

    def test_z9x_price_first_keeps_variants_and_manufacturer_pack_separate(self):
        from re import findall
        path = Path(__file__).parent / "public/phones/under-15000/iqoo-z9x-5g/index.html"
        page = path.read_text(encoding="utf-8")
        ids = ("buyer-verdict", "india-price-availability", "bank-offers", "specs", "buyer-comparison", "buyer-faqs")
        values = [page.index(f'id="{name}"') for name in ids]
        self.assertEqual(values, sorted(values))
        self.assertNotIn(AUDIT_IMAGE, page)
        self.assertIn("Storm Grey 4/128 GB", page)
        self.assertIn('<time datetime="2026-12-05">', page)
        self.assertIn("out of stock in the dated check", page)
        self.assertIn("All three India RAM options come with 128 GB", page)
        self.assertIn("vivo standard charger supporting up to 44 W", page)
        self.assertIn("not a checked pack from a specific seller", page)
        prices = page.split('id="india-price-availability"', 1)[1].split("</section>", 1)[0]
        self.assertEqual(prices.count('>5 Dec 2026 IST</time>'), 1)
        self.assertEqual(prices.count('₹17,999'), 1)
        self.assertEqual(prices.count('₹11,999'), 1)
        self.assertIn("★ Historical launch prices", prices)
        self.assertIn("skuId=8275", prices)
        self.assertIn('href="https://shop.iqoo.com/in/product/2055"', prices)
        self.assertIn("without accessories", prices)
        self.assertNotIn("Amazon price</th>", prices)
        self.assertIn("Full India specifications by category", page)
        self.assertLess(page.index('id="buyer-comparison"'), page.index('id="box-and-protection"'))

    def test_m35_price_first_keeps_price_and_pack_provenance(self):
        from re import findall
        path = Path(__file__).parent / "public/phones/under-15000/samsung-galaxy-m35-5g/index.html"
        page = path.read_text(encoding="utf-8")
        ids = ("buyer-verdict", "india-price-availability", "bank-offers", "specs", "buyer-comparison", "buyer-faqs")
        values = [page.index(f'id="{name}"') for name in ids]
        self.assertEqual(values, sorted(values))
        self.assertNotIn(AUDIT_IMAGE, page)
        self.assertIn("SM-M356BZABINS", page)
        links = page.split('id="india-price-availability"', 1)[1].split('id="m35-saved-store-price"', 1)[0]
        self.assertIn("itm24a2a82cf1782", links)
        self.assertIn("itme75c2fc428d00", links)
        self.assertIn("sm-m356bdbgins/buy/", links)
        self.assertNotIn("TWO SHADES OF BLACK", links)
        self.assertIn('id="m35-launch-prices"><summary>Historical launch prices ★', page)
        self.assertIn('href="/phones/under-15000/poco-m7-pro-5g/#india-price-availability"', page)
        self.assertIn('<time datetime="2026-12-05">', page)
        self.assertIn("not today's price or a checkout quote", page)
        self.assertIn("25 W wall adapter is sold separately", page)
        self.assertIn("Full India specifications by category", page)
        self.assertLess(page.index('id="buyer-comparison"'), page.index('id="box-and-protection"'))
        self.assertIn('href="/phones/under-15000/samsung-galaxy-m36-5g/"', page)
        self.assertIn('href="/phones/under-15000/poco-m7-pro-5g/"', page)

    def test_exact_availability_and_budget_buckets(self):
        audit = load_audit()
        validate_audit(audit)
        by_slug = {m["slug"]: m for m in audit["models"]}
        self.assertEqual({m["slug"] for m in audit["models"] if bucket(m) == "delivery_signal"},
                         {"poco-m7-5g", "poco-m7-pro-5g", "moto-g45-5g", "realme-p1-5g"})
        self.assertEqual(bucket(by_slug["lava-virat-v1-5g"]), "pin_pending")
        self.assertIn("not independently confirmed for 4/64", by_slug["lava-virat-v1-5g"]["listing_notes"])
        self.assertEqual(bucket(by_slug["redmi-15-5g"]), "over_budget")
        self.assertEqual(bucket(by_slug["samsung-galaxy-a16-5g"]), "unavailable")
        self.assertFalse(any(bucket(m) == "verified_in_budget" for m in audit["models"]))

    def test_dated_availability_wording_does_not_claim_scarcity(self):
        self.assertEqual(_availability_text("Limited stock displayed"), "Retailer inventory signal displayed")
        self.assertEqual(_availability_text("Delivery shown"), "Delivery shown")
        self.assertEqual(_listing_note("Seller showed 2 left with 8 Dec delivery."),
                         "Seller showed an inventory signal with 8 Dec delivery.")

    def test_listing_sources_are_not_misattributed_to_maker_marketing_page(self):
        by_slug = {m["slug"]: m for m in load_audit()["models"]}
        for slug, field in (("lava-virat-v1-5g", "build_and_sensors"),
                            ("poco-m7-5g", "memory"),
                            ("infinix-note-40x-5g", "rear_camera_description"),
                            ("infinix-note-40x-5g", "build_and_sensors")):
            with self.subTest(slug=slug, field=field):
                model = by_slug[slug]
                self.assertEqual(_spec_sources(model, field)[0][0], model["listing"])
        self.assertGreater(len(_spec_sources(by_slug["tecno-pova-curve-5g"], "display")), 1)

    def test_all_audited_models_have_one_canonical_detail_and_visible_strength(self):
        root = Path(__file__).resolve().parent / "public"
        audit = load_audit()
        cards = json.loads((root / "data/india_18_budget_phone_research.json").read_text(encoding="utf-8"))
        models = {m["model_key"]: m for m in audit["models"]}
        hub = (root / HUB.strip("/") / "index.html").read_text(encoding="utf-8")
        sitemap = {n.text for n in ET.parse(root / "sitemap.xml").getroot().iter() if n.tag.endswith("}loc")}
        self.assertEqual(len({m["detail_url"] for m in cards["model_cards"]}), 18)
        self.assertEqual({m["model_key"] for m in cards["model_cards"]}, set(models))
        _ensure_visual_asset(root)
        self.assertNotIn(AUDIT_IMAGE, hub)
        self.assertNotIn(AUDIT_IMAGE_LABEL, hub)
        primary, audit_tail = hub.split('<details id="india-eighteen-audit" class="u15-market-audit">', 1)
        audit_html = audit_tail.split("</main>", 1)[0]
        self.assertIn("Extended market audit &amp; out-of-budget checks (18 models)", audit_html)
        self.assertEqual(audit_html.count('data-audit-state='), 18)
        self.assertEqual(audit_html.count('class="cw-u15-card-facts"'), 18)
        self.assertIn("Samsung Galaxy M35 5G", audit_html)
        self.assertNotIn("₹28,999", primary)
        self.assertIn("₹28,999", audit_html)
        self.assertNotIn("<script", audit_html)
        self.assertNotIn("Limited stock displayed", hub)
        compare = (root / HUB.strip("/") / "compare/index.html").read_text(encoding="utf-8")
        self.assertNotIn(AUDIT_IMAGE, compare)
        self.assertIn("Verified in-budget checkout (0)", hub)
        self.assertIn("with a delivery or stock signal (4)", hub)
        for card in cards["model_cards"]:
            route = card["detail_url"]
            with self.subTest(model=card["model_key"]):
                self.assertIn('href="' + route + '"', hub)
                self.assertTrue(card["specifications"]["standout_feature"]["value"])
                self.assertFalse(card["current_price_verified"])
                self.assertFalse(card["current_stock_verified"])
                self.assertFalse(card["purchase_eligible"])
                page = (root / route.strip("/") / "index.html").read_text(encoding="utf-8")
                priority = route.rstrip("/").rsplit("/", 1)[-1] in BUYER_FLOW
                redmi_15_price_first = card["model_key"] == "redmi|15 5g" and redmi_15_price_first_supported(
                    models[card["model_key"]], audit["date_ist"])
                galaxy_m36_price_first = card["model_key"] == "samsung|galaxy m36 5g" and galaxy_m36_price_first_supported(
                    models[card["model_key"]], audit["date_ist"])
                tecno_pova_price_first = tecno_pova_curve_price_first_supported(models[card["model_key"]], audit["date_ist"])
                galaxy_a16_price_first = galaxy_a16_price_first_supported(models[card["model_key"]], audit["date_ist"])
                moto_g45_price_first = moto_g45_price_first_supported(models[card["model_key"]], listing_observation("moto-g45-5g"))
                note_40_price_first = note_40_price_first_supported(models[card["model_key"]], audit["date_ist"])
                note_40x_price_first = note_40x_price_first_supported(models[card["model_key"]], audit["date_ist"])
                realme_p1_price_first = realme_p1_price_first_supported(models[card["model_key"]], listing_observation("realme-p1-5g"))
                poco_x6_neo_price_first = poco_x6_neo_price_first_supported(models[card["model_key"]], audit["date_ist"])
                if moto_g45_price_first:
                    hero = page.split('cw-final-g45', 1)[1].split("</section>", 1)[0]
                    self.assertIn('<strong>Verdict:</strong>', hero)
                    self.assertIn('class="cw-final-highlights"', hero)
                    self.assertIn('5,000 mAh', hero)
                    self.assertEqual(page.count('id="standout"'), 1)
                    self.assertNotIn(AUDIT_IMAGE, page)
                    self.assertNotIn(AUDIT_IMAGE_LABEL, page)
                elif card["model_key"] in {
                    "iqoo|z10x 5g", "cmf|phone 1", "samsung|galaxy m35 5g", "iqoo|z9x 5g",
                    "redmi|15c 5g", "redmi|15 5g", "samsung|galaxy m36 5g", "tecno|pova curve 5g",
                    "samsung|galaxy a16 5g", "infinix|note 40x 5g", "infinix|note 40 5g", "poco|x6 neo 5g",
                }:
                    hero = page.split('class="cw-final-section cw-final-overview"',1)[1].split("</section>",1)[0]
                    self.assertIn('<strong>Verdict:</strong>',hero)
                    self.assertEqual(page.count('id="standout"'),1)
                    self.assertIn('class="cw-final-highlights"',hero)
                    self.assertNotIn(AUDIT_IMAGE,page)
                    self.assertNotIn(AUDIT_IMAGE_LABEL,page)
                    self.assertLess(page.index('id="buyer-verdict"'),page.index('id="india-price-availability"'))
                    self.assertIn('id="buyer-faqs"',page)
                elif card["model_key"] in {"lava|virat v1 5g", "motorola|moto g34 5g"}:
                    hero = page.split('class="cw-final-section cw-final-overview"',1)[1].split("</section>",1)[0]
                    self.assertIn('<strong>Verdict:</strong>',hero)
                    self.assertIn('class="cw-final-highlights"',hero)
                    self.assertIn("LXX528" if card["model_key"].startswith("lava|") else "PB1V0002IN",hero)
                    self.assertNotIn(AUDIT_IMAGE,page)
                    self.assertNotIn(AUDIT_IMAGE_LABEL,page)
                    self.assertIn('id="box-and-protection"',page)
                    self.assertLess(page.index('id="buyer-verdict"'),page.index('id="buyer-comparison"'))
                elif card["model_key"] in {"realme|p1 5g", "poco|m7 5g", "poco|m7 pro"}:
                    hero = page.split('class="cw-final-section cw-final-overview"', 1)[1].split("</section>", 1)[0]
                    self.assertIn('<strong>Verdict:</strong>', hero)
                    self.assertIn('class="cw-final-highlights"', hero)
                    code = {"realme|p1 5g": "RMX3870", "poco|m7 5g": "MZB0JM4IN", "poco|m7 pro": "MZB0ICAIN"}[card["model_key"]]
                    self.assertIn(code, hero)
                    self.assertEqual(page.count('id="standout"'), 1)
                    self.assertNotIn(AUDIT_IMAGE, page)
                    self.assertNotIn(AUDIT_IMAGE_LABEL, page)
                    self.assertLess(page.index('id="buyer-verdict"'), page.index('id="india-price-availability"'))
                    self.assertIn("Search", page.split('id="india-price-availability"',1)[1].split('</section>',1)[0])
                    self.assertIn("In the box, updates and protection", page)
                else:
                    if priority and not (moto_g45_price_first or realme_p1_price_first):
                        self.assertNotIn("<strong>Standout feature:</strong>", page)
                        self.assertRegex(page, r"Skip or compare first if(?::|</h3>)")
                        self.assertIn("12-12", page)
                        self.assertNotIn("<strong>Checked observation:</strong>", page)
                        self.assertIn('aria-label="Breadcrumb"', page)
                        self.assertIn("protection <small>", page)
                        self.assertNotIn("Box contents not verified for this India pack", page)
                    elif poco_x6_neo_price_first or realme_p1_price_first or note_40_price_first or note_40x_price_first or moto_g45_price_first or galaxy_a16_price_first or tecno_pova_price_first or galaxy_m36_price_first or redmi_15_price_first or card["model_key"] in {"iqoo|z10x 5g", "cmf|phone 1", "samsung|galaxy m35 5g", "iqoo|z9x 5g", "lava|virat v1 5g", "redmi|15c 5g"}:
                        self.assertEqual(page.count('id="standout"'), 1)
                        self.assertIn('class="audit-phone-name-row audit-phone-name-detail">', page)
                        self.assertEqual(page.count(AUDIT_IMAGE_LABEL), 1)
                        self.assertIn(AUDIT_IMAGE_LABEL + "</p>", page)
                    else:
                        self.assertIn("Standout feature", page)
                    self.assertEqual(page.count('src="' + AUDIT_IMAGE + '"'), 1)
                    if not (poco_x6_neo_price_first or realme_p1_price_first or note_40_price_first or note_40x_price_first or moto_g45_price_first or galaxy_a16_price_first or tecno_pova_price_first or galaxy_m36_price_first or redmi_15_price_first) and card["model_key"] not in {"iqoo|z10x 5g", "poco|m7 5g", "poco|m7 pro", "cmf|phone 1", "samsung|galaxy m35 5g", "iqoo|z9x 5g", "lava|virat v1 5g", "redmi|15c 5g"}:
                        self.assertIn('class="audit-phone-name-row audit-phone-name-detail"><h1>', page)
                        self.assertIn(">" + AUDIT_IMAGE_LABEL + "</figcaption>", page)
                    elif card["model_key"] in {"poco|m7 5g", "poco|m7 pro"}:
                        self.assertIn('class="audit-phone-name-row audit-phone-name-detail">', page)
                        self.assertEqual(page.count('id="standout"'), 1)
                        self.assertEqual(page.count(AUDIT_IMAGE_LABEL), 1)
                        self.assertIn(AUDIT_IMAGE_LABEL + "</p>", page)
                    self.assertIn('alt="' + AUDIT_IMAGE_ALT + '" width="128" height="96" loading="eager"', page)
                self.assertNotIn('"image": "' + SITE + AUDIT_IMAGE + '"', page)
                if card["model_key"] == "samsung|galaxy m36 5g":
                    self.assertIn("As an Amazon Associate I earn from qualifying purchases", page)
                if card["model_key"] in {"samsung|galaxy m35 5g", "realme|p1 5g"}:
                    if card["model_key"] == "samsung|galaxy m35 5g":
                        self.assertIn("older reference", page)
                        self.assertIn("No checkout PIN was verified", page)
                    elif not priority:
                        self.assertIn("Retailer inventory signal displayed", page)
                    self.assertNotRegex(page.lower(), r"limited stock|\b(?:one|[12]) left\b")
                self.assertIn('href="' + models[card["model_key"]]["manufacturer"].replace("&", "&amp;") + '"', page)
                if note_40_price_first:
                    self.assertIn("Recorded prices, not live offers", page)
                    self.assertIn("Check the PIN-specific total", page)
                elif note_40x_price_first:
                    self.assertIn("not live offers", page)
                    self.assertIn("Check final price and availability for your PIN", page)
                else:
                    self.assertIn("not today’s price or a checkout quote" if moto_g45_price_first else ("were not verified at checkout" if priority else "No checkout PIN was verified"), page)
                if card["model_key"] == "poco|m7 pro":
                    variant_section = page.split('id="india-price-availability"', 1)[1].split('id="bank-offers"', 1)[0]
                    variant_table, dated = variant_section.split('id="m7pro-recorded-prices"', 1)
                    self.assertIn("Check 6/128 GB on Flipkart", variant_table)
                    self.assertIn("Check 8/256 GB on Flipkart", variant_table)
                    self.assertIn("itmf2e9e7e09f237", variant_table)
                    self.assertNotIn("Amazon price", variant_table)
                    self.assertNotIn("₹16,999", variant_table)
                    self.assertIn("Recorded Flipkart store prices, not live offers", dated)
                    self.assertIn("Older variant selector reference; above budget", dated)
                    self.assertIn('id="m7pro-launch-prices"', dated)
                self.assertIn("Historical launch price", page)
                self.assertNotIn('"@type": "Offer"', page)
                if "noindex,follow" not in page:
                    self.assertIn(SITE + route, sitemap)
                    self.assertEqual(inspect_url(root, SITE + route), "OK")
