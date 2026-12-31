"""Top 30 remains manual. Only the six guides have a shared daily allocation."""
import unittest
from pathlib import Path

FLOWS = Path(__file__).parent / ".github/workflows"


class PaidCallsByHandTest(unittest.TestCase):
    def test_daily_build_collects_only_when_asked(self):
        text = (FLOWS / "public-pages-artifact.yml").read_text("utf-8")
        line = next(x for x in text.splitlines() if x.strip().startswith("COLLECT:"))
        self.assertEqual(line.strip(), "COLLECT: ${{ (github.event_name == 'workflow_dispatch' && inputs.refresh_top30) }}")
        self.assertIn('if [[ "$COLLECT" == "true" ]]; then', text)

    def test_affiliate_refresh_has_no_schedule(self):
        self.assertNotIn("cron:", (FLOWS / "affiliate-price-refresh.yml").read_text("utf-8"))

    def test_collector_stops_when_payment_is_refused(self):
        text = (Path(__file__).parent / "scripts/daily_phone_prices.py").read_text("utf-8")
        self.assertIn("error.code in (401, 402, 403, 429)", text)



from datetime import datetime, timedelta
import json
from tempfile import TemporaryDirectory
from unittest.mock import Mock, patch
from urllib.error import HTTPError
from scripts import guide_daily as watch


