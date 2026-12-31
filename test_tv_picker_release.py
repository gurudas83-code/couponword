"""Contracts for the catalogue generated through the production entry point."""
import json
import re
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.parse import parse_qs, urlsplit

from python.tv_50_live_page import build, load_50_rows
from python.footer_disclaimer import inject
from python.tv_picker import DISTANCES, detail_page, model_route, native_refresh, related_models, shop_urls, solid, source_kind, store_cta, use_tags


class TVPickerRelease(unittest.TestCase):
    def test_calculator_prices_match_the_exact_public_listing(self):
        from datetime import date
        from unittest.mock import patch
        from python.buyer_tools import guide_tv_quote
        item = dict(brand="Sony", code="K-43S22M2", size=43)
        url = "https://www.flipkart.com/sony/p/itmfcc0fa647a566?pid=TVSHBYPVUQVUZHPT"
        old = dict(flipkart=url, flipkart_price=52990, date="2026-12-28")
        row = dict(topic="calculator", item="Sony K-43S22M2", size=43, store="Flipkart", url=url,
                   id="TVSHBYPVUQVUZHPT", seen={"2026-12-31": 47981}, protect_fees={"2026-12-28": 99})
        day = date(2026, 12, 31)
        with patch("python.buyer_tools.retailer_quotes", return_value=old):
            quote = guide_tv_quote(item, [row], day)
            self.assertEqual((quote["flipkart_price"], quote["date"], quote["protect_fee"]), (47981, str(day), None))
            self.assertEqual(guide_tv_quote(item, [row], date(2026, 12, 30)), old)
            for wrong in ({"size": 55}, {"id": "other"}, {"item": "Sony K-55S25M2"}, {"url": url + "&other=1"}):
                self.assertEqual(guide_tv_quote(item, [row | wrong], day), old)
            gone = row | {"availability": {str(day): "sold_out"}}
            self.assertFalse(guide_tv_quote(item, [gone], day)["available_at_check"])
        for guarded in (old | {"pin": "110001"}, old | {"date": "2027-01-01"}, old | {"available_at_check": False}):
            with patch("python.buyer_tools.retailer_quotes", return_value=guarded):
                self.assertEqual(guide_tv_quote(item, [row], day), guarded)

    def test_42_inch_desk_decision_is_hindi_only_and_separates_body_from_stand(self):
        with TemporaryDirectory() as folder:
            root = Path(folder)
            build(root)
            hi = (root / "hi/tvs/42-inch/index.html").read_text(encoding="utf-8")
            self.assertLess(hi.index('id="tv-42-desk"'), hi.index("data-dated-price-row"))
            for expected in ("93.2 × 57.7 × 17.0", "71.8 × 17.0", "107.1 × 67.5 × 23.0",
                             "47.0 × 23.0", "7.1 सेमी कम", 'aria-live="polite"'):
                self.assertIn(expected, hi)
            self.assertEqual(hi.count('id="tv42-form"'), 1)
            self.assertIn('rel="canonical" href="https://coupon-world.in/hi/tvs/42-inch/"', hi)
            en = (root / "tvs/42-inch/index.html").read_text(encoding="utf-8")
            self.assertNotIn("tv-42-desk", en)
            self.assertNotIn("about 106 cm", en)
            self.assertNotIn("लगभग 106 सेमी", hi)
            self.assertIn("107.1 cm", en)
            self.assertIn('id="tv42-open-desk"', hi)
            self.assertNotIn("tv-42-desk", (root / "hi/tvs/43-inch/index.html").read_text(encoding="utf-8"))

    def assert_no_unattributed_prices(self, markup):
        from python.tv_dated_prices import format_tv_price, tv_dated_prices
        from html import escape
        stripped = markup
        for obs in tv_dated_prices().values():
            for label in ("Recorded price", "दर्ज कीमत"):
                suffix = f' · PIN {obs["pin"]}' if obs.get("pin") else ""
                if obs.get("available_at_check") is False:
                    suffix += " · Unavailable then" if label == "Recorded price" else " · तब उपलब्ध नहीं था"
                entry = (f'<p class="tv-standout tv-dated-price">{label}: ₹{format_tv_price(obs["price"])} · '
                         f'<a href="{escape(obs["url"])}">{escape(obs["store"])}</a> · '
                         f'<time datetime="{obs["date"]}">{obs["date"]}</time>{suffix}</p>')
                stripped = stripped.replace(entry, "")
        # Allow only renderer-validated exact Croma rows, not arbitrary rupee numbers.
        from python.product_store_offer_notes import load, notes_html
        for (kind, code), row in load().items():
            if kind == "tv" and row["prices"]:
                for hindi in (False, True):
                    stripped = stripped.replace(notes_html(kind, code, hindi=hindi, compact=True), "")
        # Rows of a dated price-check table: each names a retailer page and the check date.
        stripped = re.sub(r'<tr data-dated-price-row>(?:(?!</tr>).)*<a href="https://[^"]+"[^>]*>(?:(?!</tr>).)*<time datetime="\d{4}-\d{2}-\d{2}">(?:(?!</tr>).)*</tr>', "", stripped)
        for value, label in ((15000, "15,000"), (20000, "20,000"), (30000, "30,000"), (50000, "50,000"), (75000, "75,000"),
                             (100000, "1,00,000"), (200000, "2,00,000"), (250000, "2,50,000")):
            stripped = stripped.replace(f'<option value="{value}">₹{label}</option>', "")
        self.assertNotRegex(stripped, r"(?i)best seller|only \d+ left|hurry|₹\s*\d")

    def test_every_tv_links_to_guide_and_a_connected_network_of_models(self):
        from python.tv_earbuds_workbook_pages import load_catalogue, publish_tv_redirects
        rows = load_50_rows()
        with TemporaryDirectory() as folder:
            root = Path(folder)
            build(root)
            publish_tv_redirects(root, [r for r in load_catalogue()["records"] if r["category"] == "tvs"])
            for lang, prefix in (("en", ""), ("hi", "/hi")):
                graph = {}
                for row in rows:
                    current = model_route(row, lang)
                    actual_lang = "hi" if current.startswith("/hi/") else "en"
                    markup = (root / current.strip("/") / "index.html").read_text(encoding="utf-8")
                    self.assertEqual(markup.count('id="tv-related-models"'), 1, current)
                    block = markup.split('id="tv-related-models"', 1)[1].split("</section>", 1)[0]
                    self.assertIn('href="/tvs/how-to-choose/"', block)
                    self.assertIn('tv-size-calculator/', block)
                    neighbors = {model_route(item, actual_lang) for item in related_models(row, rows, actual_lang)}
                    self.assertNotIn(current, neighbors)
                    for uri in neighbors:
                        self.assertIn(f'href="{uri}"', block)
                        self.assertTrue((root / uri.strip("/") / "index.html").is_file())
                    graph[current] = neighbors
                # Check native-language routes alone; the two old English dossiers are
                # cross-language fallbacks and must not make Hindi pages depend on them.
                if lang == "hi":
                    graph = {uri: {v for v in neighbors if v.startswith(prefix)} for uri, neighbors in graph.items() if uri.startswith(prefix)}
                seen = set()
                remaining = [next(iter(graph))]
                while remaining:
                    uri = remaining.pop()
                    if uri not in seen:
                        seen.add(uri)
                        remaining.extend(graph[uri] - seen)
                self.assertSetEqual(seen, set(graph))

    def test_curated_answers_only_appear_for_reviewed_exact_models(self):
        from python.tv_model_answers import REVIEWED_ANSWERS
        rows = load_50_rows()
        for row in rows:
            for lang in ("en", "hi"):
                page = detail_page(row, rows, "", lang)
                expected = REVIEWED_ANSWERS.get(row.get("code"), ())
                self.assertEqual('id="tv-buyer-answers"' in page, bool(expected))
                if row.get("code") == "K-55XR35M2":
                    self.assertIn('class="hdmi-map"', page)
                    self.assertIn("eARC", page)
                    self.assertIn(f'id="{lang}-cabinet"', page)
                else:
                    for en, _, hi, _ in expected:
                        self.assertIn(en if lang == "en" else hi, page)

    def test_dated_budget_only_uses_exact_model_records(self):
        from python.tv_dated_prices import format_tv_price, tv_dated_prices
        from python.tv_picker import card
        observed = tv_dated_prices()
        self.assertEqual(observed["55C6K"]["price"], 61990)
        self.assertEqual(observed["55C6K"]["date"], "2026-12-28")
        self.assertEqual(observed["OLED55G6PLA"]["price"], 214990)
        self.assertEqual(observed["OLED55G6PLA"]["date"], "2026-12-22")
        self.assertEqual(observed["OLED55C6PLA"]["price"], 119990)
        self.assertEqual(observed["32S5K"]["price"], 19516)
        self.assertNotIn("OLED55C6XLA", observed)
        rows = {row.get("code"): row for row in load_50_rows()}
        priced = card(rows["55C6K"], 0, "en")
        self.assertIn('data-dated-price="61990"', priced)
        self.assertIn('datetime="2026-12-28"', priced)
        self.assertIn("₹1,19,990", card(rows["OLED55C6PLA"], 1, "en"))
        self.assertIn("bright", use_tags(rows["OLED55G6PLA"]))
        # Last seen on the public page without a PIN, so no PIN claim is made.
        self.assertNotIn("PIN 110001", priced)
        self.assertIn("?pid=TVSHCHSGGB8Q5YVW", priced)
        self.assertNotIn("Unavailable then", card(rows["OLED55G6PLA"], 0, "en"))
        for lang, label in (("en", "Unavailable then"), ("hi", "तब उपलब्ध नहीं था")):
            tcl = card(rows["55C6K"], 0, lang, show_store_notes=True)
            self.assertIn("₹61,990", tcl)
            self.assertNotIn("PIN 110001", tcl)
            self.assertIn(f"PIN 400049 · {label}", tcl)
            sony = card(rows["K-55XR35M2"], 0, lang, show_store_notes=True)
            # Last seen on the public page without a PIN, so no PIN claim is made.
            self.assertEqual(sony.count(label), 0)
            self.assertNotIn("PIN 110001", sony)
            self.assertIn("PIN 400049</p>", sony)
        for lang in ("en", "hi"):
            page = detail_page(rows["OLED55G6PLA"], list(rows.values()), "", lang)
            # A Hindi page with enough sourced facts is indexed; its English twin is not.
            self.assertIn(f'name="robots" content="{"index" if lang == "hi" else "noindex"},follow"', page)
            self.assertIn("Reflection Free Premium", page)
            self.assertIn("https://www.croma.com/-/p/323185", page)

    def test_lg_g6_distinguishes_native_refresh_vrr_and_soundbar_port(self):
        rows = load_50_rows()
        g6 = next(row for row in rows if row["code"] == "OLED55G6PLA")
        self.assertEqual(native_refresh(g6), 120)
        self.assertIn("eARC on HDMI 2", g6["hdmi"])
        self.assertEqual(g6["hdr"], "Dolby Vision, HDR10, HLG")
        for lang in ("en", "hi"):
            result = detail_page(g6, rows, "", lang)
            self.assertIn("48.5 × 26.3", result)
            self.assertIn("VESA 300 × 200", result)
            self.assertIn("165 Hz", result)
            self.assertIn("MR26", result)
            self.assertIn(g6["official"], result)

    def test_tv_footer_is_localized_and_scoped_to_tv_routes(self):
        with TemporaryDirectory() as folder:
            root = Path(folder)
            for path, lang in (("tvs", "en"), ("hi/tvs", "hi"), ("phones", "en"), ("hi/phones", "hi")):
                target = root / path / "index.html"
                target.parent.mkdir(parents=True)
                target.write_text(f'<html lang="{lang}-IN"><link rel="canonical" href="/{path}/"><body><footer></footer></body></html>', encoding="utf-8")
            self.assertEqual(inject(root), 4)
            self.assertEqual(inject(root), 0)
            for path, expected, excluded in (
                ("tvs", "not tested these TVs", "RAM/storage"),
                ("hi/tvs", "TV खुद चलाकर", "RAM/स्टोरेज"),
                ("phones", "RAM/storage", "not tested these TVs"),
                ("hi/phones", "RAM/स्टोरेज", "TV खुद चलाकर"),
            ):
                markup = (root / path / "index.html").read_text(encoding="utf-8")
                self.assertIn(expected, markup)
                self.assertNotIn(excluded, markup)
                self.assertIn("As an Amazon Associate I earn from qualifying purchases", markup)

    def test_retailer_label_distinguishes_search_from_listing(self):
        self.assertEqual(store_cta("amazon", "https://www.amazon.in/s?k=55C6K", "en"), "Amazon search")
        self.assertEqual(store_cta("amazon", "https://www.amazon.in/dp/B012345678", "en"), "Amazon listing")
        self.assertEqual(store_cta("croma", "https://www.croma.com/search/?text=55C6K", "hi"), "Croma पर खोजें")
        self.assertEqual(store_cta("flipkart", "https://www.flipkart.com/tv/p/example", "hi"), "Flipkart की लिस्टिंग")

    def test_55_inch_examples_appear_before_all_model_cards(self):
        with TemporaryDirectory() as folder:
            root = Path(folder)
            build(root)
            for prefix, lang, title in (("", "en", "Three 55-inch TVs to compare by use"),
                                         ("hi/", "hi", "इस्तेमाल के हिसाब से तीन 55 इंच TV की तुलना")):
                markup = (root / prefix / "tvs/55-inch/index.html").read_text(encoding="utf-8")
                self.assertLess(markup.index(title), markup.index('class="tv-grid"'))
                introduction = markup.split('class="tv-grid"', 1)[0]
                for code in ("L55MC-IN", "55C6K", "K-55XR80M2"):
                    row = next(row for row in load_50_rows() if row.get("code") == code)
                    self.assertIn(model_route(row, lang), introduction)
                    self.assertIn(row["official"], introduction)

    def test_32_inch_exact_sources_and_locally_filtered_cards(self):
        from python.tv_dated_prices import tv_dated_prices
        rows = {row.get("code"): row for row in load_50_rows()}
        for code, width in (("UA32H4500FUXXL", "715.2"), ("UA32H4610FUXXL", "719.4")):
            row = rows[code]
            self.assertEqual(row["speaker_watts"], 20)
            self.assertIn("eARC", row["hdmi"])
            self.assertIn(width, row["sans_stand"])
            self.assertFalse(native_refresh(row))
        self.assertEqual(tv_dated_prices()["32HDGQMDDAQ"]["price"], 12399)
        with TemporaryDirectory() as folder:
            root = Path(folder)
            build(root)
            for prefix in ("", "hi/"):
                markup = (root / prefix / "tvs/32-inch/index.html").read_text()
                self.assertEqual(markup.count('class="tv32-result"'), 11)
                self.assertEqual(markup.count('"@type": "Question"'), 5)
                self.assertIn('id="tv32-filter"', markup)
                self.assertIn("itm247d6554b407b", markup)
                self.assertLess(markup.index("32S5K", markup.index('id="tv32-grid"')),
                                markup.index("32HDGQMDDAQ", markup.index('id="tv32-grid"')))

    def test_catalogue_artifact(self):
        with TemporaryDirectory() as folder:
            root = Path(folder)
            self.assertEqual(build(root), 64)
            target = root / "tvs/index.html"
            markup = target.read_text(encoding="utf-8")
            # Exact retailer links add a small, compressible dated price row per TV.
            import gzip
            self.assertLess(target.stat().st_size, 145_000)
            self.assertLess(len(gzip.compress(target.read_bytes())), 21_000)
            self.assertEqual(markup.count("<h1>"), 1)
            for name in ("size", "quality", "budget"):
                self.assertIn(f'src="/assets/tv-videos/tv-guide-{name}.mp4"', markup)
                self.assertTrue((Path(__file__).parent / f"assets/tv-videos/tv-guide-{name}.mp4").is_file())
            self.assertEqual(markup.count('preload="none"'), 1)
            self.assertLess(markup.find('id="panel-picker"'), markup.find('id="tv-guide-video"'))
            self.assertIn('hreflang="hi-IN" href="https://coupon-world.in/hi/tvs/"', markup)
            self.assertIn('<html lang="en-IN">', markup)
            hindi = (root / "hi/tvs/index.html").read_text(encoding="utf-8")
            self.assertIn('<html lang="hi-IN">', hindi)
            self.assertIn('<link rel="canonical" href="https://coupon-world.in/hi/tvs/">', hindi)
            self.assertEqual(hindi.count('class="tv50-card"'), 64)
            self.assertIn("भारत में सही स्मार्ट TV चुनें", hindi)
            self.assertNotIn("models compare", hindi)
            self.assertNotIn("मॉडल", markup.split("</head>", 1)[1].split('id="cr-payload"')[0])
            self.assertEqual(markup.count('class="tv50-card"'), 64)
            self.assertEqual(markup.count('rel="sponsored nofollow">Amazon'), 64)
            self.assertIn("<noscript>", markup)
            self.assertIn("Viewing distance", markup)
            self.assert_no_unattributed_prices(markup)
            self.assertIn('content="noindex,follow"', (root / "tvs/india-50/index.html").read_text(encoding="utf-8"))
            for detail in root.glob("tvs/*/index.html"):
                detail_markup = detail.read_text(encoding="utf-8")
                if "amazon.in" in detail_markup:
                    self.assertIn("As an Amazon Associate I earn from qualifying purchases", detail_markup, detail)
            schema = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', markup)[1])
            self.assertEqual(schema["@graph"][0]["numberOfItems"], 64)
            self.assertEqual(schema["@graph"][1]["@type"], "FAQPage")
            payload = json.loads(re.search(r'<script type="application/json" id="cr-payload">(.*?)</script>', markup, re.S)[1])
            self.assertGreaterEqual(len(payload["records"]), 4)
            self.assertEqual(markup.count('data-model="'), len(payload["records"]))
            routes = set()
            for row in load_50_rows():
                route = model_route(row)
                routes.add(route)
                detail = (root / route.strip("/") / "index.html").read_text(encoding="utf-8")
                self.assertEqual(detail.count("tag=guru07cc-21"), 1)
                self.assertIn("tv-detail-retailers", detail)
                self.assertTrue(any(low <= int(row["size"]) and (high is None or int(row["size"]) <= high)
                                    for _, low, high in DISTANCES))
                urls = shop_urls(row)
                for retailer, host in (("amazon", "amazon.in"), ("flipkart", "flipkart.com"), ("croma", "croma.com")):
                    url = urlsplit(urls[retailer])
                    self.assertIn(url.hostname, {host, "www." + host})
                    self.assertEqual(parse_qs(url.query).get("tag"), ["guru07cc-21"] if retailer == "amazon" else None)
            self.assertEqual(len(routes), 64)
            for key in ("gaming", "bright", "movies", "bedroom", "sound", "cricket"):
                self.assertEqual(f'<option value="{key}">' in markup, any(key in use_tags(row) for row in load_50_rows()))

    def test_compact_collection_has_exact_sizes_and_model_evidence(self):
        from collections import Counter
        from python.tv_compact_research import CHECKED, compact_rows
        from python.tv_picker import fields
        rows = compact_rows()
        self.assertEqual(Counter(row["size"] for row in rows), {32: 8, 42: 4})
        for row in rows:
            self.assertIsNone(row["observedPrice"])
            self.assertEqual(row["checked"], CHECKED)
            self.assertIn(source_kind(row["official"]), {"Manufacturer page"})
            self.assertTrue(row["standout"] and row["standout_hi"])
            if row["size"] == 42:
                self.assertEqual(native_refresh(row), 120)
                self.assertIn("4K 120 Hz", fields(row)["Gaming input"])
                self.assertIn("gaming", use_tags(row))
        with TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "sitemap.xml").write_text('<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"/>')
            build(root)
            for prefix in ("", "hi/"):
                hub = (root / f"{prefix}tvs/index.html").read_text()
                self.assertIn('name="model" type="search"', hub)
                self.assertIn('data-tv-size="32"', hub)
                self.assertIn('data-tv-size="42"', hub)
                self.assertIn('href="/' + prefix + 'tvs/42-inch/"', hub)
                for size, count in ((32, 11), (42, 4)):
                    guide = (root / f"{prefix}tvs/{size}-inch/index.html").read_text()
                    self.assertEqual(guide.count('class="tv50-card"'), count)
                    self.assertIn(f'?size={size}#picker', guide)
                sitemap = (root / "sitemap.xml").read_text()
                self.assertIn(f"https://coupon-world.in/{prefix}tvs/42-inch/", sitemap)
                for row in rows:
                    detail = (root / model_route(row, "hi" if prefix else "en").strip("/") / "index.html").read_text()
                    self.assertIn(row["standout_hi" if prefix else "standout"], detail)
                    self.assertIn(row["official"], detail)

    def test_grouped_browse_keeps_exact_static_links_and_distinct_panels(self):
        expected = {32: 11, 42: 4, 43: 14, 50: 2, 55: 22, 65: 5, 75: 4, 85: 1, 100: 1}
        rows = load_50_rows()
        with TemporaryDirectory() as folder:
            root = Path(folder)
            build(root)
            for lang in ("en", "hi"):
                prefix = "/hi" if lang == "hi" else ""
                markup = (root / f"{prefix.lstrip('/') + '/' if prefix else ''}tvs/index.html").read_text()
                self.assertNotIn(f'data-tv-size="52"', markup)
                self.assertLess(markup.index('id="grid"'), markup.index('id="panel-picker"'))
                self.assertSetEqual(set(re.findall(r'data-tv-size="(\d+)"', markup)), {str(v) for v in expected})
                for size, n in expected.items():
                    self.assertEqual(markup.count(f'class="tv50-card" data-size="{size}"'), n)
                for key, n in {"oled": 7, "qled": 14, "qd-mini-led": 9, "mini-led": 9, "led": 18, "not-documented": 7}.items():
                    self.assertIn(f'data-tv-panel="{key}"', markup)
                    self.assertEqual(markup.count(f'data-panel="{key}"'), n)
                self.assertEqual(re.findall(r'<details class="tv-size-group[^>]+\sopen(?:[\s=>])', markup), [])
                links = re.findall(r'<h3><a href="([^"]+)"', markup)
                self.assertCountEqual(links, [model_route(row, lang) for row in rows])
                self.assertIn(f'rel="canonical" href="https://coupon-world.in{prefix}/tvs/"', markup)
                self.assertIn('name="robots" content="index,follow"', markup)

    def test_tags(self):
        row = {"size": 43, "technology": "QD Mini-LED", "refresh": "120Hz",
               "hdmi": "HDMI 2.1", "hdr": "Dolby Vision", "speaker_watts": 40}
        self.assertEqual(set(use_tags(row)), {"gaming", "bright", "movies", "bedroom", "sound", "cricket"})
        for refresh in ("120Hz claim; verify", "60Hz (DLG 120Hz)", "Not verified"):
            self.assertNotIn("gaming", use_tags(dict(row, refresh=refresh)))
        self.assertNotIn("gaming", use_tags(dict(row, hdmi="3 HDMI")))
        self.assertNotIn("sound", use_tags(dict(row, speaker_watts=20)))
        self.assertIn("gaming", use_tags(dict(row, hdmi="4 (4K 120Hz, eARC, VRR, ALLM)")))
        self.assertIn("gaming", use_tags(dict(row, hdmi="4 (4K 144Hz)")))
        self.assertNotIn("gaming", use_tags(dict(row, hdmi="4 (4K 60Hz)")))

    def test_manufacturer_overrides(self):
        rows = {row.get("code"): row for row in load_50_rows()}
        self.assertIn("120 Hz per retailer", rows["QA55QN90FAULXL"]["refresh"])
        self.assertEqual(native_refresh(rows["55C6K"]), 144)
        self.assertIn("gaming", use_tags(rows["55C6K"]))
        self.assertIn("port numbers not specified", rows["55C6K"]["hdmi"])
        self.assertEqual(native_refresh(rows["K-55S25M2"]), 50)
        self.assertIn("4K input up to 60 Hz", rows["K-55S25M2"]["hdmi"])
        self.assertNotIn("gaming", use_tags(rows["K-55S25M2"]))
        xr35 = rows["K-55XR35M2"]
        self.assertEqual(native_refresh(xr35), 120)
        self.assertIn("HDMI 1–4", xr35["hdmi"])
        self.assertIn("eARC on HDMI 3", xr35["hdmi"])
        self.assertIn("gaming", use_tags(xr35))
        self.assertEqual(xr35["official"], "https://www.sony.co.in/bravia/products/bravia-3m2-xr35m2/spec")
        self.assertIn("HDMI 1–4", rows["QA55QN90FAULXL"]["hdmi"])
        self.assertIsNone(native_refresh(rows["QA55QN90FAULXL"]))
        self.assertNotIn("gaming", use_tags(rows["QA55QN90FAULXL"]))
        qn80 = rows["QA55QN80HAULXL"]
        self.assertIn("144 Hz on HDMI 1–4", qn80["hdmi"])
        self.assertIsNone(native_refresh(qn80))
        self.assertNotIn("gaming", use_tags(qn80))
        self.assertIn("bright", use_tags(qn80))
        self.assertEqual(qn80["mount"], "VESA 300 × 200 mm")
        for code in ("OLED55C6PLA", "OLED55G6PLA", "K-55XR80M2", "65Q6C"):
            self.assertIn("gaming", use_tags(rows[code]), code)

    def test_detail_pages_label_sources_and_art(self):
        self.assertEqual(source_kind("https://www.samsung.com/in/tvs/x/"), "Manufacturer page")
        self.assertEqual(source_kind("https://www.croma.com/x/p/1"), "Retailer listing")
        self.assertEqual(source_kind("https://www.smartprix.com/tvs/x"), "Third-party spec listing")
        self.assertEqual(source_kind(""), "")
        rows = load_50_rows()
        for row in rows:
            markup = detail_page(row, rows, "")
            self.assertIn(f'content="{"index" if solid(row) else "noindex"},follow"', markup)
            english_markup = detail_page(row, rows, "", "en")
            if row.get("code") == "K-55XR35M2":
                self.assertNotIn("tv-3d-960.webp", markup)
                self.assertNotIn("tv-3d-960.webp", english_markup)
                self.assertIn('id="tv-buyer-answers"', markup)
                self.assertIn("फिटिंग का सांकेतिक चित्र", markup)
            elif row.get("code") == "K-55XR80M2":
                for variant in (markup, english_markup):
                    self.assertNotIn("tv-3d-960.webp", variant)
                    self.assertIn('id="sony8-soundbar"', variant)
                    self.assertIn("122.4 × 72.2 × 27.5", variant)
                    self.assertIn("122.4 × 78.3 × 27.5", variant)
                    self.assertIn("6.1", variant)
                    self.assertIn("50 W", variant)
            elif row.get("code") == "L55MC-IN":
                for variant in (markup, english_markup):
                    self.assertNotIn("tv-3d-960.webp", variant)
                    self.assertIn('id="xia-dth"', variant)
                    for choice in ("hdmi", "av", "unsure"):
                        self.assertEqual(variant.count(f'id="xia-dth-{choice}"'), 1)
                        self.assertIn(f'href="#xia-dth-{choice}"', variant)
                    self.assertIn("31.2", variant)
                    self.assertIn("DLG 120 Hz", variant)
                self.assertIn('href="/hi/tvs/xiaomi-l55mc-fsmin/"', markup)
                self.assertIn('href="/tvs/tcl-55c6k/"', english_markup)
            elif row.get("code") in {"55M70UHMINI", "55E75Q"}:
                for variant in (markup, english_markup):
                    self.assertNotIn("tv-3d-960.webp", variant)
                    if row["code"] == "55M70UHMINI":
                        for token in ('id="m70-shelf"', "24.0", "31.2", "7.2", "50 W", "60 Hz"):
                            self.assertIn(token, variant)
                    else:
                        for token in ('id="e75-app-check"', "VIDAA", "60 Hz", "itm9d2a6c891ca7b"):
                            self.assertIn(token, variant)
                        self.assertEqual(variant.count('type="checkbox"'), 3)
            elif row.get("code") == "QA55QN80HAULXL":
                for variant in (markup, english_markup):
                    self.assertNotIn("tv-3d-960.webp", variant)
                    self.assertIn('id="qn80h-daylight"', variant)
                    self.assertIn('class="qn80-seats"', variant)
                    self.assertIn('103 × 21.8', variant)
            elif row.get("code") in {"KD-32W835", "L75MC-IN"}:
                cue = "tv-car-pickup" if row["code"] == "KD-32W835" else "tv-delivery-slot"
                for variant in (markup, english_markup):
                    self.assertNotIn("tv-3d-960.webp", variant)
                    self.assertIn(f'id="{cue}"', variant)
            elif row.get("code") == "55C6K":
                self.assertIn('class="c6k-demo"', markup)
                self.assertIn('class="c6k-demo"', english_markup)
                self.assertNotIn('class="hdmi-map"', english_markup)
                self.assertIn('id="c6k-pc"', english_markup)
                self.assertIn('does not number', english_markup)
            else:
                self.assertIn("tv-3d-960.webp", markup)
                self.assertIn("चित्र — किसी ब्रांड", markup)
                self.assertIn("Illustration", english_markup)
            if not row.get("official"):
                self.assertIn("model-specific page दर्ज नहीं", markup)
            if "smartprix" in str(row.get("official")):
                english = detail_page(row, rows, "", "en")
                self.assertIn("Third-party spec listing", english)
                self.assertNotIn("Manufacturer page", english)
                self.assertIn("दूसरी वेबसाइट की लिस्टिंग", markup)
                self.assertNotIn("कंपनी का पेज", markup)

    def test_sony_pilot_uses_local_lazy_artwork_in_both_languages(self):
        rows = load_50_rows()
        sony = next(row for row in rows if row.get("code") == "K-55XR35M2")
        for lang in ("en", "hi"):
            markup = detail_page(sony, rows, "", lang)
            self.assertNotIn("data:image/", markup)
            for kind in ("fit", "specs"):
                path = f"/assets/tv-illustrations/sony-k-55xr35m2-{kind}-{lang}.webp"
                self.assertRegex(markup, r'<img [^>]*loading="lazy"[^>]*src="' + re.escape(path))
                self.assertTrue(Path(path.lstrip("/")).is_file())
            self.assertIn("50 Hz", markup)
            self.assertIn("60 Hz", markup)
            self.assertIn('id="tv-buyer-answers"', markup)

    def test_size_guides(self):
        from python.tv_picker import SIZE_GUIDES
        with TemporaryDirectory() as folder:
            root = Path(folder)
            build(root)
            rows = load_50_rows()
            for size in SIZE_GUIDES:
                markup = (root / f"tvs/{size}-inch/index.html").read_text(encoding="utf-8")
                count = sum(int(row["size"]) == size for row in rows)
                self.assertEqual(markup.count('class="tv50-card"'), count)
                self.assertEqual(len(re.findall(r'href="https://www\.amazon\.in/[^"]*tag=guru07cc-21', markup)), count)
                self.assertIn("As an Amazon Associate", markup)
                self.assertEqual(markup.count("<h1>"), 1)
                self.assert_no_unattributed_prices(markup)
                json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', markup)[1])
                robots = re.search(r'name="robots" content="([^"]+)"', markup)[1]
                self.assertEqual(robots.startswith("noindex"), count < 3)


if __name__ == "__main__":
    unittest.main()
