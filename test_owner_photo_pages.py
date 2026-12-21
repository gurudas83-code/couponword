"""Owner in-store photos appear on their registered pages with an honest caption."""
from python.owner_phone_photos import detail_assignments, load
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PUBLIC = ROOT / "public"


class OwnerPhotoPagesTests(unittest.TestCase):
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
            self.assertEqual(html.count('class="cw-owner-photo"'), 1, route)
            self.assertIn(row["photo"], html)
            caption = "Coupon World ने स्टोर में ख़ुद ली है" if route.startswith("/hi/") else "In-store photo taken by Coupon World"
            self.assertIn(caption, html)
            self.assertNotIn("/assets/new-mobile-art/", html.split('class="cw-owner-photo"')[1][:400])


if __name__ == "__main__":
    unittest.main()
