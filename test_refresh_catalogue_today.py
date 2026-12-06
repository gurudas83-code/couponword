import unittest
from datetime import datetime, timezone
from urllib.error import HTTPError

from scripts.refresh_catalogue_today import collect, registered_cards, PINCODE

DAY = "2026-12-06"
TIME = datetime(2026, 12, 6, 13, 50, tzinfo=timezone.utc)
STAMP = TIME.isoformat()
PID = "MOBTESTEXACTSKU1"

def card(name):
    return {"model_key": "moto|" + name.lower(), "brand": "Moto", "model": name}

def listing(name, **updates):
    return dict({"id": PID, "name": f"Moto {name} (Blue, 128GB)", "brand": "Moto",
                 "quantity": "8GB RAM", "available": True, "offer_price": 14999,
                 "currency": "INR", "deeplink": f"https://www.flipkart.com/test/p/itmtest?pid={PID}"},
                **updates)

def observation(**updates):
    return dict({"retailer": "flipkart", "title": "Moto One 8GB/128GB", "retailer_product_id": PID,
                 "price": 14999, "currency": "INR", "availability": "in_stock", "observed_at": STAMP,
                 "product_url": f"https://www.flipkart.com/test/p/itmtest?pid={PID}",
                 "conditional_price": False, "variant": "8GB RAM / 128GB · Blue", "pincode": PINCODE},
                **updates)

class Client:
    pincode = PINCODE

    def __init__(self, transport):
        self.transport, self.calls = transport, []

    def fetch_observation(self, endpoint, platform, q):
        self.calls.append((platform, q))
        rows = self.transport(platform, q)
        return {"status": "success", "data": {"platform": platform, "products": rows}}, STAMP

class CatalogueTodayTests(unittest.TestCase):
    def go(self, transport, *, daily=None, prior=None, clock=lambda: TIME):
        names = ["One 5G", "Two 5G", "Three 5G"]
        client = Client(transport)
        cards = {c["model_key"]: c for c in map(card, names)}
        result = collect(cards, daily or {}, {}, prior or {}, DAY, client, clock=clock, pause=lambda _: None)
        return result, client.calls

    def test_reuse_current_watch_and_do_not_rebuy_valid_prices(self):
        watch = {"stores": {"moto|one 5g": {"Flipkart": {"pincode": PINCODE, "last_attempt": "checked",
                 "checked_at": STAMP, "offers": [observation()]}}}}
        def transport(platform, query):
            if "Two" in query:
                return [listing("Two 5G")]
            return [listing("Three 5G", conditional_price=True)] if platform == "Flipkart" else []
        result, calls = self.go(transport, daily=watch)
        self.assertEqual(calls, [("Flipkart","Moto Two 5G"), ("Flipkart","Moto Three 5G"), ("Amazon","Moto Three 5G")])
        self.assertEqual(result["summary"]["reused_today"], 1)
        self.assertEqual(result["summary"]["models_with_price_today"], 2)
        self.assertEqual(result["unpriced_model_keys"], ["moto|three 5g"])
        self.assertFalse(result["snapshot"]["models"]["moto|two 5g"][0]["purchase_eligible"])
        self.assertNotIn("moto|three 5g",result["snapshot"]["models"])

    def test_spend_stops_on_provider_quota_and_prior_observation_remains(self):
        def over_quota(*args):
            raise HTTPError("https://example.com",429,"limit",{},None)
        old = {"variant": "8GB RAM / 128GB · Blue", "pincode": PINCODE, "ram_gb": 8,
               "storage_gb": 128, "purchase_eligible": False, "offers":[observation(observed_at="2026-12-05T08:00:00+00:00")]}
        result, calls = self.go(over_quota,prior={"snapshot":{"models":{"moto|two 5g":[old]}}})
        self.assertEqual(len(calls),1)
        self.assertEqual(result["summary"]["stop_reason"],"provider_http_429")
        self.assertEqual(result["summary"]["reused_today"],0)
        self.assertEqual(result["snapshot"]["models"]["moto|two 5g"][0],old)

    def test_outside_approval_window_never_calls_provider(self):
        with self.assertRaises(ValueError):
            self.go(lambda *_: self.fail("paid after date"),clock=lambda: datetime(2026,12,6,19,0,tzinfo=timezone.utc))

    def test_full_registered_scope_is_phones_not_accessories(self):
        cards = registered_cards()
        self.assertGreaterEqual(len(cards),270)
        self.assertTrue(all("|" in k and not c.get("category") for k,c in cards.items()))
        self.assertIn("lava|virat v1 5g", cards)

if __name__ == "__main__":
    unittest.main()
