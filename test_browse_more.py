import tempfile
import unittest
from pathlib import Path

from python import browse_more


def page(root, route, h1, robots="index,follow"):
    path = root / route.lstrip("/") / "index.html"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(f'<html><head><meta name="robots" content="{robots}"></head><body><main><h1>{h1}</h1>'
                    '<section class="page-feedback">x</section></main></body></html>', encoding="utf-8")
    return path


class BrowseMoreTests(unittest.TestCase):
    def test_links_same_brand_and_guides_only_to_indexable_pages(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            a = page(root, "/phones/samsung-galaxy-a06-5g/", "Samsung Galaxy A06 5G specifications in India")
            page(root, "/phones/samsung-galaxy-m17-5g/", "Samsung Galaxy M17 5G specifications in India")
            page(root, "/phones/samsung-galaxy-f99/", "Samsung Galaxy F99 specifications in India", "noindex,follow")
            page(root, "/phones/oppo-a6x-5g/", "OPPO A6x 5G specifications in India")
            page(root, "/guides/smartphone-buying-guide/", "Guide")
            hi = page(root, "/hi/phones/samsung-galaxy-a06-5g/", "Samsung Galaxy A06 5G के स्पेसिफिकेशन")
            page(root, "/hi/phones/oppo-a6x-5g/", "OPPO A6x 5G के स्पेसिफिकेशन")
            changed = browse_more.apply(root)
            self.assertEqual(changed, 5)
            html = a.read_text(encoding="utf-8")
            self.assertIn('href="/phones/samsung-galaxy-m17-5g/">Samsung Galaxy M17 5G<', html)
            self.assertNotIn("galaxy-f99", html)
            self.assertIn('/guides/smartphone-buying-guide/', html)
            self.assertLess(html.index('id="browse-more"'), html.index('class="page-feedback"'))
            hindi = hi.read_text(encoding="utf-8")
            self.assertIn("और फोन देखें", hindi)
            self.assertIn('href="/hi/phones/oppo-a6x-5g/"', hindi)
            self.assertNotIn('href="/phones/', hindi)
            self.assertEqual(browse_more.apply(root), 0)


if __name__ == "__main__":
    unittest.main()
