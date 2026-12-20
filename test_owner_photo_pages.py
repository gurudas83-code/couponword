"""Owner in-store photos appear on their registered pages with an honest caption."""
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PUBLIC = ROOT / "public"


class OwnerPhotoPagesTests(unittest.TestCase):
    def test_registered_pages_show_owner_photo_not_illustration(self):
        rows = json.loads((ROOT / "data/owner_photo_pages.json").read_text(encoding="utf-8"))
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
