from datetime import datetime, timedelta
import unittest

from scripts.daily_phone_prices import IST, collect, record_history, render_history, planned_calls, render_store, render_upcoming_card, render_upcoming_page, worklist


class EmptyProvider:
    def fetch_observation(self, endpoint, platform, **parameters):
        return {
            "status": "success",
            "data": {"platform": platform, "items" if endpoint == "item" else "products": []},
        }, "2026-11-21T10:00:00+05:30"


class DailyPhonePriceTests(unittest.TestCase):
    def setUp(self):
        self.rows, self.cards = worklist()
        self.now = datetime(2026, 11, 21, 10, tzinfo=IST)

    def test_rotates_three_stores_within_daily_cap(self):
        stores = {row["model_key"]: set() for row in self.rows}
        for offset in range(3):
            calls = planned_calls(self.rows, self.now.date() + timedelta(days=offset))
            self.assertEqual(len(calls), 60)
            self.assertEqual(len({row["model_key"] for row, _ in calls}), 30)
            for row, platform in calls:
                stores[row["model_key"]].add(platform)
        for row in self.rows:
            expected = {"Amazon", "Flipkart"}
            if row.get("croma_id"):
                expected.add("Croma")
            self.assertEqual(stores[row["model_key"]], expected)

    def test_no_exact_result_and_no_second_spend_on_same_day(self):
        result = collect({}, self.rows, self.cards, EmptyProvider(), self.now, pause=lambda _: None)
        self.assertEqual(result["calls_attempted"], 60)
        self.assertEqual(len(result["stores"]), 30)
        self.assertTrue(all(not store["offers"] for stores in result["stores"].values() for store in stores.values()))
        self.assertEqual(collect(result, self.rows, self.cards, None, self.now), result)

    def test_stale_prices_are_hidden(self):
        cell = render_store({}, "Amazon", {"checked_at": "2026-11-17T10:00:00+05:30"}, self.now)
        self.assertIn("Refresh pending", cell)
        self.assertNotIn("₹", cell)


    def test_lowest_listing_is_sorted_before_alternative_prices(self):
        def offer(price, identifier):
            return {"price": price, "availability": "in_stock", "variant": "8GB / 128GB",
                    "retailer_product_id": identifier, "product_url": "https://www.amazon.in/dp/" + identifier}

        record = {"checked_at": self.now.isoformat(),
                  "offers": [offer(24999, "B012345678"), offer(21999, "B987654321")]}
        cell = render_store({}, "Amazon", record, self.now, "Example Phone", lowest=True)
        self.assertIn('class="phone-watch-price phone-watch-lowest" href="https://www.amazon.in/dp/B987654321">₹21,999', cell)
        self.assertIn('class="phone-watch-price" href="https://www.amazon.in/dp/B012345678">₹24,999', cell)


    def test_price_watch_excludes_reviewed_launch_models(self):
        import json
        from scripts.daily_phone_prices import ROOT

        held = json.loads((ROOT / "data/india_phone_launch_review.json").read_text())
        self.assertEqual(len(held), 6)
        self.assertFalse({row["model_key"] for row in held} & {row["model_key"] for row in self.rows})

    def test_price_expires_after_36_hours(self):
        record = {"checked_at": (self.now - timedelta(hours=37)).isoformat(),
                  "offers": [{"price": 21999, "availability": "in_stock",
                              "retailer_product_id": "B987654321", "variant": "8GB / 128GB",
                              "product_url": "https://www.amazon.in/dp/B987654321"}]}
        self.assertNotIn("₹", render_store({}, "Amazon", record, self.now, "Example Phone"))

    def test_upcoming_dates_render_without_posix_day_flag(self):
        model = {
            "model_key": "example|phone", "name": "Example Phone",
            "launch_date": "2026-12-13", "launch_label": "December 2026",
            "segment": "mid-range", "summary": "Example", "confirmed": [],
            "pending": "Price pending", "sources": [],
        }
        upcoming = {"reviewed_on": "2026-12-13", "models": [model]}
        page, _ = render_upcoming_page(upcoming, [], datetime(2026, 12, 1, tzinfo=IST))
        card = render_upcoming_card(model, True)
        self.assertIn("13 Dec 2026", page)
        self.assertIn("Launched · 13 Dec 2026", card)

