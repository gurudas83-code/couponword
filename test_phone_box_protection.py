import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from python.phone_box_protection import _block, _rating, publish, FEEDS
import json


def card(key, rating=None, *, label=None, status=None, url="https://www.samsung.com/in/model/"):
    result = {"model_key": key, "model": label or "Galaxy A56 5G", "brand": "samsung"}
    if rating:
        result["specifications"] = {"ip_rating": {"value": rating, "source_url": url, "status": status}}
    return result


class BuyerExtrasTests(unittest.TestCase):
    def test_ip_types_are_different_tests(self):
        for token, text in (("IP65", "water-jet tests, not immersion"),
                            ("IP67", "temporary immersion in a lab test"),
                            ("IP68", "maker’s stated limits"),
                            ("IP69", "high-pressure, high-temperature")):
            with self.subTest(token=token):
                html = _block([card("test", token)], None, 0)
                self.assertIn(text, html)
                # The IP caveat now lives once in the page footer disclaimer.
                self.assertNotIn("not a waterproof guarantee", html)

    def test_conflicts_and_unresolved_fail_closed(self):
        for cards in ([card("x", "IP64", status="conflicting")],
                      [card("x", "IP54 or IP64; not confirmed")],
                      [card("x", "IP64", url="http://samsung.example")],
                      [card("x", "IP54"), card("y", "IP64")]):
            self.assertEqual(_rating(cards), ((), None))
            self.assertIn("No exact IP rating verified", _block(cards, None, 0))

    def test_exact_p4_lite_and_x7_pro_box_notes(self):
        from python.phone_box_protection import DATA
        manifest = json.loads(DATA.read_text(encoding="utf-8"))
        self.assertEqual(manifest["poco|x7 pro"], manifest["poco|x7 pro 5g"])
        for lang in (0, 1):
            realme = _block([], manifest["realme|p4 lite 5g"], lang)
            poco = _block([], manifest["poco|x7 pro"], lang)
            self.assertIn("realme-p4-lite-5g/specs", realme)
            self.assertIn("itm83a82908d7dbb", poco)
            self.assertIn("90 W", poco)
            self.assertNotIn("15 W charger", realme)
            self.assertNotIn("15 W चार्जर", realme)

    def test_fact_page_exact_p4_and_note15_pack_notes(self):
        from python.phone_fact_pages import _entries
        for hi in (False, True):
            for key, source, phrase in (
                ("realme|p4 pro", "realme-p4-pro-5g/specs", "80 W"),
                ("realme|p4x", "realme-p4x-5g/specs", "चार्जर" if hi else "Charger"),
                ("redmi|redmi note 15 5g", "redmi-note-15-5g/specs", "45 W"),
            ):
                with self.subTest(key=key, hi=hi):
                    rows = _entries({"keys": [key], "rows": {}}, {}, hi)
                    pack = next(row for row in rows if row["key"] == "in_box")
                    self.assertIn(source, pack["source"])
                    self.assertIn(phrase, pack["value"])
                    if key == "realme|p4x":
                        self.assertNotIn("45 W charger", pack["value"])
                        self.assertNotIn("45 W चार्जर", pack["value"])
        self.assertEqual(_entries({"keys": ["realme|p4 lite"], "rows": {}}, {}, False), [])

    def test_jan2_four_exact_box_notes(self):
        from python.phone_box_protection import DATA
        manifest = json.loads(DATA.read_text(encoding="utf-8"))
        for lang in (0, 1):
            for key, source, text in (
                ("realme|p3", "realme-p3-5g/specs", "45 W"),
                ("motorola|moto g86 power", "moto-g-86-power/p?idsku=562", "33 W"),
                ("oneplus|nord ce 6 lite 5g", "sku=5011121838", "SUPERVOOC"),
                ("oppo|k13 turbo 5g", "k13-turbo/specs/", "80 W"),
            ):
                with self.subTest(key=key, lang=lang):
                    html = _block([], manifest[key], lang)
                    self.assertIn(source, html)
                    self.assertIn(text, html)
                    if key in ("oneplus|nord ce 6 lite 5g", "oppo|k13 turbo 5g"):
                        self.assertNotIn("45 W charger", html)
                        self.assertNotIn("80 W charger", html)

    def test_scoped_build_works_in_both_languages_without_new_routes(self):
        with TemporaryDirectory() as d:
            root = Path(d)
            data = root / "data"
            data.mkdir()
            row = card("samsung|galaxy a56 5g", "IP67")
            (data / FEEDS[0]).write_text(json.dumps({"model_cards": [row]}))
            for feed in FEEDS[1:]:
                (data / feed).write_text(json.dumps({"model_cards": []}))
            route = "/phones/samsung-galaxy-a56-5g/"
            (data / "phone_directory.json").write_text(json.dumps({"phones": {row["model_key"]: {"url": route}}}))
            pages = [route, "/hi" + route, "/phones/unrelated/"]
            originals = {}
            for path in pages:
                p = root / path.strip("/") / "index.html"
                p.parent.mkdir(parents=True)
                originals[path] = f'<head><link rel="canonical" href="https://coupon-world.in{path}"></head><body><h1>Phone</h1><section id="specifications">Specs</section></body>'
                p.write_text(originals[path])
            out = publish(root)
            self.assertEqual(len(out["pages"]), 2)
            self.assertEqual(len(out["box_pages"]), 2)
            self.assertIn("Sold separately", (root / route.strip("/") / "index.html").read_text())
            self.assertIn("अलग से लेना होगा", (root / ("hi" + route) / "index.html").read_text())
            self.assertEqual((root / "phones/unrelated/index.html").read_text(), originals[pages[-1]])
            self.assertEqual(publish(root)["pages"], [])
