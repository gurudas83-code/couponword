"""Owner photos appear on their registered pages with an accurate caption."""
from python.owner_phone_photos import detail_assignments, load
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PUBLIC = ROOT / "public"


class OwnerPhotoPagesTests(unittest.TestCase):
    @unittest.skipUnless((PUBLIC / "phones/all/index.html").is_file(), "build public/ first")
    def test_store_demo_photos_on_exact_models(self):
        owners = load(ROOT)
        for key, slug, detail_folders in (
            ("realme|16x 5g", "realme-16x-5g", ("phones", "hi/phones")),
            ("xiaomi redmi|redmi note 17 5g", "redmi-note-17-5g", ("phones",)),
        ):
            row = owners[key]
            self.assertIn(f"/assets/phone-photos/{slug}.webp", [view["url"] for view in (row, *row.get("closeups", []))])
            src = f'src="{row["url"]}"'
            for folder in ("phones", "hi/phones"):
                listing = (PUBLIC / folder / "all/index.html").read_text("utf-8")
                card = listing.split(f'id="{slug}"', 1)[1].split("</article>", 1)[0]
                self.assertEqual(listing.count(src), 1)
                self.assertIn(src, card)
            for folder in detail_folders:
                detail = (PUBLIC / folder / slug / "index.html").read_text("utf-8")
                self.assertEqual(detail.count(src), 1)
                self.assertIn(f'href="{row["url"]}"', detail)
                self.assertIn(row["alt_hi" if folder == "hi/phones" else "alt"], detail)
                self.assertIn("© Coupon World", detail)

    def test_s25_ultra_owner_gallery(self):
        from python.front_price_photo import photo
        from python.owner_phone_photos import catalogue_photos
        from python.phone_fact_pages import _photo_html
        key = "samsung|galaxy s25 ultra"
        row = catalogue_photos(ROOT)[key]
        name = "Samsung Galaxy S25 Ultra"
        self.assertEqual(row["url"], "/assets/phone-photos/samsung-galaxy-s25-ultra-rear.webp")
        self.assertEqual(len(row["closeups"]), 2)
        for hi in (False, True):
            html = _photo_html(name, row, hi)
            self.assertEqual(html.count("<img "), 3)
            for view in (row, *row["closeups"]):
                self.assertIn(view["alt_hi" if hi else "alt"], html)
                self.assertIn(f'href="{view["url"]}"', html)
            self.assertNotIn("स्टोर" if hi else "In-store", photo(key, name, hindi=hi))

    @unittest.skipUnless((PUBLIC / "phones/all/index.html").is_file(), "build public/ first")
    def test_s25_ultra_gallery_is_reachable_from_both_lists(self):
        row = load(ROOT)["samsung|galaxy s25 ultra"]
        route = "/phones/samsung-galaxy-s25-ultra/"
        detail = (PUBLIC / route.strip("/") / "index.html").read_text("utf-8")
        self.assertEqual(detail.count('id="phone-photos"'), 1)
        self.assertNotIn("samsung-galaxy-s25-ultra.jpg", detail)
        for view in (row, *row["closeups"]):
            self.assertEqual(detail.count(f'src="{view["url"]}"'), 1)
            self.assertTrue((PUBLIC / view["url"].lstrip("/")).is_file())
        for folder, label in (("phones", "All photos"), ("hi/phones", "सभी फ़ोटो देखें")):
            page = (PUBLIC / folder / "all/index.html").read_text("utf-8")
            card = page.split('id="samsung-galaxy-s25-ultra"', 1)[1].split("</article>", 1)[0]
            self.assertEqual(page.count(f'src="{row["url"]}"'), 1)
            self.assertIn(f'src="{row["url"]}"', card)
            self.assertIn(f'#phone-photos">{label}</a>', card)

    @unittest.skipUnless((PUBLIC / "phones/all/index.html").is_file(), "build public/ first")
    def test_iphone_17_owner_gallery_in_both_languages(self):
        from python.owner_phone_photos import owner_assets
        row = load(ROOT)["apple|iphone 17"]
        self.assertEqual(len(row["closeups"]), 1)
        self.assertEqual(owner_assets(ROOT)["apple|iphone 17"][0], Path(row["url"]).name)
        for folder in ("phones", "hi/phones"):
            listing = (PUBLIC / folder / "all/index.html").read_text("utf-8")
            card = listing.split('id="apple-iphone-17"', 1)[1].split("</article>", 1)[0]
            self.assertIn(f'src="{row["url"]}"', card)
            page = (PUBLIC / folder / "apple-iphone-17/index.html").read_text("utf-8")
            self.assertEqual(page.count('id="phone-photos"'), 1)
            self.assertNotIn('src="/assets/phone-photos/apple-iphone-17.jpg"', page)
            for view in (row, *row["closeups"]):
                self.assertEqual(page.count(f'src="{view["url"]}"'), 1)
                self.assertIn(view["alt_hi" if folder.startswith("hi/") else "alt"], page)
                self.assertTrue((PUBLIC / view["url"].lstrip("/")).is_file())
            for other in (PUBLIC / folder).glob("apple-iphone-17-*/index.html"):
                self.assertNotIn(row["url"], other.read_text("utf-8"), str(other))

    @unittest.skipUnless((PUBLIC / "phones/all/index.html").is_file(), "build public/ first")
    def test_vivo_s2_fe_store_photos_replace_the_drawing_everywhere(self):
        row = load(ROOT)["vivo|s2 fe"]
        page = (PUBLIC / "phones/new-india-mobiles/vivo-s2-fe/index.html").read_text("utf-8")
        self.assertEqual(page.count('id="phone-photos"'), 1)
        for view in (row, *row["closeups"]):
            self.assertEqual(page.count(f'src="{view["url"]}"'), 1)
            self.assertIn("In-store photo of vivo S2 FE — " + view["alt"], page)
            self.assertTrue((PUBLIC / view["url"].lstrip("/")).is_file())
        for path in ("phones/new-india-mobiles", "phones/all", "hi/phones/all"):
            listing = (PUBLIC / path / "index.html").read_text("utf-8")
            self.assertEqual(listing.count(f'src="{row["url"]}"'), 1, path)
        for html in PUBLIC.rglob("*.html"):
            self.assertNotIn("recent-india-pairs/vivo-s2-fe", html.read_text("utf-8"), str(html))

    @unittest.skipUnless((PUBLIC / "phones/all/index.html").is_file(), "build public/ first")
    def test_christmas_store_photos_on_their_own_phones(self):
        owners = load(ROOT)
        for key, anchor, pages in (
            ("samsung|galaxy a27 5g", "samsung-galaxy-a27-5g", ("phones/samsung-galaxy-a27-5g", "hi/phones/samsung-galaxy-a27-5g")),
            ("samsung|galaxy a17 5g", "samsung-galaxy-a17-5g", ("phones/india-sales-coverage-2026/samsung-galaxy-a17-5g",)),
            ("page|vivo-v80-fe", "vivo-v80-fe", ("phones/vivo-v80-fe",)),
            ("motorola|signature 27", "motorola-signature-27", ("phones/new-india-mobiles/motorola-signature-27",)),
            ("page|redmi-note-17-pro-5g", "redmi-note-17-pro-5g", ("phones/redmi-note-17-pro-5g",)),
            ("page|redmi-note-17-pro-max-5g", "redmi-note-17-pro-max-5g", ("phones/redmi-note-17-pro-max-5g",)),
        ):
            row = owners[key]
            for page in pages:
                html = (PUBLIC / page / "index.html").read_text("utf-8")
                self.assertEqual(html.count('id="phone-photos"'), 1, page)
                self.assertNotIn("/assets/new-mobile-art/", html, page)
                for view in (row, *row.get("closeups", [])):
                    self.assertEqual(html.count(f'src="{view["url"]}"'), 1, page)
            for folder in ("phones", "hi/phones"):
                listing = (PUBLIC / folder / "all/index.html").read_text("utf-8")
                card = listing.split(f'id="{anchor}"', 1)[1].split("</article>", 1)[0]
                self.assertIn(f'src="{row["url"]}"', card)
                self.assertEqual(listing.count(f'src="{row["url"]}"'), 1)

    def test_single_model_asset_used_on_home_catalogue_and_detail(self):
        from python.front_price_photo import photos
        from python.phone_repository import OWNER_CARD_PHOTOS
        owners = load(ROOT)
        self.assertEqual(set(owners), set(OWNER_CARD_PHOTOS))
        for key, asset in owners.items():
            self.assertEqual(photos()[key]["url"], asset["url"])
            self.assertEqual("/assets/phone-photos/" + OWNER_CARD_PHOTOS[key][0], asset["url"])
        self.assertNotIn("oppo|a6x 5g", owners)

    def test_existing_recent_phone_detail_photos_match_registry(self):
        if not (PUBLIC / "phones/new-india-mobiles/index.html").is_file():
            self.skipTest("public build not present")
        keys = (
            "oppo|f35 5g", "oppo|f35 pro 5g", "oppo|find x10", "oppo|find x10 pro max",
            "realme|16 5g", "realme|16t 5g",
        )
        data = load(ROOT)
        for key in keys:
            row = data[key]
            slug = Path(row["url"]).stem
            html = (PUBLIC / f"phones/new-india-mobiles/{slug}/index.html").read_text(encoding="utf-8")
            self.assertEqual(html.count(f'src="{row["url"]}"'), 1, key)
            self.assertIn("In-store photo of ", html, key)
            self.assertTrue((PUBLIC / row["url"].lstrip("/")).is_file(), key)

    def test_registered_pages_show_owner_photo_not_illustration(self):
        rows = detail_assignments(ROOT)
        for route, row in rows.items():
            self.assertTrue((ROOT / row["photo"].lstrip("/")).is_file(), route)
            page = PUBLIC / route.strip("/") / "index.html"
            if not page.is_file():
                self.skipTest("public build not present")
            html = page.read_text(encoding="utf-8")
            if row.get("closeups"):
                self.assertEqual(html.count('id="phone-photos"'), 1, route)
                continue
            self.assertEqual(html.count('class="cw-owner-photo"'), 1, route)
            self.assertIn(row["photo"], html)
            caption = "Coupon World ने स्टोर में ख़ुद ली है" if route.startswith("/hi/") else "In-store photo taken by Coupon World"
            self.assertIn(caption, html)
            self.assertNotIn("/assets/new-mobile-art/", html.split('class="cw-owner-photo"')[1][:400])


if __name__ == "__main__":
    unittest.main()
