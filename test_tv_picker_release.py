"""Contracts for the catalogue generated through the production entry point."""
import json
import re
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.parse import parse_qs, urlsplit

from python.tv_50_live_page import build, load_50_rows
from python.tv_picker import DISTANCES, detail_page, model_route, native_refresh, shop_urls, source_kind, use_tags


class TVPickerRelease(unittest.TestCase):
    def test_catalogue_artifact(self):
        with TemporaryDirectory() as folder:
            root = Path(folder)
            self.assertEqual(build(root), 64)
            target = root / "tvs/index.html"
            markup = target.read_text(encoding="utf-8")
            self.assertLess(target.stat().st_size, 140_000)
            self.assertEqual(markup.count("<h1>"), 1)
            for name in ("size", "quality", "budget"):
                self.assertIn(f'src="/assets/tv-videos/tv-guide-{name}.mp4"', markup)
                self.assertTrue((Path(__file__).parent / f"assets/tv-videos/tv-guide-{name}.mp4").is_file())
            self.assertEqual(markup.count('preload="none"'), 1)
            self.assertLess(markup.find('id="tv-guide-video"'), markup.find('id="picker"'))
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
            self.assertNotRegex(markup, r"(?i)best seller|only \d+ left|hurry|₹\s*\d")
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
        self.assertIsNone(native_refresh(rows["QA55QN90FAULXL"]))
        self.assertNotIn("gaming", use_tags(rows["QA55QN90FAULXL"]))
        for code in ("OLED55C6PLA", "OLED55G6PLA", "K-55XR80M2", "QA55QN80HAULXL", "65Q6C"):
            self.assertIn("gaming", use_tags(rows[code]), code)

    def test_detail_pages_label_sources_and_art(self):
        self.assertEqual(source_kind("https://www.samsung.com/in/tvs/x/"), "Manufacturer page")
        self.assertEqual(source_kind("https://www.croma.com/x/p/1"), "Retailer listing")
        self.assertEqual(source_kind("https://www.smartprix.com/tvs/x"), "Third-party spec listing")
        self.assertEqual(source_kind(""), "")
        rows = load_50_rows()
        for row in rows:
            markup = detail_page(row, rows, "")
            self.assertIn('content="noindex,follow"', markup)
            self.assertIn("tv-3d-960.webp", markup)
            self.assertIn("चित्र — किसी ब्रांड", markup)
            self.assertIn("Illustration", detail_page(row, rows, "", "en"))
            if not row.get("official"):
                self.assertIn("model-specific page दर्ज नहीं", markup)
            if "smartprix" in str(row.get("official")):
                english = detail_page(row, rows, "", "en")
                self.assertIn("Third-party spec listing", english)
                self.assertNotIn("Manufacturer page", english)
                self.assertIn("दूसरी वेबसाइट की लिस्टिंग", markup)
                self.assertNotIn("कंपनी का पेज", markup)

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
                self.assertNotRegex(markup, r"(?i)best seller|only \d+ left|hurry|₹\s*\d")
                json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', markup)[1])
                robots = re.search(r'name="robots" content="([^"]+)"', markup)[1]
                self.assertEqual(robots.startswith("noindex"), count < 3)


if __name__ == "__main__":
    unittest.main()