class SixGuides(unittest.TestCase):
    at = datetime(2026, 12, 29, 17, 0, tzinfo=watch.IST)

    def test_shared_day_no_retries(self):
        rows = list(watch.plan())
        self.assertEqual(len(watch.ROUTES), 6)
        self.assertEqual(len(rows), len(set(rows)))
        self.assertLessEqual(len(rows), 30)
        self.assertEqual(sum(s == "Croma" for _, s in rows), 2)
        client = Mock(pincode=watch.PIN)
        client.fetch_observation.return_value = (
            {"status": "success", "data": {"products": [], "items": []}}, self.at.isoformat())
        with patch.object(watch, "plan", return_value=rows * 3):
            r = watch.collect(self.at.date(), client, {}, lambda: self.at, lambda _: None)
        self.assertEqual(client.fetch_observation.call_count, 30)
        self.assertEqual(r["attempts"], 30)
        watch.collect(self.at.date(), client, r)
        self.assertEqual(client.fetch_observation.call_count, 30)
        self.assertEqual(watch.clean(r, self.at), r)

    def test_refusal_errors_and_midnight(self):
        for error, n in [(HTTPError("test", code, "", {}, None), 1) for code in (401, 402, 403, 429)] + [(TimeoutError(), 2)]:
            client = Mock(pincode=watch.PIN)
            client.fetch_observation.side_effect = error
            r = watch.collect(self.at.date(), client, {}, lambda: self.at, lambda _: None)
            self.assertEqual(r["attempts"], n)
            self.assertEqual(n, client.fetch_observation.call_count)
        client = Mock(pincode=watch.PIN)
        r = watch.collect(self.at.date(), client, {}, lambda: self.at + timedelta(days=1))
        self.assertEqual(r["attempts"], 0)
        client.fetch_observation.assert_not_called()

    def test_one_eligible_job_only(self):
        env = dict(GITHUB_REPOSITORY=watch.REPO, GITHUB_REF="refs/heads/main", GITHUB_EVENT_NAME="schedule",
                   GITHUB_RUN_ID="12", GITHUB_ACTIONS="true", GITHUB_RUN_ATTEMPT="1",
                   GITHUB_WORKFLOW="Build public GitHub Pages artifact")
        run = dict(id=12, path=watch.WORKFLOW, head_branch="main", event="schedule", created_at="2026-12-29T12:00:00Z")
        def accepted(rows, variables=env, at=self.at):
            return watch.first_run(variables, at.date(), lambda url, headers: dict(total_count=len(rows), workflow_runs=rows))
        self.assertTrue(accepted([run]))
        self.assertFalse(accepted([run, dict(run, id=11)]))
        self.assertFalse(accepted([run], at=self.at + timedelta(days=1)))
        self.assertFalse(accepted([]))
        for key, wrong in [("GITHUB_RUN_ATTEMPT", "2"), ("GITHUB_REF", "refs/heads/test"),
                           ("GITHUB_EVENT_NAME", "workflow_dispatch"), ("GITHUB_EVENT_NAME", "push"),
                           ("GITHUB_EVENT_NAME", "pull_request"), ("GITHUB_REPOSITORY", "other/fork")]:
            self.assertFalse(accepted([run], dict(env, **{key: wrong})))
        with TemporaryDirectory() as d:
            payload = Path(d) / "event.json"
            v = dict(env, GITHUB_EVENT_NAME="push", GITHUB_EVENT_PATH=str(payload))
            entry = dict(run, event="push", created_at="2026-12-28T12:00:00Z", head_commit=dict(message=watch.ACTIVATION))
            for title, expected in [("regular push", False), (watch.ACTIVATION, True)]:
                payload.write_text(json.dumps({"head_commit":{"message":title}}))
                self.assertEqual(accepted([entry], v, self.at - timedelta(days=1)), expected)

    def test_exact_models_no_conditional_price(self):
        t = watch.TARGETS[0]
        item = {"name":"Samsung Galaxy F05 (Twilight Blue, 64 GB)", "quantity":"4 GB RAM",
                "id":t.phone[-1], "available":True, "offer_price":6499, "currency":"INR"}
        def read(i):
            return watch.observation(t, "Flipkart", {"status":"success", "data":{"platform":"Flipkart", "products":[i]}})
        self.assertEqual(read(item)["price"], 6499)
        self.assertNotIn("price", read(dict(item, available=False)))
        for k, v in [("name", item["name"]+" case"), ("name", item["name"].replace("64", "128")),
                     ("name", item["name"].replace("Blue", "Black")), ("id", "MOBWRONG"), ("currency", "USD"),
                     ("offer_price", 0), ("coupon_required", True), ("price_basis", "card price"),
                     ("available", "yes"), ("quantity", "8 GB RAM")]:
            self.assertIsNone(read(dict(item, **{k:v})), k)
        tv = next(t for t in watch.TARGETS if t.code == "OLED42C6PLA")
        self.assertTrue(watch.identity(tv, "Amazon", dict(id="ABCD012345", name="LG TV OLED42C6PLA")))
        self.assertFalse(watch.identity(tv, "Amazon", dict(id="ABCD012345", name="LG TV OLED48C6PLA")))
        self.assertFalse(watch.identity(tv, "Amazon", dict(id="ABCD012345", name="LG OLED42C6PLA remote control")))

    def test_croma_adapter_does_not_accept_a_different_model_number(self):
        target = next(t for t in watch.TARGETS if t.croma == "306615")
        item = dict(id="306615", name="Samsung 25W Type C Fast Charger Adapter Only PD 3 PPS Black")
        self.assertTrue(watch.identity(target, "Croma", dict(item, model_code="EP-T251NBNGIN")))
        self.assertFalse(watch.identity(target, "Croma", dict(item, name=item["name"]+" EP-T2510NBNGIN")))
        self.assertFalse(watch.identity(target, "Croma", dict(item, id="306616")))

    def test_dates_and_visibility(self):
        client = Mock(pincode=watch.PIN)
        t = watch.TARGETS[0]
        phone = dict(name="Samsung Galaxy F05 (Twilight Blue, 64 GB)", quantity="4 GB RAM",
                     id=t.phone[-1], available=True, offer_price=6499, currency="INR")
        payload = dict(status="success", data=dict(platform="Flipkart", products=[phone]), credits_remaining=0)
        client.fetch_observation.return_value = payload, self.at.isoformat()
        r = watch.collect(self.at.date(), client, {}, lambda: self.at)
        self.assertEqual(r["attempts"], 1)
        self.assertEqual(r["state"], "quota")
        self.assertIn("6,499", watch.render(r, "budget", True, self.at))
        self.assertFalse(watch.render(r, "desk", False, self.at))
        self.assertFalse(watch.render(r, "budget", True, self.at + timedelta(hours=36)))
        self.assertEqual(r, watch.clean(r, self.at))
        self.assertNotIn("credits_remaining", json.dumps(r))
        raw = ('<article class="cw-pick" data-pick="Samsung Galaxy F05">link</article>'
               '<option data-amount="6800" data-date="old" data-box="no" value="box-samsung-galaxy-f05">')
        fresh = watch.apply_budget(raw, r, self.at)
        self.assertIn('data-amount="6499"', fresh)
        self.assertIn("PIN 110001", fresh)
        for blocked in (dict(stock=False), dict(stock=True, price=10000)):
            alt = dict(r, history=[dict(r["history"][0], **blocked)])
            html = watch.apply_budget(raw, alt, self.at)
            self.assertIn('data-amount=""', html)
            self.assertIn('cw-budget-away', html)
            self.assertIn('link</article>', html)
        self.assertEqual(watch.apply_budget(raw, r, self.at+timedelta(days=2)), raw)


    def test_public_fee_and_availability_stay_with_listing_and_date(self):
        from python.buyer_tools import manual_listing
        day = self.at.date() + timedelta(days=1)
        name = "Redmi A3x"
        record = manual_listing(name, today=day)
        self.assertTrue(record["notify"])
        self.assertEqual(record["fee"], 49)
        self.assertIsNone(manual_listing(name, (8995, 3, 64, "Starry White", "2026-12-30",
                                                "Flipkart", "https://example.invalid/"), day))
        with patch.object(watch.Path, "read_text", return_value=json.dumps({"series": [
            {"store": "Flipkart", "id": "MOBH22XZ9EXWYTKQ", "item": "Redmi A3x · 4/128 GB · Starry White",
             "seen": {str(day): 8995}, "protect_fees": {str(day): 49}}]})):
            self.assertIsNone(manual_listing(name, today=day + timedelta(days=8)))

    def test_read_only_release_verification(self):
        from scripts import verify_six_guide_release as live
        route = "hi/tvs/42-inch/"
        page = (f'<link rel="canonical" href="{live.ORIGIN}{route}">'
                '<main><h1>TV</h1><p>Checked</p></main>').encode()
        self.assertFalse(live.compare(route, page, page))
        self.assertTrue(live.compare(route, page, page.replace(b"Checked", b"Old")))
        self.assertTrue(live.compare(watch.DATA, b'{"attempts":30}', b'{"attempts":0}'))
        with patch.object(watch, "read_json") as read:
            url = live.ORIGIN + watch.DATA
            watch.read_published_receipt(url)
            read.assert_called_once_with(url, {"User-Agent": "CouponWorldReleaseMonitor/1.0",
                                               "Cache-Control": "no-cache"})

    def test_cold_cdn_and_duplicate_receipts_keep_real_ist_days(self):
        with TemporaryDirectory() as d:
            path = Path(d) / "cached.json"
            def offline(url):
                raise OSError("offline")
            seeded = watch.restore(path, self.at, offline)
            self.assertEqual((seeded["day"], seeded["attempts"], len(seeded["history"])),
                             ("2026-12-29", 30, 8))
            path.write_text(json.dumps(seeded))
            self.assertEqual(watch.restore(path, self.at, lambda url: seeded), seeded)
            self.assertEqual(watch.restore(path, self.at, offline, Path(d)/"absent"), seeded)
            self.assertFalse(watch.restore(path, self.at + timedelta(days=90), offline))
            self.assertFalse(watch.restore(path, self.at - timedelta(days=2), offline))
            path.write_text("{")
            self.assertEqual(watch.restore(path, self.at, offline), seeded)
            self.assertIn("2 checks", watch.render(seeded, "budget", False, self.at))

    def test_stock_price_and_variant_are_consistent_for_both_languages(self):
        path = Path(watch.__file__).with_name("six_guide_receipt_seed.json")
        for hi in (False, True):
            rows = watch.local_phones(hi, path, self.at)
            self.assertEqual(rows["Samsung Galaxy F05"][0], "")
            self.assertEqual(rows["Samsung Galaxy F16 5G"][0], "")
            self.assertIn("स्टॉक में नहीं" if hi else "Out of stock", rows["Samsung Galaxy F05"][1])
            self.assertEqual(rows["Lava Bold N2 Lite"][0], 9299)
            self.assertIn("3/64 GB · Nilgiri Blue", rows["Lava Bold N2 Lite"][1])
            self.assertIn("8/256 GB · Light Violet", rows["Samsung Galaxy A56 5G"][1])
            self.assertNotIn("Redmi A3x", rows)
            self.assertFalse(watch.local_phones(hi, path, self.at + timedelta(hours=36)))

    def test_production_placement_is_scoped_and_idempotent(self):
        with TemporaryDirectory() as d:
            root = Path(d)
            (root / "data").mkdir()
            for name in watch.ROUTES:
                p = root / name
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_text('<main><h1>Test</h1></main>', encoding="utf-8")
            snapshot = root / "local.json"
            records = [dict(model=t.label, store="Flipkart", stock=True, checked=self.at.isoformat(),
                            price=6499 if t.phone else 50000, id=t.phone[-1] if t.phone else "TVDEMO001")
                       for t in watch.TARGETS if t.name in ("Samsung Galaxy F05", "LG")]
            snapshot.write_text(json.dumps(dict(day=str(self.at.date()), pin=watch.PIN, state="partial",
                attempts=len(records), stores=dict(Flipkart=dict(attempts=len(records), priced=len(records),
                unavailable=0, missed=0, errors=0)), history=records, private="remove")))
            with patch.dict(watch.os.environ, CW_GUIDE_WATCH=str(snapshot)):
                watch.publish(root, self.at)
                watch.publish(root, self.at)
            for name in watch.ROUTES:
                content = (root / name).read_text("utf-8")
                self.assertEqual(content.count('id="six-guide-check"'), 1)
                self.assertEqual("Galaxy F05" in content, watch.ROUTES[name] in ("budget", "charger"))
            self.assertNotIn("private", (root / watch.DATA).read_text())


if __name__ == "__main__":
    unittest.main()
