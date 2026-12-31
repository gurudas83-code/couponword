"""The finished site must read as one site: one menu, one phone list, no dead ends."""
import json
import re
import unittest
from collections import Counter
from html import unescape
from pathlib import Path
from urllib.parse import unquote, urljoin, urlsplit

ROOT = Path(__file__).resolve().parent
PUBLIC = ROOT / "public"
SITE = "https://coupon-world.in"
FORWARD = re.compile(r"""http-equiv=["']?refresh["']?[^>]*url=([^"'>]+)""", re.I)


def route_of(path):
    return "/" + path.relative_to(PUBLIC).as_posix().removesuffix("index.html")


class SiteFlowTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.all = {route_of(p): p.read_text(encoding="utf-8") for p in PUBLIC.rglob("*.html")}
        cls.moved = {r: unescape(m.group(1)) for r, s in cls.all.items() if (m := FORWARD.search(s))}
        cls.pages = {r: s for r, s in cls.all.items() if r not in cls.moved and "<h1" in s}

    def test_every_page_has_exactly_one_menu_and_language_switch(self):
        for route, page in self.pages.items():
            with self.subTest(route=route):
                self.assertEqual(page.count('class="cwg-bar"'), 1)
                self.assertEqual(len(re.findall(r"<h1\b", page)), 1)
                other = re.search(r'class="cwg-l" href="([^"#]+)', page).group(1)
                self.assertIn(other, self.pages)
                self.assertNotEqual(other.startswith("/hi/"), route.startswith("/hi/"))

    def test_menus_are_identical_in_each_language(self):
        menus = Counter()
        for route, page in self.pages.items():
            nav = re.search(r'<nav class="cwg-nav".*?</nav>', page, re.S).group(0)
            menus[(route.startswith("/hi/"), tuple(re.findall(r'href="([^"]+)"', nav)))] += 1
        self.assertEqual(len(menus), 2)

    def test_no_internal_link_is_broken_or_takes_a_detour(self):
        bad = set()
        for route, page in self.pages.items():
            markup = re.sub(r"(?s)<script.*?</script>", "", page)
            for href in re.findall(r'<a\b[^>]*?href="([^"]*)"', markup):
                url = urlsplit(urljoin(SITE + route, unescape(href)))
                if url.netloc != "coupon-world.in":
                    continue
                target = unquote(url.path).replace("/index.html", "/")
                if target in self.moved or not (target in self.all or (PUBLIC / target.lstrip("/")).is_file()):
                    bad.add((route, href))
        self.assertEqual(sorted(bad)[:10], [])

    def test_forwards_end_on_a_real_page_in_one_step(self):
        for old, new in self.moved.items():
            with self.subTest(old=old):
                target = new.removeprefix(SITE).split("#")[0]
                self.assertNotEqual(old, target)
                self.assertIn(target, self.pages)
                self.assertNotIn(f"<loc>{SITE}{old}</loc>", (PUBLIC / "sitemap.xml").read_text(encoding="utf-8"))

    def test_both_phone_lists_hold_every_phone_with_filters(self):
        ids = {}
        for route in ("/phones/all/", "/hi/phones/all/"):
            page = self.pages[route]
            ids[route] = re.findall(r'<article class="repo-phone" id="([^"]+)"', page)
            self.assertGreaterEqual(len(ids[route]), 250)
            for control in ("repo-query", "cwl-budget", "cwl-need", "cwl-sort", "cwl-reset"):
                self.assertEqual(page.count(f'id="{control}"'), 1, control)
            self.assertGreater(len(re.findall(r'<article [^>]*data-f="(?:[^|"]*\|){10}\d+"', page)), 100)
        self.assertEqual(*ids.values())

    def test_a_phone_has_one_page_per_language(self):
        directory = json.loads((PUBLIC / "data/phone_directory.json").read_text(encoding="utf-8"))["phones"]
        for entry in directory.values():
            self.assertIn(entry["url"].split("#")[0], self.pages, entry["name"])


if __name__ == "__main__":
    unittest.main()
