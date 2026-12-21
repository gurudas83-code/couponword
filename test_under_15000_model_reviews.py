from copy import deepcopy
from html import escape
import re
import json
from pathlib import Path
import tempfile
import unittest
from urllib.parse import urlsplit

from python.under_15000_current_pages import COMPARISON_WEIGHTS, DATA, publish
from python.under_15000_review_search import MODEL_IDS, build_overlay, reviewed_budget_reference


class ReviewedBudgetPages(unittest.TestCase):
    def test_boltt_review_uses_field_level_provenance(self):
        data = json.loads(DATA.read_text(encoding="utf-8"))
        model = next(m for m in data["models"] if m["route"] == "boltt-ace-5g")
        self.assertEqual(len(model["specs"]), 22)
        self.assertEqual(model["specs"].keys(), model["spec_sources"].keys())
        self.assertIn("No model-specific IP rating", model["specs"]["Durability"])
        self.assertTrue(model["spec_sources"]["GPU"].startswith("https://www.unisoc.com/"))
        self.assertTrue(model["spec_sources"]["Box contents"].startswith("https://www.flipkart.com/"))
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "index.html").write_text("<body></body>")
            publish(root)
            folder = root / "phones/under-15000"
            detail = (folder / "boltt-ace-5g/index.html").read_text()
            compare = (folder / "compare/index.html").read_text()
            for markup in (detail, compare):
                self.assertIn(model["spec_sources"]["GPU"], markup)
                self.assertIn("Mali-G57 MC2 at 850 MHz", markup)
                self.assertIn("233 g", markup)
                self.assertIn("BGMP5G01", markup)
            self.assertNotIn("https://boltt.com/phones/ace-5g/", detail)
            sections = re.findall(r'<section class="review-box" id="([^"]+)"><h2>', detail)
            self.assertEqual(sections, ["prices", "bank-offers", "buyer-verdict", "specs", "buyer-comparison"])
            self.assertEqual(detail.count('<h2>'), 5)
            self.assertEqual(detail.count("<strong>Useful for:</strong>"), 1)
            spec_table = detail.split('id="price-first-specs"', 1)[1].split("</table>", 1)[0]
            self.assertEqual(spec_table.count("<tr"), 6)
            self.assertIn("/phones/under-15000/compare/#compare-boltt-ace-5g", detail)
            for item in ("₹13,999 · Lavender Bloom", "₹14,999 · Sky Blue", "₹15,999 · Arctic White",
                         "₹129 Protect Promise fee", "₹15,128", "not verified", "not confirmed",
                         "HI-846", "three Android OS upgrades", "EVO as 4G",
                         "Can I use two SIMs and a microSD card together?", "₹14,999 dated market reference"):
                self.assertIn(item, detail)
            for phrase in ("₹12,349", "₹13,299", "₹14,249", "TECHNICAL_RESEARCH", "NO_ACCEPTED_OBSERVATION"):
                self.assertNotIn(phrase, detail)
            self.assertIn("170 × 77.71 × 8.5 mm", compare)
            price = detail.split('id="prices"', 1)[1].split("</section>", 1)[0]
            self.assertEqual(price.count('<tr><th scope="row">'), 3)
            self.assertIn("Search on Amazon", price)
            self.assertIn('class="boltt-history"', price)
            self.assertIn('<time datetime="2026-12-05">5 Dec 2026</time>', price)
            self.assertNotIn("No matching listing verified", price)
            self.assertNotIn("Flipkart showed ₹13,999", detail)
            for href in ("#prices", "/phones/under-15000/moto-g45-5g/#india-price-availability",
                         "/phones/under-15000/iqoo-z10-lite-5g/#prices"):
                self.assertIn(f'href="{href}"', detail.split('id="buyer-comparison"', 1)[1])

    def test_comparison_has_linked_weights_for_every_exact_model(self):
        data = json.loads(DATA.read_text(encoding="utf-8"))
        weights = json.loads(COMPARISON_WEIGHTS.read_text(encoding="utf-8"))
        self.assertEqual(set(weights), {m["route"] for m in data["models"]})
        self.assertEqual(len(weights), 15)
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "index.html").write_text("<body></body>")
            publish(root)
            compare = (root / "phones/under-15000/compare/index.html").read_text()
            row = re.search(r"<tr><th>Weight</th>(.*?)</tr>", compare).group(1)
            self.assertEqual(row.count("<td>"), 15)
            self.assertNotIn("Not documented", row)
            self.assertIn("195.4 g", row)
            self.assertIn("198.9 g", row)
            for value, url in weights.values():
                self.assertIn(value, row)
                self.assertIn(url, row)

    def test_oppo_a6x_uses_exact_india_sources_for_all_22_fields(self):
        data = json.loads(DATA.read_text(encoding="utf-8"))
        model = next(m for m in data["models"] if m["route"] == "oppo-a6x-5g")
        self.assertEqual(len(model["specs"]), 22)
        self.assertEqual(model["specs"].keys(), model["spec_sources"].keys())
        self.assertIn("128 GB and up", model["specs"]["Support"])
        self.assertIn("India-specific", model["specs"]["Support"])
        self.assertEqual(model["spec_sources"]["Warranty"], "https://www.croma.com/a/p/319723")
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "index.html").write_text("<body></body>")
            publish(root)
            folder = root / "phones/under-15000"
            compare = (folder / "compare/index.html").read_text()
            detail = (folder / "oppo-a6x-5g/index.html").read_text()
            rows = [(key, re.findall(r"<td>(.*?)</td>", body, re.S))
                    for key, body in re.findall(r"<tr><th>([^<]+)</th>(.*?)</tr>", compare, re.S)
                    if key != "Specification"]
            self.assertEqual(len(rows), 22)
            oppo = "".join(cells[1] for _, cells in rows)
            self.assertNotIn("Not documented in reviewed OEM record", oppo)
            for page in [detail, oppo]:
                for value in ["CPH2823", "212 g", "166.6 × 78.5 × 8.6 mm", "1072 MHz", "12-month", "IP64", "LDAC"]:
                    self.assertIn(value, page)
            self.assertLess(detail.index('id="oppo-a6x-screen"'), detail.index("Source-linked India specifications"))
            self.assertIn("₹12,999 dated market reference", detail)
            from html import escape
            self.assertEqual(re.findall(r'<section class="review-box" id="([^"]+)"><h2>', detail),
                             ["prices", "bank-offers", "buyer-verdict", "specs", "buyer-comparison"])
            self.assertLess(detail.index("Check the exact variant at the store:"), detail.index('id="buyer-verdict"'))
            self.assertNotIn("₹17,680", detail)
            self.assertIn("₹12,999 dated market reference", detail)
            self.assertIn("total at checkout before buying", detail)
            quick = detail.split('id="price-first-specs"', 1)[1].split("</table>", 1)[0]
            self.assertEqual(quick.count('<th scope="row">'), 6)
            for label, value in model["specs"].items():
                self.assertIn(f'<th scope="row">{escape(label)}</th><td>{escape(value)} ', detail)
                self.assertIn(escape(model["spec_sources"][label], quote=True), detail)
            self.assertNotIn('class="spec-badges"', detail)
            self.assertIn("Do all RAM versions record rear 1080p video at 60 fps?", detail)
            self.assertIn("OPPO excludes the 4 GB RAM versions from 60 fps", detail)
            self.assertIn("<strong>Screen size:</strong> 6.75 inches (17.15 cm diagonal)", detail)
            self.assertIn("<strong>Resolution:</strong> 720 × 1570 pixels, HD+", detail)
            self.assertIn("<strong>Phone body:</strong> About 166.6 mm tall × 78.5 mm wide × 8.6 mm thick", detail)
            self.assertIn("720 × 1570 pixels (width × height, portrait)", oppo)
            self.assertNotIn("1570 × 720", detail)
            mivi = (folder / "mivi-one-5g/index.html").read_text()
            self.assertNotIn("https://boltt.com/phones/ace-5g/", mivi)

    def test_boltt_box_overlay_uses_active_manufacturer_evidence(self):
        from python.phone_box_protection import DATA as BOX_DATA, _block
        note = json.loads(BOX_DATA.read_text(encoding="utf-8"))["exact|boltt-ace-5g"]
        page = _block([], note, 0)
        self.assertIn('https://boltt.com/pages/compare', page)
        self.assertNotIn('https://boltt.com/phones/ace-5g/', page)

    def test_realme_14x_india_data_is_visible_in_comparison_and_detail(self):
        data = json.loads(DATA.read_text(encoding="utf-8"))
        model = next(m for m in data["models"] if m["route"] == "realme-14x-5g")
        self.assertEqual(len(model["specs"]), 22)
        self.assertEqual(model["specs"].keys(), model["spec_sources"].keys())
        self.assertIn("not a standing benefit", model["specs"]["Warranty"])
        self.assertIn("original India review", model["specs"]["Support"])
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "index.html").write_text("<body></body>")
            publish(root)
            p = root / "phones/under-15000"
            compare = (p / "compare/index.html").read_text()
            detail = (p / "realme-14x-5g/index.html").read_text()
            rows = [re.findall(r"<td>(.*?)</td>", body, re.S)
                    for key, body in re.findall(r"<tr><th>([^<]+)</th>(.*?)</tr>", compare, re.S)
                    if key != "Specification"]
            self.assertEqual(len(rows), 22)
            cells = "".join(row[2] for row in rows)
            self.assertNotIn("Not documented in reviewed OEM record", cells)
            for page in [detail, cells]:
                for value in ["RMX3940", "720 × 1604", "45 W", "165.7 mm", "197 g", "IP68 and IP69", "12-month", "Golden Glow"]:
                    self.assertIn(value, page)
            self.assertIn('id="realme-14x-screen"', detail)
            self.assertIn('id="realme-14x-body"', detail)
            self.assertEqual(detail.count("<h2>"), 5)
            self.assertEqual(detail.count('href="https://www.flipkart.com/realme-14x-5g-crystal-black-128-gb/p/itmb45ae2fd70ae9"'), 4)
            self.assertIn('<time datetime="2026-12-05">5 Dec 2026</time>', detail)
            price = detail.split('<section class="review-box" id="prices">', 1)[1].split('</section>', 1)[0]
            self.assertLess(price.index("Check price on Flipkart"), price.index("Earlier market reference"))
            self.assertIn("₹14,999 · 5 Dec 2026", price)
            self.assertEqual(detail.count("₹14,999"), 1)
            self.assertIn("not today’s checkout price", price)
            self.assertNotIn("Amazon price", price)
            self.assertIn('href="https://buy.realme.com/in/goods/732?from=storebanner"', price)
            self.assertIn('href="/phones/under-15000/realme-p1-5g/#india-price-availability"', detail)
            self.assertIn('href="/phones/under-15000/moto-g45-5g/#india-price-availability"', detail)
            self.assertIn("₹13,999 · Flipkart 6/128 GB · 12 Dec 2026", detail)
            self.assertIn("₹11,999 · Flipkart Brilliant Green 8/128 GB · 12 Dec 2026", detail)
            for label, value in model["specs"].items():
                expected = f'<th scope="row">{escape(label)}</th><td>{escape(value)} <a href="{escape(model["spec_sources"][label])}">'
                self.assertIn(expected, detail)

    def test_karbonn_rebel_exact_sources_and_unconfirmed_warranty(self):
        from python.phone_box_protection import DATA as BOX_DATA, _block
        note = json.loads(BOX_DATA.read_text(encoding="utf-8"))["exact|karbonn-rebel-4g"]
        box = _block([], note, 0)
        self.assertIn("18 W charger", box)
        self.assertIn("Confirm the cable, case and screen protector", box)
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "index.html").write_text("<body></body>")
            publish(root)
            folder = root / "phones/under-15000"
            compare = (folder / "compare/index.html").read_text()
            detail = (folder / "karbonn-rebel-4g/index.html").read_text()
            rows = {key: re.findall(r"<td>(.*?)</td>", body, re.S)[13]
                    for key, body in re.findall(r"<tr><th>([^<]+)</th>(.*?)</tr>", compare, re.S)
                    if key != "Specification"}
            self.assertEqual(len(rows), 22)
            self.assertIn("4G only; no 5G", rows["Network"])
            self.assertIn("91mobiles.com/reviews/karbonn-rebel-4g-review/", rows["Chipset"])
            self.assertIn("not verified", rows["Warranty"])
            self.assertNotIn("<a ", rows["Warranty"])
            self.assertIn("exact height, width and thickness not verified", rows["Dimensions/weight"])
            self.assertIn("4G only. Skip it if you need 5G.", detail)
            self.assertIn("91mobiles.com/reviews/karbonn-rebel-4g-review/", detail)
            self.assertIn("No verified current price", detail)
            self.assertNotIn("7,000 mAh rated", detail)
            self.assertIn("up to 820 MHz", rows["GPU"])
            self.assertIn("handset clock was not measured", rows["GPU"])
            self.assertIn("Wi‑Fi was used", rows["Connectivity"])
            self.assertIn("B0HMRVGQLQ", rows["Availability"])
            self.assertIn("B0HMRVGQLQ", detail)
            self.assertIn("use its Amazon India Buy Now link", detail)
            self.assertNotIn("https://www.amazon.in/dp/B0HMRVGQLQ", detail)
            self.assertIn("18.4 hours", detail)
            self.assertIn("not a runtime or charging guarantee", detail)
            self.assertEqual(re.findall(r'<section class="review-box" id="([^"]+)"', detail),
                             ["prices", "bank-offers", "buyer-verdict", "specs", "buyer-comparison"])
            self.assertEqual(len(re.findall(r"<h2>", detail)), 5)
            self.assertIn("No instant card discount or coupon was verified", detail)
            prices = detail.split('id="prices"', 1)[1].split('</section>', 1)[0]
            self.assertIn('href="https://karbonnr-bel.com/"', prices)
            self.assertIn('Check Amazon via Karbonn', prices)
            self.assertIn('<summary>★ Historical launch price</summary>', prices)
            self.assertEqual(prices.count('₹11,999'), 1)
            self.assertIn('This is not a current price.', prices)
            self.assertIn('/infinix-smart-20-4g/#prices', detail)
            self.assertIn('/moto-g45-5g/#india-price-availability', detail)
            self.assertIn('<section class="review-hero" aria-labelledby="karbonn-title"><div><h1 id="karbonn-title">', detail)
            self.assertEqual(len(re.findall(r"<h1(?: |>)", detail)), 1)
            self.assertIn('href="/phones/under-15000/infinix-smart-20-4g/"', detail)
            self.assertIn('href="/phones/under-15000/moto-g45-5g/"', detail)

    def test_infinix_note_50x_x6857b_exact_india_comparison(self):
        from python.phone_box_protection import DATA as BOX_DATA, _block
        data=json.loads(DATA.read_text(encoding="utf-8"))
        m=next(row for row in data["models"] if row["route"]=="infinix-note-50x-5g")
        self.assertEqual(len(m["specs"]), 22)
        self.assertEqual(m["specs"].keys(), m["spec_sources"].keys())
        self.assertIn("not verified", m["specs"]["Support"])
        self.assertIn("carlcare.in/in/service-policy/infinix", m["spec_sources"]["Warranty"])
        self.assertIn("flipkart.com", m["spec_sources"]["Box contents"])
        note=json.loads(BOX_DATA.read_text(encoding="utf-8"))["infinix|note 50x"]
        self.assertIn("45 W power adapter", _block([], note, 0))
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory)
            (root / "index.html").write_text("<body></body>")
            publish(root)
            p=root / "phones/under-15000"
            compare=(p / "compare/index.html").read_text()
            detail=(p / "infinix-note-50x-5g/index.html").read_text()
            rows=[re.findall(r"<td>(.*?)</td>", body, re.S)
                  for key, body in re.findall(r"<tr><th>([^<]+)</th>(.*?)</tr>", compare, re.S)
                  if key!="Specification"]
            self.assertEqual(len(rows), 22)
            cells="".join(row[3] for row in rows)
            self.assertEqual(cells.count(">Evidence"), 22)
            self.assertNotIn("Not documented in reviewed OEM record", cells)
            for html in (detail,cells):
                for text in ("720 × 1600", "Mali-G615 MC2", "195.4 g", "198.9 g", "365 days", "10 W reverse"):
                    self.assertIn(text,html)
            self.assertIn('id="infinix-note-50x-screen"', detail)
            self.assertIn('id="infinix-note-50x-body"', detail)
            self.assertNotIn('/phones/under-15000/infinix-note-40-5g/', detail)
            self.assertEqual(re.findall(r'<section class="review-box" id="([^"]+)"><h2(?: [^>]*)?>', detail)[:5],
                             ["prices", "bank-offers", "buyer-verdict", "specs", "buyer-comparison"])
            stored = detail.split('id="source-linked-specs"', 1)[1].split("</details>", 1)[0]
            from html import escape
            for label, value in m["specs"].items():
                self.assertIn(f'{escape(value)} <a href="{escape(m["spec_sources"][label], quote=True)}">Evidence</a>', stored)
            self.assertIn('It is not a current checkout price', detail)
            self.assertLess(detail.index('id="india-price-availability"'), detail.index("₹11,499"))
            self.assertIn("Check price on Flipkart", detail)
            self.assertIn("Search on Amazon", detail)
            self.assertIn("Earlier market reference:", detail)
            self.assertEqual(detail.count("Check today’s price at retailers"), 3)
            self.assertIn("oppo-a6x-5g/#prices", detail)
            self.assertIn("moto-g45-5g/#india-price-availability", detail)
            self.assertIn('Does it have a 3.5 mm headphone jack?', detail)
            self.assertIn('Can it record 4K on both cameras?', detail)
            self.assertNotIn('2026-12-14', detail)


    def test_iqoo_z10_lite_matrix_matches_exact_india_variant_sources(self):
        from python.phone_box_protection import DATA as BOX_DATA, _block
        data = json.loads(DATA.read_text(encoding="utf-8"))
        model = next(row for row in data["models"] if row["route"] == "iqoo-z10-lite-5g")
        self.assertEqual(len(model["specs"]), 22)
        self.assertEqual(model["specs"].keys(), model["spec_sources"].keys())
        self.assertEqual(model["price_inr"], 10813)
        self.assertIn("iqoo.com/in/index/warrantyTerms", model["spec_sources"]["Warranty"])
        self.assertIn("mediatek.com", model["spec_sources"]["GPU"])
        self.assertIn("fonearena.com", model["spec_sources"]["Box contents"])
        self.assertIn("a 4 GB OS-upgrade term", model["specs"]["Support"])
        note = json.loads(BOX_DATA.read_text(encoding="utf-8"))["exact|iqoo-z10-lite-5g"]
        self.assertIn("15 W power adapter", _block([], note, 0))
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "index.html").write_text("<body></body>")
            publish(root)
            pages = root / "phones/under-15000"
            compare = (pages / "compare/index.html").read_text()
            detail = (pages / "iqoo-z10-lite-5g/index.html").read_text()
            rows = [re.findall(r"<td>(.*?)</td>", body, re.S)
                    for key, body in re.findall(r"<tr><th>([^<]+)</th>(.*?)</tr>", compare, re.S)
                    if key != "Specification"]
            self.assertEqual(len(rows), 22)
            cells = "".join(row[4] for row in rows)
            self.assertEqual(cells.count(">Evidence"), 22)
            self.assertNotIn("Not documented in reviewed OEM record", cells)
            for output in (cells, detail):
                for marker in ("720 × 1600", "1,000 nits", "5,870 mAh", "Mali-G57 MC2",
                               "167.30 mm", "202 g", "15 W charger", "6 months"):
                    self.assertIn(marker, output)
            self.assertIn('id="iqoo-z10-lite-screen"', detail)
            self.assertIn('id="iqoo-z10-lite-body"', detail)
            self.assertIn('href="/phones/oneplus-n6-lite/"', detail)
            self.assertIn('href="/phones/under-15000/iqoo-z10x-5g/"', detail)
            self.assertEqual(re.findall(r'<h2>(.*?)</h2>', detail), [
                "iQOO Z10 Lite 5G price and India variants",
                "Bank offers and coupons",
                "Who should buy it, and who should skip it?",
                "iQOO Z10 Lite 5G key specifications",
                "Top alternatives and comparison",
            ])
            evidence = detail.split('id="source-linked-specs"', 1)[1].split('</details>', 1)[0]
            self.assertEqual(evidence.count(">Evidence</a>"), 22)
            self.assertIn('href="https://www.amazon.in/dp/B0H1JG89ZB?th=1&amp;psc=1"', detail)
            self.assertNotIn("B0GCF6LDKF", detail)
            self.assertIn("6 GB and 8 GB RAM models only", detail)
            price = detail.split('id="prices"', 1)[1].split("</section>", 1)[0]
            variants, history = price.split('class="z10lite-market"', 1)
            self.assertEqual(variants.count("<th scope=\"row\">"), 4)
            self.assertEqual(variants.count("B0H1JG89ZB"), 1)
            self.assertIn("Check 4/64 GB on Amazon", variants)
            self.assertIn("No exact retailer prices verified.", variants)
            self.assertNotIn("dated market reference", variants)
            self.assertIn('<time datetime="2026-12-05">5 Dec 2026 IST</time>', history)
            self.assertIn("not a current checkout price", history.lower())
            self.assertIn('/phones/oneplus-n6-lite/#buyer-retailers', detail)
            self.assertIn("18 June 2025", detail)

    def test_mivi_india_sources_and_variant_pack_are_not_mixed(self):
        from python.phone_box_protection import DATA as BOX_DATA, _block
        model = next(row for row in json.loads(DATA.read_text())["models"] if row["route"] == "mivi-one-5g")
        self.assertEqual(len(model["specs"]), 22)
        self.assertEqual(model["specs"].keys(), model["spec_sources"].keys())
        self.assertEqual(model["price_inr"], 14999)
        self.assertIn("no security patch duration", model["specs"]["Support"])
        note = json.loads(BOX_DATA.read_text())["exact|mivi-one-5g"]
        box = _block([], note, 0)
        for marker in ("18 W USB-PD power adapter", "MVNOE0428GN", "USB-C cable"):
            self.assertIn(marker, box)
        self.assertIn("18 W USB-PD power adapter, USB-C cable.</p>", box)
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "index.html").write_text("<body></body>")
            publish(root)
            pages = root / "phones/under-15000"
            compare = (pages / "compare/index.html").read_text()
            detail = (pages / "mivi-one-5g/index.html").read_text()
            rows = [re.findall(r"<td>(.*?)</td>", body, re.S)
                    for key, body in re.findall(r"<tr><th>([^<]+)</th>(.*?)</tr>", compare, re.S) if key != "Specification"]
            self.assertEqual(len(rows), 22)
            cells = "".join(row[5] for row in rows)
            self.assertEqual(cells.count(">Evidence"), 22)
            self.assertNotIn("Not documented in reviewed OEM record", cells)
            for output in (cells, detail):
                for marker in ("720 × 1600", "Adreno 613", "Android 18", "168.2 mm", "MVNOE0428GN", "210 g", "IP64"):
                    self.assertIn(marker, output)
            self.assertIn('href="/phones/under-15000/boltt-ace-5g/"', detail)
            self.assertIn("those extras come with the retailer variant", detail)
            self.assertEqual(len(re.findall(r"<h2>.*?</h2>", detail)), 5)
            evidence = detail.split('id="source-linked-specs"', 1)[1].split("</details>", 1)[0]
            self.assertEqual(evidence.count(">Evidence</a>"), 22)
            self.assertIn('href="/phones/under-15000/ai-plus-nova-2-5g/"', detail)
            self.assertIn('href="https://www.flipkart.com/mivi-one-5g/p/itm596121720eed0"', detail)
            self.assertIn('<time datetime="2026-12-05">5 Dec 2026</time>', detail)

    def test_moto_g37_power_distinguishes_charger_phone_and_reverse_watts(self):
        from python.phone_box_protection import DATA as BOX_DATA, _block
        model = next(r for r in json.loads(DATA.read_text())["models"] if r["route"] == "moto-g37-power")
        self.assertEqual(len(model["specs"]), 22)
        self.assertEqual(model["specs"].keys(), model["spec_sources"].keys())
        self.assertEqual(model["price_inr"], 14499)
        box = _block([], json.loads(BOX_DATA.read_text())["exact|moto-g37-power"], 0)
        self.assertIn("33 W TurboPower charger", box)
        self.assertIn("up to 30 W", box)
        self.assertIn("Pantone Capri 4 GB / 128 GB", box)
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "index.html").write_text("<body></body>")
            publish(root)
            pages = root / "phones/under-15000"
            table = (pages / "compare/index.html").read_text()
            detail = (pages / "moto-g37-power/index.html").read_text()
            rows = [re.findall(r"<td>(.*?)</td>", body, re.S)
                    for key, body in re.findall(r"<tr><th>([^<]+)</th>(.*?)</tr>", table, re.S)
                    if key != "Specification"]
            self.assertEqual(len(rows), 22)
            cells = "".join(row[6] for row in rows)
            self.assertEqual(cells.count(">Evidence"), 22)
            for output in (cells, detail):
                for marker in ("720 × 1604", "1,050 nits", "6,790 mAh", "Mali-G57 MP2", "166.23 mm", "215 g",
                               "30 W", "33 W", "6 W", "Android 17", "three years of security updates"):
                    self.assertIn(marker, output)
            self.assertIn('id="moto-g37-screen"', detail)
            self.assertIn("19 May 2026", detail)
            self.assertEqual(re.findall(r'<section class="review-box" id="([^"]+)"><h2>', detail),
                             ["prices", "bank-offers", "buyer-verdict", "specs", "buyer-comparison"])
            self.assertEqual(detail.count(">Evidence</a>"), 22)
            self.assertIn('datetime="2026-12-05">5 Dec 2026</time>', detail)
            self.assertIn("₹14,499 was the market reference", detail)
            self.assertIn('href="/phones/under-15000/redmi-15-5g/"', detail)
            self.assertIn('href="/phones/under-15000/iqoo-z10-lite-5g/"', detail)
            self.assertIn("itm30e95f8678f47", detail)
            self.assertNotIn("₹21,999", detail)  # Live listing was not the approved price source.

    def test_ai_nova_2_distinguishes_source_scope_and_box_charger(self):
        from python.phone_box_protection import DATA as BOX_DATA, _block
        model = next(r for r in json.loads(DATA.read_text())["models"] if r["route"] == "ai-plus-nova-2-5g")
        self.assertEqual(len(model["specs"]), 22)
        self.assertEqual(model["specs"].keys(), model["spec_sources"].keys())
        self.assertEqual(model["price_inr"], 13199)
        self.assertIn("91mobiles reports", model["specs"]["Support"])
        self.assertIn("conflicting Micro USB", model["specs"]["Connectivity"])
        self.assertIn("10 W charger", _block([], json.loads(BOX_DATA.read_text())["exact|ai-plus-nova-2-5g"], 0))
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "index.html").write_text("<body></body>")
            publish(root)
            pages = root / "phones/under-15000"
            table = (pages / "compare/index.html").read_text()
            detail = (pages / "ai-plus-nova-2-5g/index.html").read_text()
            rows = [re.findall(r"<td>(.*?)</td>", body, re.S)
                    for key, body in re.findall(r"<tr><th>([^<]+)</th>(.*?)</tr>", table, re.S)
                    if key != "Specification"]
            self.assertEqual(len(rows), 22)
            cells = "".join(row[7] for row in rows)
            self.assertEqual(cells.count(">Evidence"), 22)
            for marker in ("720 × 1600", "10 W", "18 W", "Mali-G57 MC2", "168.04 mm",
                           "AIN268BLU5", "six months"):
                self.assertIn(marker, cells)
                self.assertIn(marker, detail)

            self.assertEqual(re.findall(r'<section class="review-box" id="([^"]+)"><h2(?: [^>]+)?>', detail),
                             ["prices", "bank-offers", "buyer-verdict", "specs", "buyer-comparison"])
            self.assertEqual(detail.count(">Evidence</a>"), 22)
            self.assertIn('datetime="2026-12-05">5 Dec 2026</time>', detail)
            price_section = detail.split('id="prices"', 1)[1].split("</section>", 1)[0]
            self.assertIn('class="nova2-history"', price_section)
            self.assertIn('class="nova2-print-note"', price_section)
            self.assertIn("Earlier market reference: ₹13,199", price_section)
            self.assertIn("This is not today’s checkout price", price_section)
            self.assertIn("Search on Amazon", price_section)
            self.assertNotIn("₹13,199", price_section.split("</table>", 1)[0])
            self.assertNotIn("was the market reference", detail)
            self.assertEqual(detail.count("Check today’s price at retailers"), 3)
            self.assertIn('href="/phones/under-15000/realme-14x-5g/#prices"', detail)
            self.assertIn('href="/phones/under-15000/mivi-one-5g/#prices"', detail)
            for token in ("itm20a7387042b2c", "itmb8204f6c4e198", "itm149ae9e602599"):
                self.assertIn(token, detail)
            self.assertIn("dedicated microSD slot", detail)
            self.assertIn('href="/phones/under-15000/realme-14x-5g/"', detail)
            self.assertIn('href="/phones/under-15000/mivi-one-5g/"', detail)

    def test_redmi_a7_pro_5g_uses_india_variant_sources(self):
        model = next(r for r in json.loads(DATA.read_text())["models"] if r["route"] == "redmi-a7-pro-5g")
        self.assertEqual(len(model["specs"]), 22)
        self.assertEqual(model["specs"].keys(), model["spec_sources"].keys())
        self.assertEqual(model["price_inr"], 14670)
        self.assertIn("/in/product/redmi-a7-pro-5g/specs/", model["spec_sources"]["Support"])
        self.assertEqual(model["specs"]["GPU"], "G.P.U G57 950MHz")
        self.assertEqual(model["spec_sources"]["GPU"], model["manufacturer"])
        self.assertIn("flipkart.com", model["spec_sources"]["Warranty"])
        self.assertEqual(model["spec_sources"]["Availability"], "https://www.mi.com/in/product/redmi-a7-pro-5g/buy/")
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "index.html").write_text("<body></body>")
            publish(root)
            pages = root / "phones/under-15000"
            table = (pages / "compare/index.html").read_text()
            detail = (pages / "redmi-a7-pro-5g/index.html").read_text()
            rows = [re.findall(r"<td>(.*?)</td>", body, re.S)
                    for key, body in re.findall(r"<tr><th>([^<]+)</th>(.*?)</tr>", table, re.S)
                    if key != "Specification"]
            self.assertEqual(len(rows), 22)
            self.assertTrue(all(len(row) == 15 for row in rows))
            cells = "".join(row[8] for row in rows)
            self.assertEqual(cells.count(">Evidence"), 22)
            self.assertIn(">Retailer specification", cells)
            self.assertIn('id="redmi-store-price"', detail)
            prices = detail.split('id="prices"', 1)[1].split('id="bank-offers"', 1)[0]
            current, archive = prices.split('<details id="redmi-store-price">', 1)
            self.assertIn('Check price on Flipkart (4/64 GB)', current)
            self.assertIn('Choose a variant at Xiaomi India', current)
            self.assertNotIn('₹15,999', current)
            self.assertNotIn('₹14,670', current)
            self.assertIn('₹15,999', archive)
            self.assertIn('₹14,670', archive)
            self.assertIn('This is not the current checkout price.', archive)
            self.assertEqual(detail.count('>Check today’s store price</a>'), 3)
            self.assertIn('above the ₹15,000 budget', detail)
            self.assertIn('Older market reference only.', detail)
            self.assertIn('Redmi A7 Pro 5G price in India: variants and six years of security', detail)
            self.assertEqual(re.findall(r'<section class="review-box" id="([^"]+)"><h2>', detail),
                             ["prices", "bank-offers", "buyer-verdict", "specs", "buyer-comparison"])
            self.assertEqual(detail.count(">Evidence</a>"), 22)
            self.assertIn('datetime="2026-12-05">5 Dec 2026</time>', detail)
            self.assertIn('datetime="2026-12-12">12 Dec 2026</time>', detail)
            self.assertIn('href="https://www.flipkart.com/redmi-a7-pro-5g-sunset-orange-64-gb/p/itm2b8887bb48157"', detail)
            self.assertIn('does not specify the tray layout', detail)
            self.assertNotIn('big rated battery', detail)
            self.assertNotIn("Not documented in reviewed OEM record", cells)
            for marker in ("720 × 1600", "171.56 mm", "210 g", "7.5 W", "15 W", "26020RN1AI", "G.P.U G57 950MHz",
                           "four years of Android updates", "six years of security updates",
                           "2G GSM: B3/B5/B8", "3G WCDMA: B1/B5/B8", "LTE TDD: B40/B41",
                           "n1/n3/n5/n8/n28/n40/n41/n78", "2.4 GHz and 5 GHz Wi-Fi bands",
                           "Mono bottom-firing speaker", "single microphone", "/redmi-a7-pro-5g/faq/",
                           "12 Dec 2026", "Black 4 GB / 64 GB", "₹15,999 (above ₹15,000)",
                           "PIN delivery, checkout stock and final price were not verified",
                           "Widevine L1", "touch sampling at 120/180/240 Hz", "Wet Touch 2.0",
                           "83% NTSC", "not a verified panel bit depth", "Smart Charging Engine",
                           "6 GB additional virtual RAM", "Google Gemini", "Circle to Search",
                           "Xiaomi Interconnectivity"):
                self.assertIn(marker, cells)
                self.assertIn(marker, detail)

    def test_infinix_smart_20_exact_india_coverage(self):
        from python.phone_box_protection import DATA as BOX_DATA, _block
        self.assertIn("10 W adapter confirmed by Infinix India",
                      _block([], json.loads(BOX_DATA.read_text())["exact|infinix-smart-20-4g"], 0))
        model = next(r for r in json.loads(DATA.read_text())["models"] if r["route"] == "infinix-smart-20-4g")
        self.assertEqual(len(model["specs"]), 22)
        self.assertEqual(model["specs"].keys(), model["spec_sources"].keys())
        self.assertTrue(model["spec_sources"]["Availability"].endswith("52573777232148"))
        self.assertEqual(model["price_state"], "out_of_stock")
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "index.html").write_text("<body></body>")
            publish(root)
            pages = root / "phones/under-15000"
            table = (pages / "compare/index.html").read_text()
            detail = (pages / "infinix-smart-20-4g/index.html").read_text()
            self.assertIn('id="smart20-listing"', detail)
            section = detail.split('id="prices"', 1)[1].split('</section>', 1)[0]
            variants, records = section.split('id="smart20-listing"', 1)
            for value in ("MOBHNMEEHHA6JFGF", "Check 4/64 GB on Flipkart", "Check 4/128 GB on Flipkart"):
                self.assertIn(value, variants)
            self.assertNotIn("₹12,999", variants)
            self.assertEqual(records.count('datetime="2026-12-12"'), 1)
            self.assertEqual(records.count("₹12,999"), 2)
            self.assertIn("₹14,499", records)
            self.assertIn("out of stock (Notify me)", records)
            self.assertIn("Historical launch price (not a current offer)", records)
            self.assertIn('/karbonn-rebel-4g/#prices', detail)
            self.assertIn('/infinix-note-50x-5g/#india-price-availability', detail)
            order = ('id="prices"', 'id="bank-offers"', 'id="before-you-pay"', 'id="buyer-verdict"',
                     'id="standout"', 'id="specs"', 'id="buyer-faq"', 'id="buyer-comparison"')
            self.assertEqual([detail.index(mark) for mark in order],
                             sorted(detail.index(mark) for mark in order))
            self.assertEqual(detail.count('id="prices"'), 1)
            self.assertEqual(len(re.findall(r"<h2[ >]", detail)), 5)
            self.assertEqual(detail.split('id="price-first-specs"', 1)[1].split('</table>', 1)[0].count('<tr'), 6)
            self.assertEqual(detail.split('id="source-linked-specs"', 1)[1].split('</details>', 1)[0].count('<tr>'), 22)
            self.assertEqual(detail.split('id="buyer-faq"', 1)[1].split("</div>", 1)[0].count("<summary>"), 4)
            self.assertIn("Notify me", detail)
            self.assertNotIn("data-live-price-check=", detail)
            self.assertIn('15 W with compatible equipment', detail)
            self.assertIn('What is UltraLink offline contact?', detail)
            self.assertIn('https://infinixmobiles.in/collections/smartphones/products/smart-20', detail)
            rows = [re.findall(r"<td>(.*?)</td>", body, re.S)
                    for key, body in re.findall(r"<tr><th>([^<]+)</th>(.*?)</tr>", table, re.S)
                    if key != "Specification"]
            self.assertEqual(len(rows), 22)
            cells = "".join(row[10] for row in rows)
            self.assertEqual(cells.count(">Evidence"), 22)
            self.assertNotIn("Not documented in reviewed OEM record", cells)
            for marker in ("700 nits HBM", "NFC is not supported", "software gyroscope", "Mali-G52",
                           "52573777232148", "₹12,999", "Notify me", "MIDI", "UltraLink", "365 days"):
                self.assertIn(marker, cells)
                self.assertIn(marker, detail)

    def test_virat_v1_pro_shows_unisoc_gpu_in_both_views(self):
        model = next(r for r in json.loads(DATA.read_text())["models"] if r["route"] == "lava-virat-v1-pro-5g")
        source = "https://www.unisoc.com/en/product/SmartPhoneUS/T8200"
        self.assertEqual(len(model["specs"]), 22)
        self.assertEqual(model["specs"].keys(), model["spec_sources"].keys())
        self.assertEqual(model["spec_sources"]["GPU"], source)
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "index.html").write_text("<body></body>")
            publish(root)
            pages = root / "phones/under-15000"
            table = (pages / "compare/index.html").read_text()
            detail = (pages / "lava-virat-v1-pro-5g/index.html").read_text()
            rows = [re.findall(r"<td>(.*?)</td>", body, re.S)
                    for key, body in re.findall(r"<tr><th>([^<]+)</th>(.*?)</tr>", table, re.S)
                    if key != "Specification"]
            self.assertEqual(len(rows), 22)
            cells = "".join(row[9] for row in rows)
            self.assertEqual(cells.count(">Evidence"), 22)
            self.assertNotIn("Not documented in reviewed OEM record", cells)
            for html in (cells, detail):
                self.assertIn("Arm Mali-G57 MC2 @ 850 MHz", html)
                self.assertIn(source, html)
                self.assertIn("Wi-Fi 5, Bluetooth 5.4", html)

    def test_virat_pro_dated_listing_and_exact_retailer_buyer_flow(self):
        from python.phone_buyer_rollout import VIRAT_PRO_SKU
        from python.phone_box_protection import FEEDS, publish as apply_boxes
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "index.html").write_text("<body></body>")
            publish(root)
            data = root / "data"
            data.mkdir(exist_ok=True)
            (data / "phone_directory.json").write_text('{"phones": {}}')
            for feed in FEEDS:
                (data / feed).write_text('{"model_cards": []}')
            row = {"model_key": "lava|virat v1 pro 5g", "brand": "Lava", "model": "Virat V1 Pro 5G"}
            (data / FEEDS[0]).write_text(json.dumps({"model_cards": [row]}))
            apply_boxes(root)
            page = (root / "phones/under-15000/lava-virat-v1-pro-5g/index.html").read_text()
            order = ('id="virat-pro-title"', 'id="india-price-availability"', 'id="buyer-retailers"',
                     'id="buyer-verdict"', 'id="standout"', 'id="specifications"',
                     'id="box-and-protection"', 'id="buyer-faq"', 'id="buyer-comparison"')
            self.assertEqual([page.index(mark) for mark in order],
                             sorted(page.index(mark) for mark in order))
            cta = re.search(r'<section[^>]+id="buyer-retailers">.*?</section>', page, re.S).group()
            self.assertIn(VIRAT_PRO_SKU, cta)
            self.assertNotIn("fonearena.com", cta)
            self.assertIn("12 December 2026", page.split('id="buyer-verdict"', 1)[0])
            self.assertEqual(page.count('id="standout"'), 1)
            self.assertEqual(len(re.findall(r"<h2[ >]", page)), 5)
            evidence = page.split('id="source-linked-specs"', 1)[1].split("</details>", 1)[0]
            self.assertEqual(evidence.count('<tr>'), 22)
            self.assertIn("Does the Lava Virat V1 Pro 5G include a charger?", page)
            self.assertIn("both hybrid and dedicated", page)
            self.assertIn("Check Spiti Frost on Flipkart", page)
            self.assertIn("Check Sikkim Midnight on Flipkart", page)
            self.assertIn("₹14,999", page.split("Earlier Flipkart listing:", 1)[1])
            self.assertIn("n1/n3/n5/n8/n28/n40/n41/n77/n78", evidence)
            self.assertIn("https://www.lavamobiles.com/smartphones/virat-v1-pro-5g", evidence)
            self.assertIn("Lava India lists an 18 W adapter", evidence)
            self.assertNotIn('data-live-price-check=', page)

    def test_bold_n2_uses_lava_launch_pack_and_unisoc_gpu(self):
        from python.phone_box_protection import DATA as BOX_DATA, _block
        pack = json.loads(BOX_DATA.read_text())["exact|lava-bold-n2-5g"]
        self.assertIn("10 W wall adapter", _block([], pack, 0))
        self.assertIn("up to 18 W", _block([], pack, 0))
        model = next(r for r in json.loads(DATA.read_text())["models"] if r["route"] == "lava-bold-n2-5g")
        self.assertEqual(len(model["specs"]), 22)
        self.assertEqual(model["specs"].keys(), model["spec_sources"].keys())
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "index.html").write_text("<body></body>")
            publish(root)
            pages = root / "phones/under-15000"
            detail = (pages / "lava-bold-n2-5g/index.html").read_text()
            self.assertIn("Lava Mobiles official launch video", detail)
            prices = detail.split('id="prices"', 1)[1].split("</section>", 1)[0]
            self.assertIn("Check price on Flipkart", prices)
            self.assertIn("Check price on Amazon (64 GB)", prices)
            self.assertIn("Check price on Amazon (128 GB)", prices)
            self.assertIn("Flipkart’s chipset fields conflict", prices)
            self.assertIn("<summary>★ Historical launch prices</summary>", prices)
            self.assertIn("₹12,999 for 4 GB / 64 GB; ₹11,999 was a day-one Amazon offer", prices)
            self.assertIn("Neither is a current price.", prices)
            self.assertIn("/lava-shark-2-5g/#prices", detail)
            self.assertIn("/lava-virat-v1-5g/#india-price-availability", detail)
            self.assertIn("Exact pixel count not stated by Lava", detail)
            self.assertNotIn("Integrated GPU", detail)
            table = (pages / "compare/index.html").read_text()
            cells = [re.findall(r"<td>(.*?)</td>", body, re.S)[11]
                     for key, body in re.findall(r"<tr><th>([^<]+)</th>(.*?)</tr>", table, re.S)
                     if key != "Specification"]
            self.assertEqual(len(cells), 22)
            for html in (detail, "".join(cells)):
                self.assertIn("Arm Mali-G57 MC2 @ 850 MHz", html)
                self.assertIn("10 W", html)
                self.assertIn("18 W", html)

    def test_shark_2_uses_lava_launch_pack_and_original_chip_source(self):
        from python.phone_box_protection import DATA as BOX_DATA, _block
        pack = json.loads(BOX_DATA.read_text())["exact|lava-shark-2-5g"]
        self.assertIn("10 W wall adapter", _block([], pack, 0))
        self.assertIn("up to 18 W", _block([], pack, 0))
        model = next(r for r in json.loads(DATA.read_text())["models"] if r["route"] == "lava-shark-2-5g")
        self.assertEqual(len(model["specs"]), 22)
        self.assertEqual(model["specs"].keys(), model["spec_sources"].keys())
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "index.html").write_text("<body></body>")
            publish(root)
            pages = root / "phones/under-15000"
            detail = (pages / "lava-shark-2-5g/index.html").read_text()
            self.assertIn("Lava launch release (published copy)", detail)
            self.assertIn("Exact pixel count and panel type are not stated", detail)
            self.assertIn("Amazon 128 GB listing title says 90 Hz", detail)
            self.assertNotIn("gadgets.beebom.com", detail)
            self.assertNotIn("Integrated GPU", detail)
            table = (pages / "compare/index.html").read_text()
            cells = [re.findall(r"<td>(.*?)</td>", body, re.S)[12]
                     for key, body in re.findall(r"<tr><th>([^<]+)</th>(.*?)</tr>", table, re.S)
                     if key != "Specification"]
            self.assertEqual(len(cells), 22)
            for html in (detail, "".join(cells)):
                self.assertIn("Arm Mali-G57 MC2 @ 850 MHz", html)
                self.assertIn("10 W", html)
                self.assertIn("18 W", html)

    def test_exact_offer_evidence_is_not_a_purchase_promise(self):
        rows = {row["route"]: row for row in json.loads(DATA.read_text())["models"] if "price_state" in row}
        self.assertEqual(len(rows), 5)
        for model in rows.values():
            for seller, variant, price, state, url in model["offers"]:
                with self.subTest(model=model["name"], variant=variant):
                    self.assertEqual(urlsplit(url).scheme, "https")
                    self.assertTrue(variant.startswith(("4 GB", "8 GB")))
                    self.assertTrue("not verified" in state or "out of stock" in state.lower()
                                    or "PIN not checked" in state)
            if model["price_state"] == "out_of_stock":
                self.assertIn(model["price_inr"], [price for _,_,price,state,_ in model["offers"]
                                                  if "out of stock" in state.lower()])
            elif model["price_state"] == "over_budget":
                self.assertGreater(model["price_inr"], 15000)
            elif model["price_state"] == "dated_listing":
                self.assertIn("reviewed_top3_reference", model)
            else:
                self.assertIsNone(model["price_inr"])

    def test_review_feed_adds_exact_distinct_discovery_ids_without_current_stock(self):
        cards, records = build_overlay(json.loads(DATA.read_text(encoding="utf-8")))
        self.assertEqual({card["model_key"] for card in cards}, {v[1] for v in MODEL_IDS.values()})
        self.assertEqual(len(cards), 5)
        self.assertTrue(all(card["current_budget_review"] and not card["current_price_verified"] and
                            not card["current_stock_verified"] and not card["purchase_eligible"] for card in cards))
        self.assertTrue(all(record["commerce"] == {"price": None, "stock": None,
                            "purchase_cta_eligible": False, "publication_eligible": False} for record in records))
        data = json.loads(DATA.read_text(encoding="utf-8"))
        expected_evidence = {r["name"] for r in data["models"] if r.get("reviewed_top3_reference")}
        self.assertEqual({c["audit_display_name"] for c in cards if c.get("research_budget_reference")}, expected_evidence)

    def test_dated_ranking_requires_exact_oem_variant_and_matching_available_listing(self):
        # Testing fixture only: current production evidence does not validate any of the five.
        slug = "infinix-smart-20-4g"
        checked = "2026-12-05"
        sku = "https://infinixmobiles.in/products/smart-20?variant=52573777297684"
        fixture = {
            "route": slug, "price_state": "dated_listing",
            "offers": [["Infinix India · Shadow Black", "4 GB / 64 GB", 12999, "Delivery shown, PIN not checked", sku]],
            "reviewed_top3_reference": {
                "checked_at": checked, "retailer": "Infinix India", "url": sku, "color": "Shadow Black",
                "ram_gb": 4, "storage_gb": 64, "reference_price_inr": 12999,
                "india_variant_url": "https://infinixmobiles.in/products/smart-20?variant=52573777297684",
            },
        }
        authority = MODEL_IDS[slug][4]
        approved = reviewed_budget_reference(fixture, checked, authority)
        ref = approved["research_budget_reference"]
        self.assertEqual((ref["reference_price_inr"], ref["ram_gb"], ref["storage_gb"]), (12999, 4, 64))
        self.assertFalse(ref["live_offer"])
        self.assertEqual(ref["delivery_status"], "NOT_VERIFIED")
        self.assertEqual(ref["expires_before_ist"], "2027-01-04")
        for bad, value in (("storage_gb", 128), ("url", "https://infinixmobiles.in/products/smart-20"),
                           ("india_variant_url", "https://infinixmobiles.in/"),
                           ("checked_at", "2026-12-04"), ("reference_price_inr", 15000)):
            with self.subTest(field=bad):
                candidate = deepcopy(fixture)
                candidate["reviewed_top3_reference"][bad] = value
                with self.assertRaises(ValueError):
                    reviewed_budget_reference(candidate, checked, authority)
        out = deepcopy(fixture)
        out["offers"][0][3] = "Out of stock"
        with self.assertRaises(ValueError):
            reviewed_budget_reference(out, checked, authority)

    def test_detail_markup_and_exact_model_identity(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "index.html").write_text("<body></body>")
            publish(root)
            folder = root / "phones/under-15000"
            pages = {
                slug: (folder / slug / "index.html").read_text()
                for slug in ["infinix-smart-20-4g", "lava-bold-n2-5g", "lava-shark-2-5g", "karbonn-rebel-4g", "poco-c85-5g"]
            }
            for slug, page in pages.items():
                with self.subTest(slug=slug):
                    self.assertIn(f'<link rel="canonical" href="https://coupon-world.in/phones/under-15000/{slug}/">', page)
                    self.assertIn("Illustration · not a photo of this model", page)
                    if slug == "lava-shark-2-5g":
                        self.assertIn("delivery to your PIN", page)
                        self.assertIn("Who should buy it, and who should skip it?", page)
                        self.assertIn("key specifications", page)
                        self.assertIn("/phones/under-15000/compare/#compare-lava-shark-2-5g", page)
                    elif slug == "karbonn-rebel-4g":
                        self.assertIn("no delivery PIN was verified", page)
                        self.assertIn("4G only. Skip it if you need 5G.", page)
                        self.assertIn("key specifications", page)
                        self.assertIn("/phones/under-15000/compare/#compare-karbonn-rebel-4g", page)
                    elif slug == "poco-c85-5g":
                        self.assertIn("No delivery PIN was verified", page)
                        self.assertIn("₹16,050 on 13 Dec 2026, above ₹15,000", page)
                        self.assertEqual(len(re.findall(r"<h2>", page)), 5)
                        self.assertIn("/phones/under-15000/compare/#compare-poco-c85-5g", page)
                    elif slug == "infinix-smart-20-4g":
                        self.assertIn("No retailer checkout or delivery PIN was verified", page)
                        self.assertIn("Who should buy it, and who should skip it?", page)
                        self.assertIn("key specifications", page)
                        self.assertIn("MOBHNMEEHHA6JFGF", page)
                        self.assertIn("/phones/under-15000/compare/#compare-infinix-smart-20-4g", page)
                    else:
                        self.assertIn("Lava Bold N2 5G price in India and variants", page)
                        self.assertIn("No verified current price", page)
                        self.assertEqual(len(re.findall(r"<h2(?: |>)", page)), 5)
                        self.assertIn("Who should buy it, and who should skip it?", page)
                        self.assertIn("10 W wall adapter", page)
                        self.assertIn("up to 18 W wired input", page)
                        self.assertIn("B0HDD8H49F", page)
                        self.assertIn("itm8645d1f65952e", page)
                        self.assertIn("/phones/under-15000/compare/#compare-lava-bold-n2-5g", page)
                        self.assertIn("/?q=top%203%20phones%20under%2015000#mobileResearchSearch", page)
                        self.assertNotIn("data-live-price-check=", page)
                        self.assertEqual(page.count('id="standout"'), 1)
                        self.assertEqual(page.count("Illustration ·"), 1)
                        technical = page.split('id="source-linked-specs"', 1)[1].split("</details>", 1)[0]
                        self.assertEqual(technical.count("<tr>"), 22)
                    self.assertNotIn('"@type":"Offer"', page)
            self.assertIn("/?q=top%203%20phones%20under%2015000#mobileResearchSearch", (folder / "index.html").read_text())
            c85 = pages["poco-c85-5g"]
            self.assertIn('<section class="review-hero" aria-labelledby="c85-title"><div><h1 id="c85-title">', c85)
            self.assertEqual(len(re.findall(r"<h1(?: |>)", c85)), 1)
            self.assertIn("Dimensity 6300", c85)
            self.assertIn("1600 × 720 pixels", c85)
            self.assertIn("POCO India does not specify optical stabilization", c85)
            self.assertIn("https://www.poco.in/product-details/C85", c85)
            self.assertIn("₹15,880 listing · above budget", c85)
            self.assertNotIn("<dd>MediaTek Helio", c85)
            for token in ("Arm Mali-G57 MC2", "211 g", "Bluetooth 5.4", "33 W adapter",
                          "two years of OS updates", "503 g", "Reliance Digital Black 6 GB / 128 GB"):
                self.assertIn(token.lower(), c85.lower())
            matrix = (folder / "compare/index.html").read_text()
            self.assertNotIn("Not documented in reviewed OEM record", matrix)
            self.assertIn("Arm Mali-G57 MC2", matrix)
            from python.phone_box_protection import DATA as BOX_DATA, _block
            pack = json.loads(BOX_DATA.read_text(encoding="utf-8"))["exact|poco-c85-5g"]
            self.assertIn("33 W power adapter", _block([], pack, 0))
            self.assertIn("₹14,799 effective online listing, out of stock", pages["lava-shark-2-5g"])
            self.assertIn("Sunlike Orange 4/64 · ₹12,999", pages["infinix-smart-20-4g"])
            self.assertIn("out of stock (Notify me)", pages["infinix-smart-20-4g"])
            self.assertIn("No verified current price", pages["karbonn-rebel-4g"])
            self.assertIn("No verified current price", pages["lava-bold-n2-5g"])

    def test_shark_price_first_is_exactly_five_sections_with_honest_fallback(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "index.html").write_text("<body></body>")
            publish(root)
            page = (root / "phones/under-15000/lava-shark-2-5g/index.html").read_text()
            ids = ("prices", "bank-offers", "buyer-verdict", "specs", "buyer-comparison")
            sections = re.findall(r'<section class="review-box" id="([^"]+)"', page)
            self.assertEqual(sections, list(ids))
            self.assertEqual(len(re.findall(r"<h1(?: |>)", page)), 1)
            self.assertIn('<section class="review-hero" aria-labelledby="shark-title"><div><h1 id="shark-title">', page)
            self.assertEqual(page.count("<h2>"), 5)
            self.assertEqual(page.count("Illustration · not a photo of this model"), 1)
            self.assertIn("No current purchase price or instant card discount is confirmed", page)
            self.assertIn("Check latest price on Flipkart (4/64 GB)", page)
            self.assertIn("Check latest price on Amazon (4/128 GB)", page)
            self.assertIn("B0HS7CL63L", page)
            prices = page.split('id="prices"', 1)[1].split("</section>", 1)[0]
            for token in ("Sonar Gold", "Arya Blue", "★ Historical launch price", "26 May 2026",
                          "not a current sale price", "₹14,799", "₹15,799"):
                self.assertIn(token, prices)
            self.assertEqual(prices.count("₹11,999"), 1)
            self.assertEqual(page.count("Check latest price on Flipkart (4/64 GB)"), 1)
            self.assertEqual(page.count("Check latest price on Amazon (4/128 GB)"), 1)
            self.assertIn("/moto-g45-5g/#india-price-availability", page)
            self.assertIn("/iqoo-z10-lite-5g/#prices", page)
            self.assertIn("₹11,999 on Flipkart · 8/128 GB, Brilliant Green · 12 Dec 2026", page)
            for banned in ("Price Today", "NO_ACCEPTED_OBSERVATION", "TECHNICAL_RESEARCH", "0 deals found"):
                self.assertNotIn(banned, page)
            spec = re.search(r'<table id="price-first-specs">(.*?)</table>', page, re.S)
            self.assertIsNotNone(spec)
            self.assertEqual(len(re.findall(r"<tr(?: |>)", spec.group(1))), 6)


if __name__ == "__main__":
    unittest.main()