class PriceHistoryTests(unittest.TestCase):
    @staticmethod
    def snapshot(day, price, platform="Flipkart", **extra):
        offer = {"price": price, "variant": "8GB/128GB", "availability": "in_stock", **extra}
        return {"stores": {"vivo|y31 5g": {platform: {
            "last_attempt": "checked", "checked_at": f"{day}T17:05:00+05:30", "offers": [offer]}}}}

    def test_history_keeps_one_lowest_price_per_day_and_variant(self):
        today = datetime.now(IST).date()
        data = {}
        for offset, price in ((2, 15999), (1, 14999), (0, 15499)):
            day = str(today - timedelta(days=offset))
            data = record_history({**self.snapshot(day, price), "history": data.get("history", {})})
            data = record_history({**self.snapshot(day, price + 500, "Amazon"), "history": data["history"]})
        days = data["history"]["vivo|y31 5g"]["8GB/128GB"]
        self.assertEqual(len(days), 3)
        self.assertEqual(days[str(today - timedelta(days=1))], [14999, "Flipkart"])
        note = render_history(data["history"]["vivo|y31 5g"], "8GB/128GB")
        self.assertIn("lowest ₹14,999 on Flipkart", note)
        self.assertIn("highest ₹15,999", note)
        self.assertIn("3 days checked", note)

    def test_history_skips_out_of_stock_conditional_and_old_days(self):
        today = datetime.now(IST).date()
        data = record_history(self.snapshot(today, 9999, availability="out_of_stock"))
        data = record_history({**self.snapshot(today, 8999, conditional_price=True), "history": data["history"]})
        self.assertEqual(data["history"], {})
        old = record_history(self.snapshot(today - timedelta(days=400), 9999))
        self.assertEqual(old["history"]["vivo|y31 5g"], {})

    def test_single_day_shows_no_history_line(self):
        data = record_history(self.snapshot(datetime.now(IST).date(), 9999))
        self.assertEqual(render_history(data["history"]["vivo|y31 5g"], "8GB/128GB"), "")


class HomepageSharedWatchTests(unittest.TestCase):
    def test_homepage_uses_same_fresh_exact_listing_and_keeps_original_check_date(self):
        import tempfile
        from pathlib import Path
        from scripts.daily_phone_prices import render_home_watch
        now = datetime(2026, 11, 25, 14, tzinfo=IST)
        key = 'samsung|galaxy f16 5g'
        rows = [{'model_key': key}]
        cards = {key: {'brand': 'Samsung', 'model': 'Galaxy F16 5G'}}
        checked = now - timedelta(hours=2)
        store = {'checked_at': checked.isoformat(), 'offers': [{
            'price': 12499, 'availability': 'in_stock', 'retailer_product_id': 'MOB1234567890123',
            'product_url': 'https://www.flipkart.com/phone/p/itma1b2c3d4e5f601?pid=MOB1234567890123',
            'variant': '4GB RAM / 128GB · Green',
        }]}
        with tempfile.TemporaryDirectory() as folder:
            output = Path(folder)
            home = output / 'index.html'
            home.write_text('<!-- HOMEPAGE_PRICE_WATCH -->')
            render_home_watch(output, rows, cards, {}, {key: {'Flipkart': store}}, now)
            html = home.read_text(encoding="utf-8")
            self.assertIn('₹12,499', html)
            self.assertIn(checked.isoformat(), html)
            self.assertIn('4GB RAM / 128GB', html)
            self.assertIn('PIN 110001', html)
            self.assertIn('not a quality ranking', html)
            self.assertIn('sponsored noopener noreferrer', html)
            self.assertIn('#watch-samsung-galaxy-f16-5g', html)
            home.write_text('<!-- HOMEPAGE_PRICE_WATCH -->')
            render_home_watch(output, rows, cards, {}, {key: {'Amazon': store}}, now)
            self.assertNotIn('₹12,499', home.read_text(encoding='utf-8'))
            for invalid in (now - timedelta(hours=37), now + timedelta(minutes=1)):
                store['checked_at'] = invalid.isoformat()
                home.write_text('<!-- HOMEPAGE_PRICE_WATCH -->')
                render_home_watch(output, rows, cards, {}, {key: {'Flipkart': store}}, now)
                self.assertNotIn('₹12,499', home.read_text(encoding="utf-8"))
                self.assertIn('No saved in-stock price check', home.read_text(encoding="utf-8"))

