"""The master check must catch each fault it promises to catch."""
import json
import tempfile
import unittest
from pathlib import Path

from scripts import master_check as master
from scripts import refresh_queue

GOOD = '<html><head><title>{t}</title></head><body><h1>Heading</h1>{b}</body></html>'


class MasterCheckTests(unittest.TestCase):
    def test_every_release_test_is_included(self):
        modules, scripts = master.release_commands()
        self.assertGreater(len(modules), 70)
        self.assertGreater(len(scripts), 10)
        release = (master.ROOT / ".github/workflows/public-pages-artifact.yml").read_text("utf-8")
        for module in ("test_tv_picker_release", "test_new_phone_intake", "test_hindi_buyer_pages"):
            self.assertIn(module, release)
            self.assertIn(module, modules)

    def test_page_faults_are_found(self):
        def faults(body, title="A"):
            return master.check_pages({"/x/index.html": GOOD.format(t=title, b=body)})
        self.assertEqual(faults("<p>Fine</p>"), [])
        for body in ('<a href="https://www.amazon.in/dp/X">x</a>', "<h1>Two</h1>", "<p>Only 3 left</p>", "<td>None</td>", "<p>120 Hz Hz</p>"):
            self.assertEqual(len(faults(body)), 1, body)
        twins = {f"/{x}/index.html": GOOD.format(t="Same", b="") for x in "ab"}
        self.assertIn("same title", master.check_pages(twins)[0])

    def test_dead_links_are_found(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "a").mkdir()
            (root / "a/index.html").write_text("x", "utf-8")
            page = '<a href="/a/?q=1#z">ok</a><a href="/b/">dead</a><img src="/c.png"><a href="https://coupon-world.in/d/">dead</a>'
            self.assertEqual(len(master.check_links(root, {"/index.html": page})), 3)

    def test_release_markers_are_read_and_checked(self):
        targets, retired = master.release_markers()
        self.assertGreater(len(targets), 25)
        self.assertGreater(len(retired), 5)
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "data").mkdir()
            (root / "data/mobile_query_answer_coverage.json").write_text('{"answers": []}', "utf-8")
            self.assertGreaterEqual(len(master.check_markers(root)), len(targets))

    def test_recheck_ledger_refuses_poor_lines(self):
        good = {"checked": "2026-12-01", "result": "same", "source": "https://maker.com/x"}
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "l.json"
            def read(address, line):
                path.write_text(json.dumps({"pages": {address: line}}), "utf-8")
                return refresh_queue.ledger(path)
            self.assertEqual(len(read("/tvs/a-1/", good)), 1)
            for address, change in (("/about/", {}), ("/tvs/a/", {"checked": "2999-01-01"}), ("/tvs/a/", {"result": "ok"}),
                                    ("/tvs/a/", {"source": ""}), ("/tvs/a/", {"result": "fixed"})):
                with self.assertRaises(ValueError):
                    read(address, dict(good, **change))

    def test_queue_gives_every_kind_a_turn(self):
        rows = [{"kind": k, "page": f"/{k}{n}/"} for k in ("phone", "tv", "accessory") for n in range(9)]
        kinds = [r["kind"] for r in refresh_queue.pick(rows, 10)]
        self.assertEqual((kinds.count("phone"), kinds.count("tv"), kinds.count("accessory")), (6, 2, 2))


if __name__ == "__main__":
    unittest.main()
