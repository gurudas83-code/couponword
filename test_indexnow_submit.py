import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from scripts import indexnow_submit as ix


class IndexNowTests(unittest.TestCase):
    def site(self, folder):
        root = Path(folder)
        (root / "tvs").mkdir()
        (root / "tvs/index.html").write_text("<h1>TVs</h1>", encoding="utf-8")
        (root / "index.html").write_text("<h1>Home</h1>", encoding="utf-8")
        (root / "private").mkdir()
        (root / "private/index.html").write_text("noindex", encoding="utf-8")
        (root / "sitemap.xml").write_text(
            "<urlset><url><loc>https://coupon-world.in/</loc></url>"
            "<url><loc>https://coupon-world.in/tvs/</loc></url></urlset>", encoding="utf-8")
        return root

    def test_only_sitemap_pages_and_only_changes(self):
        with tempfile.TemporaryDirectory() as folder:
            root = self.site(folder)
            current = ix.build_manifest(root)
            self.assertEqual(set(current), {"https://coupon-world.in/", "https://coupon-world.in/tvs/"})
            self.assertEqual(ix.changed_urls(current, None), sorted(current))
            previous = dict(current, **{"https://coupon-world.in/tvs/": "old"})
            self.assertEqual(ix.changed_urls(current, previous), ["https://coupon-world.in/tvs/"])
            self.assertEqual(ix.changed_urls(current, current), [])

    def test_prepare_writes_manifest_into_artifact(self):
        with tempfile.TemporaryDirectory() as folder:
            root = self.site(folder)
            out = Path(folder) / "urls.json"
            with patch.object(ix, "fetch_live_manifest", return_value={}):
                urls = ix.prepare(root, out)
            self.assertEqual(len(urls), 2)
            manifest = json.loads((root / ix.MANIFEST).read_text(encoding="utf-8"))
            self.assertEqual(len(manifest["pages"]), 2)
            self.assertEqual(json.loads(out.read_text(encoding="utf-8")), urls)

    def test_payload_and_key_file(self):
        body = ix.payload(["https://coupon-world.in/tvs/"])
        self.assertEqual(body["host"], "coupon-world.in")
        self.assertEqual(body["keyLocation"], f"https://coupon-world.in/{ix.KEY}.txt")
        key_file = Path(__file__).resolve().parent / f"{ix.KEY}.txt"
        self.assertEqual(key_file.read_text(encoding="utf-8").strip(), ix.KEY)

    def test_submit_without_changes_makes_no_request(self):
        with tempfile.TemporaryDirectory() as folder:
            out = Path(folder) / "urls.json"
            out.write_text("[]", encoding="utf-8")
            with patch.object(ix, "urlopen") as opener:
                self.assertEqual(ix.submit(out), 0)
            opener.assert_not_called()


if __name__ == "__main__":
    unittest.main()
