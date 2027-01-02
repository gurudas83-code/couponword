"""Guides answer their own question, old addresses lead somewhere, sitemap dates are real."""
import itertools
import re
import unittest
from datetime import date
from pathlib import Path

from python.index_focus import HELD_FOLDERS, SITE, SUCCESSORS, TOPICS, _by_band, _memory, last_changed, releasable

PUBLIC = Path(__file__).resolve().parent / "public"


class Rules(unittest.TestCase):
    def test_unknown_figures_are_not_counted_as_no(self):
        phones = [{"p": [9000], "s": {"hz": 120}}, {"p": [9000], "s": {}}]
        self.assertIn("1 of 1", _by_band(phones, (("x", "x", "hz", lambda v: v >= 120),), False, "t"))

    def test_a_date_is_never_in_the_future_and_never_invented(self):
        self.assertEqual(last_changed("/x/", '<time datetime="2999-01-01">', "2026-11-03"), "2026-11-03")
        self.assertEqual(last_changed("/x/", "<p>text</p>"), "")

    def test_memory_gap_needs_same_store_and_day(self):
        phone = {"n": "A One", "u": "/phones/a-one/", "s": {}}
        row = lambda rom, price, seen: {"phone": phone, "ram": 8, "rom": rom, "store": "Amazon", "price": price, "seen": seen}
        self.assertEqual(_memory([row(128, 1, "2026-11-17"), row(256, 2, "2026-11-19")], PUBLIC, False, "rom"), ("", ""))


@unittest.skipUnless((PUBLIC / "sitemap.xml").is_file(), "build public/ first")
class Built(unittest.TestCase):
    def test_topic_guides_no_longer_share_one_price_list(self):
        for prefix in ("", "hi/"):
            blocks = []
            for slug in TOPICS:
                markup = (PUBLIC / f"{prefix}seo/{slug}.html").read_text("utf-8")
                if 'http-equiv="refresh"' in markup:
                    continue  # merged into another guide
                self.assertNotIn('id="budget-lanes-title"', markup, slug)
                if slug == "phone-price-stock-verification":
                    # Its two-store table needed Amazon amounts, which we may not show.
                    self.assertNotRegex(re.sub(r"<[^>]+>", " ", markup), r"₹[\d,]+ +Amazon")
                    if 'class="cw-topic"' not in markup:
                        continue
                blocks.append(re.search(r'<section class="cw-topic".*?</section>', markup, re.S).group(0))
            for a, b in itertools.combinations(blocks, 2):
                self.assertNotEqual(re.search(r"<h2>.*?</h2>", a).group(0), re.search(r"<h2>.*?</h2>", b).group(0))

    def test_old_addresses_reach_a_finished_page_in_one_step(self):
        for old in SUCCESSORS:
            page = PUBLIC / old.strip("/") / "index.html" if old.endswith("/") else PUBLIC / old.strip("/")
            new = re.search(r'content="0; url=([^"]+)"', page.read_text("utf-8")).group(1)
            self.assertNotIn('http-equiv="refresh"', (PUBLIC / new.strip("/") / "index.html").read_text("utf-8"))

    def test_no_link_points_at_a_forwarded_listing(self):
        moved = {"/products/" + p.parent.name + "/" for p in (PUBLIC / "products").glob("*/index.html") if 'http-equiv="refresh"' in p.read_text("utf-8")}
        self.assertGreater(len(moved), 15)
        for page in PUBLIC.rglob("*.html"):
            if 'http-equiv="refresh"' not in (text := page.read_text("utf-8")):
                self.assertFalse(moved & set(re.findall(r'href="(/products/[^"#?]+)"', text)), page)

    def test_released_phone_pages_are_full_and_listed(self):
        import json
        xml = (PUBLIC / "sitemap.xml").read_text("utf-8")
        phones = json.loads((PUBLIC / "data/assistant_knowledge.json").read_text("utf-8"))["phones"]
        for row in phones:
            if row["u"].startswith(HELD_FOLDERS) and "#" not in row["u"] and row.get("s"):
                markup = (PUBLIC / row["u"].strip("/") / "index.html").read_text("utf-8")
                listed = f"{SITE}{row['u']}<" in xml
                self.assertEqual("noindex" not in re.search(r'<meta name="robots"[^>]*>', markup).group(0), listed, row["u"])
                self.assertTrue(listed or not releasable(row, markup), row["u"])

    def test_sitemap_dates(self):
        xml = (PUBLIC / "sitemap.xml").read_text("utf-8")
        dates = re.findall(r"lastmod>([^<]+)</", xml)
        self.assertGreater(len(dates), .9 * xml.count(SITE))
        self.assertLessEqual(max(dates), date.today().isoformat())


if __name__ == "__main__":
    unittest.main()
