"""Amazon prices may only be shown live from Amazon's own API, which this site does not use."""
import json
import tempfile
import unittest
from pathlib import Path

from scripts.build_public_pages import ROOT, _drop_amazon_amounts


class NoAmazonAmounts(unittest.TestCase):
    def test_amounts_go_and_links_stay(self):
        source = json.loads((ROOT / "data/retailer_price_observations.json").read_text("utf-8-sig"))
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder) / "data/retailer_price_observations.json"
            target.parent.mkdir()
            target.write_text(json.dumps(source), "utf-8")
            _drop_amazon_amounts(Path(folder))
            result = json.loads(target.read_text("utf-8"))

        def offers(payload, amazon):
            return [o for rows in payload["models"].values() for c in rows for o in c["offers"]
                    if (o["retailer"].casefold() == "amazon") is amazon]

        self.assertTrue(offers(result, True))
        self.assertEqual({o["price"] for o in offers(result, True)}, {None})
        self.assertFalse([p for o in offers(result, True) for p in o.get("history") or [] if p["price"]])
        self.assertEqual([o["product_url"] for o in offers(result, True)], [o["product_url"] for o in offers(source, True)])
        self.assertEqual(offers(result, False), offers(source, False))


if __name__ == "__main__":
    unittest.main()