class SameVariantPriceGapTests(unittest.TestCase):
    def setUp(self):
        self.key = "samsung|galaxy a07 5g"
        self.cards = {self.key: {"brand": "Samsung", "model": "Galaxy A07 5G"}}
        self.rows = [{"model_key": self.key}]
        self.now = datetime(2026, 12, 5, 11, tzinfo=IST)
        self.variant = "4GB RAM / 128GB · Black"
        self.data = {self.key: {
            "Amazon": self.saved("Amazon", 18649, self.now - timedelta(hours=12)),
            "Croma": self.saved("Croma", 22999, self.now - timedelta(hours=2)),
        }}

    def saved(self, store, price, date):
        pid, url = ({
            "Amazon": ("B012345678", "https://www.amazon.in/dp/B012345678"),
            "Croma": ("326646", "https://www.croma.com/phone/p/326646"),
        })[store]
        return {"checked_at": date.isoformat(), "last_attempt": "checked", "pincode": "110001", "offers": [{
            "retailer": store.lower(), "retailer_product_id": pid, "product_url": url,
            "price": price, "variant": self.variant, "currency": "INR",
            "availability": "in_stock", "observed_at": date.isoformat(),
        }]}

    def test_homepage_limits_unlicensed_store_numbers_and_stand_in_artwork(self):
        from pathlib import Path
        from tempfile import TemporaryDirectory
        from scripts.daily_phone_prices import render_home_watch
        with TemporaryDirectory() as temp:
            path = Path(temp)
            home = path / "index.html"
            home.write_text("<!-- HOMEPAGE_PRICE_WATCH -->")
            checks = self.data[self.key]
            checks["Flipkart"] = self.saved("Amazon", 18999, self.now - timedelta(hours=3))
            checks["Flipkart"]["offers"][0].update(
                retailer="flipkart", retailer_product_id="MOB1234567890123",
                product_url="https://www.flipkart.com/phone/p/itma1b2c3d4e5f601?pid=MOB1234567890123")
            render_home_watch(path, self.rows, self.cards, {}, self.data, self.now)
            html = home.read_text(encoding="utf-8")
        self.assertNotIn("₹4,000 observed price gap", html)
        self.assertNotIn("₹18,649", html)
        self.assertNotIn("₹22,999", html)
        self.assertIn("Croma", html)
        self.assertIn("price_watch_lowest", html)
        self.assertNotIn("original-generic-phone.svg", html)
        self.assertNotIn("<figure>", html)
        self.assertNotIn("generic-3d", html)
        self.assertEqual(html.count("<article "), 1)

    def test_watch_artwork_is_fallback_and_exact_photo_keeps_credit(self):
        from pathlib import Path
        from tempfile import TemporaryDirectory
        from scripts.daily_phone_prices import ROOT, GENERIC_PHONE_ART, render_image
        from xml.etree import ElementTree
        svg = ROOT / GENERIC_PHONE_ART.lstrip("/")
        self.assertLess(svg.stat().st_size, 4096)
        self.assertTrue(ElementTree.parse(svg).getroot().tag.endswith("svg"))
        with TemporaryDirectory() as temp:
            path = Path(temp)
            photo = {"url": "/phone.webp", "source": "https://example.com/source",
                     "author": "Example credit", "license_url": "https://example.com/license", "license": "Example license"}
            artwork = render_image({"photo": photo}, path, "Model 5G", "watch-spec-5g")
            self.assertIn('alt=""', artwork)
            self.assertIn('data-phone-dialog="watch-spec-5g"', artwork)
            self.assertIn("Illustration · not a photo of this model", artwork)
            (path / "phone.webp").touch()
            real = render_image({"photo": photo}, path, "Model 5G", "watch-spec-5g", first=True)
            self.assertIn('alt="Model 5G model photograph"', real)
            self.assertIn('loading="eager"', real)
            self.assertIn("Example credit", real)
            self.assertIn("Example license", real)
            self.assertNotIn(GENERIC_PHONE_ART, real)

    def test_homepage_reserves_space_for_midrange_when_gaps_absent(self):
        from pathlib import Path
        from tempfile import TemporaryDirectory
        from scripts.daily_phone_prices import render_home_watch
        keys = [f"example|model {index}" for index in range(8)]
        rows = [{"model_key": key} for key in keys]
        cards = {key: {"brand": "Example", "model": f"Model {index}"} for index, key in enumerate(keys)}
        stores = {key: {"Flipkart": self.saved("Amazon", amount, self.now)}
                  for key, amount in zip(keys, (9000, 12000, 15000, 16000, 17000, 23000, 28000, 31000))}
        for record in stores.values():
            record["Flipkart"]["offers"][0].update(retailer="flipkart", retailer_product_id="MOB1234567890123",
                product_url="https://www.flipkart.com/phone/p/itma1b2c3d4e5f601?pid=MOB1234567890123")
        with TemporaryDirectory() as temp:
            path = Path(temp)
            home = path / "index.html"
            home.write_text("<!-- HOMEPAGE_PRICE_WATCH -->")
            render_home_watch(path, rows, cards, {}, stores, self.now)
            html = home.read_text(encoding="utf-8")
        self.assertEqual(html.count("<article "), 6)
        self.assertIn("₹31,000", html)
        self.assertIn("₹9,000", html)
        self.assertNotIn("₹17,000", html)

    def test_case_space_normalization_dated_direct_links_and_no_checkout_claim(self):
        from scripts.daily_phone_prices import render_price_gaps
        self.data[self.key]["Croma"]["offers"][0]["variant"] = "4GB RAM / 128GB ·  black "
        html = render_price_gaps(self.rows, self.cards, self.data, self.now)
        for value in ("₹4,350", "₹18,649", "₹22,999", "#watch-samsung-galaxy-a07-5g",
                      "https://www.amazon.in/dp/B012345678", "https://www.croma.com/phone/p/326646",
                      "Delhi PIN 110001", "not current stock or checkout quotes", "sponsored noopener noreferrer",
                      "04 Dec 2026, 23:00 IST", "05 Dec 2026, 09:00 IST"):
            self.assertIn(value, html)

    def test_gaps_never_use_mismatched_conditional_stale_future_or_bad_retailer_rows(self):
        import copy
        from scripts.daily_phone_prices import render_price_gaps
        for fields in ({"variant": "6GB RAM / 128GB · Black"},
                       {"variant": "4GB RAM / 256GB · Black"},
                       {"variant": "4GB RAM / 128GB · Light Green"},
                       {"variant": "RAM not stated / 128GB · Black"},
                       {"variant": "4GB RAM / 128GB · Black · SKU something"},
                       {"conditional_price": True}, {"price_type": "Bank offer"}, {"price": float("inf")},
                       {"availability": "out_of_stock"}, {"pincode": "560001"}, {"currency": "USD"},
                       {"observed_at": "bad-date"}, {"product_url": "https://market.example/phone/p/326646"},
                       {"price": 18649}, {"retailer": "amazon"}):
            with self.subTest(fields=fields):
                data = copy.deepcopy(self.data)
                data[self.key]["Croma"]["offers"][0].update(fields)
                self.assertEqual(render_price_gaps(self.rows, self.cards, data, self.now), "")
        for hours in (37, 36, -1):
            with self.subTest(hours=hours):
                data = copy.deepcopy(self.data)
                data[self.key]["Croma"] = self.saved("Croma", 22999, self.now - timedelta(hours=hours))
                if hours == 36:
                    # Both observations are individually fresh, but 35h apart.
                    data[self.key]["Amazon"] = self.saved("Amazon", 18649, self.now - timedelta(hours=1))
                self.assertEqual(render_price_gaps(self.rows, self.cards, data, self.now), "")
        self.data[self.key]["Croma"]["last_attempt"] = "provider_error"
        self.assertEqual(render_price_gaps(self.rows, self.cards, self.data, self.now), "")

    def test_only_five_distinct_models_and_legacy_fixed_pin(self):
        from scripts.daily_phone_prices import price_gap_rows
        stores, cards, rows = {}, {}, []
        for value in range(7):
            key = f"sample|phone {value}"
            cards[key] = {"brand": "Example", "model": f"Phone {value}"}
            rows.append({"model_key": key})
            stores[key] = {"Amazon": self.saved("Amazon", 20000, self.now),
                           "Croma": self.saved("Croma", 20100 + 100 * value, self.now)}
            for record in stores[key].values():
                record.pop("pincode")
        result = price_gap_rows(rows, cards, stores, self.now)
        self.assertEqual([row[0] for row in result], [700, 600, 500, 400, 300])
        self.assertEqual(len({row[1] for row in result}), 5)
