"""The India phone repository lists every researched phone once, on one page."""
import json
import re
import unittest
from pathlib import Path

PUBLIC = Path(__file__).with_name("public")


@unittest.skipUnless((PUBLIC / "phones/all/index.html").is_file(), "build public/ first")
class PhoneRepositoryTests(unittest.TestCase):
    def setUp(self):
        self.html = (PUBLIC / "phones/all/index.html").read_text(encoding="utf-8")
        self.directory = json.loads((PUBLIC / "data/phone_directory.json").read_text(encoding="utf-8"))

    def test_every_phone_listed_once_with_a_working_link(self):
        cards = re.findall(r'<article class="repo-phone" id="([^"]+)"', self.html)
        self.assertGreaterEqual(len(cards), 240)  # the homepage says "240+"
        self.assertEqual(len(cards), len(set(cards)))
        self.assertIn(f"all {len(cards)} phones", self.html)
        for entry in self.directory["phones"].values():
            url = entry["url"]
            if url.startswith("/phones/all/#"):
                self.assertIn(f'id="{url.split("#", 1)[1]}"', self.html)
            else:
                self.assertTrue((PUBLIC / url.strip("/") / "index.html").is_file(), url)

    def test_a_colour_or_memory_version_is_not_counted_as_another_phone(self):
        import html
        names = [html.unescape(re.sub("<[^>]+>", "", n)) for n in re.findall(r"<h3>(.*?)</h3>", self.html)]
        variant = re.compile(r"\b\d+\s*(?:GB|TB)\b|\b(?:Smartphone|Mobile|Violet|Velvet|Moonlight|Sapphire|Bahama|"
                             r"Midnight|Frost|Thunder|Black|Blue|Green|Silver|Gold|White|Grey|Gray|Purple)\b", re.I)
        self.assertEqual([n for n in names if variant.search(n)], [])
        # "X" beside "X 5G" must be two different phones, confirmed here by name.
        low = {n.casefold() for n in names}
        pairs = {n for n in low if n + " 5g" in low}
        self.assertEqual(pairs, {"lava bold n2", "lava virat v1"})

    def test_every_published_phone_page_is_listed(self):
        linked = set(re.findall(r'href="(/phones/[^"#]+)"', self.html))
        names = {u["url"] for u in self.directory["phones"].values()}
        for route in ("phones", "phones/under-15000"):
            for page in (PUBLIC / route).glob("*/index.html"):
                text = page.read_text(encoding="utf-8")
                url = "/" + page.parent.relative_to(PUBLIC).as_posix() + "/"
                if "Full Specifications" in text.split("</h1>")[0] and "noindex" not in text:
                    self.assertTrue(url in linked or url in names, url)

    def test_brand_totals_match_the_cards_and_the_homepage(self):
        home = (PUBLIC / "index.html").read_text(encoding="utf-8")
        total = 0
        for anchor, body in re.findall(r'<section class="repo-brand" id="([^"]+)">(.*?)</section>', self.html, re.S):
            shown = int(re.search(r"<small>(\d+) phones?</small>", body).group(1))
            self.assertEqual(shown, body.count('<article class="repo-phone"'), anchor)
            total += shown
            if shown >= 4:
                self.assertRegex(home, rf'#{anchor}">[^<]+<small>{shown}</small>')
        self.assertEqual(total, self.directory["count"])
        self.assertIn(f"All {total} phones", home)

    def test_4g_phones_are_not_labelled_5g(self):
        for name, body in re.findall(r'data-name="([^"]+)">(.*?)</article>', self.html, re.S):
            if name.endswith(" 4g"):
                self.assertNotIn("<span>Network</span> 5G", body, name)

    def test_oem_press_photo_has_exact_model_attribution_and_local_asset(self):
        path = "/assets/phone-photos/google-pixel-8a-oem.webp"
        self.assertEqual(self.html.count(f'src="{path}"'), 1)
        pixel = self.html.split('id="google-pixel-8a"', 1)[1].split("</article>", 1)[0]
        self.assertIn(f'src="{path}"', pixel)
        self.assertIn('alt="Angled front view of the Google Pixel 8a in Obsidian"', pixel)
        self.assertIn('href="https://blog.google/image-library/">Source: Google.</a>', pixel)
        asset = (PUBLIC / path.lstrip("/")).read_bytes()
        self.assertEqual(asset[:4], b"RIFF")
        self.assertEqual(asset[8:12], b"WEBP")
        self.assertLess(len(asset), 25_000)

    def test_store_photos_match_exact_cards_and_resolve(self):
        from python.phone_repository import OWNER_CARD_PHOTOS, OWNER_PHOTO_DETAIL_LINKS
        self.assertGreaterEqual(len(OWNER_CARD_PHOTOS), 13)
        self.assertIn("samsung|galaxy s25 ultra", OWNER_CARD_PHOTOS)
        for key, (asset, width, height) in OWNER_CARD_PHOTOS.items():
            entry = self.directory["phones"][key]
            marker = f'data-name="{entry["name"].casefold()}">'
            card = self.html.split(marker, 1)[1].split("</article>", 1)[0]
            path = f"/assets/phone-photos/{asset}"
            self.assertEqual(self.html.count(f'src="{path}"'), 1)
            self.assertIn(f'src="{path}"', card)
            self.assertIn(f'width="{width}" height="{height}" loading="lazy"', card)
            self.assertTrue((PUBLIC / path.lstrip("/")).is_file(), asset)
            if key in OWNER_PHOTO_DETAIL_LINKS:
                target = OWNER_PHOTO_DETAIL_LINKS[key][0]
                self.assertIn(f'href="{target}"', card)
                self.assertIn(path, (PUBLIC / target.strip("/") / "index.html").read_text(encoding="utf-8"))
        self.assertNotIn("oppo-a6x-5g.jpg", self.html)

    def test_reachable_indexable_and_not_a_ranking(self):
        self.assertIn('name="robots" content="index,follow', self.html)
        self.assertIn("https://coupon-world.in/phones/all/", (PUBLIC / "sitemap.xml").read_text(encoding="utf-8"))
        for page in ("index.html", "phones/index.html", "seo/top-30-phone-research-india.html"):
            self.assertIn('href="/phones/all/"', (PUBLIC / page).read_text(encoding="utf-8"), page)
        self.assertIn("It is not a ranking", self.html)
        self.assertNotIn('"@type": "Offer"', self.html)


if __name__ == "__main__":
    unittest.main()
