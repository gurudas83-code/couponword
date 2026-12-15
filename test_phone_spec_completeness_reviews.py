from copy import deepcopy
from pathlib import Path
import json
import unittest

from python.phone_spec_completeness_reviews import enrich, render_extra_specs, source_manifest


class PhoneCompletenessTests(unittest.TestCase):
    def test_fills_only_missing_fields_and_never_touches_ranking_inputs(self):
        base = {"model_key":"apple|iphone 11","status":"PARTIALLY_VERIFIED","research_budget_reference":{"price":9999},
                "specifications":{"wifi":{"value":"Keep existing value"},"bluetooth":{"value":""},
                                  "gpu":{"value":"4-core GPU"}}}
        expected = deepcopy(base)
        enrich(base)
        more = base.pop("audit_extra_specifications")
        self.assertEqual(base, expected)
        self.assertNotIn("wifi", more)
        self.assertEqual(more["bluetooth"]["value"], "Bluetooth 5.0")
        self.assertTrue(more["bluetooth"]["source_url"].endswith("/111865"))
        self.assertIn("Bluetooth 5.0", render_extra_specs({"audit_extra_specifications":more}, hindi=True))

    def test_exact_storage_variants_not_wrong_sibling(self):
        specific = enrich({"model_key":"apple|iphone 15 256gb","specifications":{}})
        self.assertIn("256 GB", specific["audit_extra_specifications"]["storage_gb"]["value"])
        self.assertEqual(enrich({"model_key":"apple|iphone 15 pro 256gb"}), {"model_key":"apple|iphone 15 pro 256gb"})
        self.assertNotIn("storage_gb", enrich({"model_key":"apple|iphone 15","specifications":{}})["audit_extra_specifications"])

    def test_numeric_duplicate_filter_does_not_erase_camera_or_display_details(self):
        from python.phone_research_pages import display_specs
        make = lambda values: {key: {"value": value} for key,value in values.items()}.items()
        specs = {"front_mp":"12", "front_camera_system":"12 MP TrueDepth front camera with autofocus",
                 "display_refresh_max_hz":"120", "display_refresh_description":"ProMotion adaptive refresh up to 120 Hz"}
        rendered = dict(display_specs(make(specs)))
        self.assertTrue(set(specs).issubset(rendered))
        plain = {"front_mp":"12", "front_camera_system":"12 MP front camera"}
        self.assertNotIn("front_camera_system", dict(display_specs(make(plain))))

    def test_reviewed_entries_are_in_generated_detail_feed_not_offer_snapshot(self):
        dest = Path(__file__).with_name("public")
        cards = json.loads((dest / "data/mobile_research_catalogue.json").read_text())["model_cards"]
        manifest = source_manifest()["models"]
        audited = {c["model_key"]:c for c in cards if c.get("audit_extra_specifications")}
        india_feed = json.loads((dest / "data/india_18_budget_phone_research.json").read_text())
        india_cards = india_feed["model_cards"] + india_feed["current_review_cards"]
        recent_cards = json.loads((dest / "data/india_recent_manufacturer_research.json").read_text())["model_cards"]
        market_cards = json.loads((dest / "data/india_sales_eight_research.json").read_text())["model_cards"]
        audited.update({c["model_key"]: c for c in india_cards + recent_cards + market_cards if c.get("audit_extra_specifications")})
        market_a6x = audited["oppo|a6x 5g"]
        self.assertEqual(market_a6x["audit_extra_specifications"]["ip_rating"]["value"], "IP64")
        self.assertEqual(market_a6x["audit_extra_specifications"]["display_resolution"]["value"], "1570 × 720 pixels")
        self.assertFalse(market_a6x["verified_retailer_links"])
        self.assertEqual(market_a6x["status"], "RESEARCH_ONLY")
        f31 = audited["oppo|f31"]
        self.assertEqual(f31["specifications"]["rear_camera_system"]["value"],
                         "50MP main and one 2MP monochrome rear camera.")
        self.assertIn("2 years of OS updates", f31["audit_extra_specifications"]["comparison_software"]["value"])
        self.assertEqual(audited["oppo|f35 pro 5g"]["audit_extra_specifications"]["ois"]["value"],
                         "Two-axis optical stabilization on the 50 MP rear main camera")
        self.assertTrue(set(manifest).issubset(audited))
        for key in manifest:
            self.assertFalse(set(audited[key]["specifications"]) & set(audited[key]["audit_extra_specifications"]))
            if key.startswith("apple|") and manifest[key]["source_url"].endswith(("111865", "111872", "111831")):
                self.assertIn("wifi", audited[key]["audit_extra_specifications"])
        self.assertEqual(audited["oppo|k13 turbo"]["audit_extra_specifications"]["ip_rating"]["value"], "IP66 / IP68 / IP69")
        self.assertIn("no optical", audited["vivo|t5x 5g"]["audit_extra_specifications"]["ois"]["value"].lower())
        self.assertEqual(audited["apple|iphone 15 plus 256gb"]["audit_extra_specifications"]["storage_gb"]["value"], "256 GB (one of Apple’s listed storage options)")
        self.assertIn("10 Gb/s", audited["apple|iphone 16 pro"]["audit_extra_specifications"]["charging_port"]["value"])
        self.assertEqual(audited["apple|iphone 16"]["audit_extra_specifications"]["comparison_refresh_note"]["source_kind"], "independent_refresh_review")
        self.assertIn("Not equipped", audited["apple|iphone 16e 256gb"]["audit_extra_specifications"]["rear_ultrawide_note"]["value"])
        self.assertIn("20 min", audited["apple|iphone 17 pro"]["audit_extra_specifications"]["wired_charge_reference"]["value"])
        self.assertEqual(audited["apple|iphone 18 pro max"]["audit_extra_specifications"]["weight"]["value"], "249 g")
        self.assertEqual(audited["apple|iphone 18 pro"]["audit_extra_specifications"]["weight"]["value"], "211 g")
        self.assertIn("Adjustable Voltage Supply", (dest / "phones/iphone-18-pro/index.html").read_text())
        self.assertEqual(audited["cmf|phone 1"]["audit_extra_specifications"]["ois"]["status"], "not_disclosed")
        self.assertEqual(audited["cmf|phone 1"]["audit_extra_specifications"]["display_resolution"]["value"], "2400 × 1080")
        js = (dest / "mobile-research-preview.js").read_text()
        self.assertIn('"charging_description", "wired_charge_reference", "wireless_charging"', js)
        # Audited extra facts are merged into the one grouped specification sheet.
        self.assertIn("audit_extra_specifications", js)
        self.assertIn("groupedSpecSheet(specEntries)", js)
        for group in ("Performance", "Display", "Camera", "Battery and charging",
                      "Software and updates", "Connectivity", "Build and design"):
            self.assertIn('"' + group + '"', js)

    def test_p4r_alias_and_redmi_display_fields_use_exact_india_evidence(self):
        dest = Path(__file__).with_name("public")
        cards = {c["model_key"]: c for c in json.loads(
            (dest / "data/mobile_research_catalogue.json").read_text())["model_cards"]}
        budget = json.loads((dest / "data/india_18_budget_phone_research.json").read_text())
        cards.update({c["model_key"]: c for c in budget["model_cards"]})
        self.assertEqual(cards["realme|p4r 5g smartphone"]["specifications"]["operating_system"]["value"],
                         "realme UI 7.0 based on Android 16.")
        exact = cards["redmi|15c 5g"]["audit_extra_specifications"]
        self.assertEqual(exact["display_resolution"]["value"], "1600 × 720 pixels")
        self.assertIn("HD+", exact["display_type"]["value"])
        self.assertEqual(cards["redmi|13 5g"]["audit_extra_specifications"]["display_resolution"]["source_kind"],
                         "exact_india_listing")

    def test_exact_realme_variants_keep_verified_source_details(self):
        dest = Path(__file__).with_name("public")
        cards = {c["model_key"]: c for c in json.loads(
            (dest / "data/mobile_research_catalogue.json").read_text())["model_cards"]}
        for color in ("frost", "thunder"):
            c = cards["realme|narzo 100 lite 5g " + color]
            self.assertEqual(c["specifications"]["rear_camera_system"]["value"], "13MP autofocus main camera.")
            self.assertEqual(c["specifications"]["battery_mah_typical"]["value"], 7000)
            self.assertEqual(c["audit_extra_specifications"]["ois"]["status"], "not_disclosed")
        c = cards["realme|narzo 100x 5g midnight"]
        self.assertEqual(c["specifications"]["operating_system"]["value"], "realme UI 7.0 based on Android 16.")
        self.assertEqual(c["specifications"]["operating_system"]["source_url"], "https://www.realme.com/in/realme-narzo-100x-5g")
        p3 = cards["realme|p3"]["audit_extra_specifications"]
        self.assertEqual(p3["display_resolution"]["value"], "2400 × 1080 pixels")
        self.assertIn("three OS upgrades and four years", p3["comparison_software"]["value"])
        self.assertEqual(cards["realme|p3 ultra"]["audit_extra_specifications"]["ip_rating"]["value"],
                         "IP66, IP68 and IP69 under manufacturer lab conditions")

    def test_poco_x8_india_battery_and_power_variant_do_not_mix(self):
        dest = Path(__file__).with_name("public")
        cards = {c["model_key"]: c for c in json.loads(
            (dest / "data/mobile_research_catalogue.json").read_text())["model_cards"]}
        base = cards["poco|x8 5g"]
        self.assertIn("9000mAh silicon-carbon battery in India", base["specifications"]["battery_and_charging"]["value"])
        more = cards["poco|x8 power 5g"]["audit_extra_specifications"]
        self.assertEqual(more["chipset"]["value"], "Qualcomm Snapdragon 6 Gen 5")
        self.assertIn("10000 mAh", more["battery_capacity_description"]["value"])
        self.assertIn("27 W wired reverse", more["wired_charge_reference"]["value"])
        self.assertEqual(more["ois"]["source_kind"], "independent_model_review")

    def test_poco_india_model_scoped_evidence(self):
        from python.phone_spec_completeness_reviews import _field_source
        dest = Path(__file__).with_name("public")
        cards = {c["model_key"]: c for c in json.loads(
            (dest / "data/mobile_research_catalogue.json").read_text())["model_cards"]}
        for key in ("poco|x7 pro", "poco|x7 pro 5g"):
            self.assertEqual(cards[key]["specifications"]["battery_mah_typical"]["value"], 6550)
        self.assertIn("7550mAh", cards["poco|f7"]["specifications"]["battery_and_charging"]["value"])
        m8 = cards["poco|m8 power 5g"]["audit_extra_specifications"]
        self.assertEqual(m8["chipset"]["value"], "Qualcomm Snapdragon 4 Gen 4")
        self.assertEqual(m8["display_resolution"]["source_kind"], "exact_india_listing")
        self.assertEqual(m8["gpu"]["source_kind"], "matched_chipmaker")
        self.assertEqual(m8["ois"]["status"], "not_disclosed")
        self.assertFalse(_field_source("poco|m7 5g", "gpu", m8["gpu"], ""))
        self.assertIn("18 W phone charging", enrich({"model_key": "poco|m7 5g"}
                      )["audit_extra_specifications"]["wired_charge_reference"]["value"])

    def test_oppo_india_conflicts_are_not_confirmed_specs(self):
        dest = Path(__file__).with_name("public")
        cards = {c["model_key"]: c for c in json.loads(
            (dest / "data/mobile_research_catalogue.json").read_text())["model_cards"]}
        for key in ("oppo|k13 turbo", "oppo|k13 turbo 5g"):
            card = cards[key]
            self.assertEqual(card["specifications"]["rear_camera_system"]["value"],
                             "50MP main and one 2MP monochrome rear camera.")
            self.assertTrue(card["specifications"]["rear_camera_system"]["source_url"].endswith("/k13-turbo/specs/"))
            self.assertEqual(card["audit_extra_specifications"]["ois"]["status"], "conflicting")
            self.assertNotIn("ois", card["specifications"])
        k14 = cards["oppo|k14x 5g"]
        self.assertIn("conflicting IP54 and IP64", k14["specifications"]["durability"]["value"])
        self.assertEqual(k14["audit_extra_specifications"]["ip_rating"]["status"], "conflicting")
        self.assertIn("validSource && !unresolved", (dest / "mobile-research-preview.js").read_text())

    def test_infinix_exact_india_fallback_and_conflicting_source_handling(self):
        from python.phone_spec_completeness_reviews import _field_source
        card = enrich({"model_key": "infinix|hot 11", "specifications": {}})
        gpu = card["audit_extra_specifications"]["gpu"]
        self.assertEqual(gpu["value"], "Arm Mali-G52 MC2")
        self.assertIn("Exact India retailer listing", render_extra_specs(card))
        self.assertIn("Chip manufacturer", render_extra_specs(card))
        self.assertFalse(_field_source("infinix|hot 30i", "gpu", gpu, ""))
        card = enrich({"model_key": "infinix|note 40x 5g", "specifications": {}})
        extra = card["audit_extra_specifications"]
        self.assertEqual(extra["ois"]["status"], "conflicting")
        self.assertEqual(extra["display_resolution"]["value"], "2460 × 1080 pixels")
        self.assertIn("18 W", extra["wired_charge_reference"]["value"])
        self.assertEqual(extra["display_resolution"]["source_kind"], "exact_india_listing")
        card = enrich({"model_key": "infinix|hot 50 5g", "specifications": {}})
        self.assertEqual(card["audit_extra_specifications"]["ois"]["status"], "not_disclosed")


    def test_current_budget_overlay_preserves_exact_smart_20_fields(self):
        dest = Path(__file__).with_name("public")
        overlay = json.loads((dest / "data/india_18_budget_phone_research.json").read_text())
        card = next(c for c in overlay["current_review_cards"] if c["model_key"] == "infinix|smart 20 4g")
        self.assertEqual(card["audit_extra_specifications"]["gpu"]["value"], "Arm Mali-G52 (core count not stated)")
        self.assertEqual(card["audit_extra_specifications"]["display_resolution"]["value"], "1576 × 720 pixels")
        self.assertEqual(card["audit_extra_specifications"]["ip_rating"]["value"], "IP64")
        self.assertFalse(card["purchase_eligible"])
        self.assertNotIn("gpu", card["specifications"])


    def test_campaign_and_chipmaker_sources_are_exact(self):
        dest = Path(__file__).with_name("public")
        data = json.loads((dest / "data/india_recent_manufacturer_research.json").read_text())
        card = next(c for c in data["model_cards"] if c["model_key"] == "karbonn|rebel pro")
        self.assertEqual(card["audit_extra_specifications"]["ip_rating"]["value"], "IP64")
        self.assertIn("More source-verified specifications", render_extra_specs(card))
        self.assertIn("Chip manufacturer", render_extra_specs(card))
        from python.phone_spec_completeness_reviews import _field_source
        self.assertFalse(_field_source("karbonn|rebel", "ip_rating", {"source_url":"https://karbonnr-bel.com/rebel-pro"}, ""))

    def test_lava_virat_editions_and_motorola_camera_evidence_are_not_mixed(self):
        standard = enrich({"model_key": "lava|virat v1 5g", "specifications": {}})
        pro = enrich({"model_key": "lava|virat v1 pro 5g", "specifications": {}})
        self.assertIn("10 W charger", standard["audit_extra_specifications"]["wired_charge_reference"]["value"])
        self.assertIn("18 W", pro["audit_extra_specifications"]["wired_charge_reference"]["value"])
        self.assertEqual(pro["audit_extra_specifications"]["gpu"]["value"], "Arm Mali-G57 MC2 (T8200)")
        fusion = enrich({"model_key": "motorola|edge 50 fusion", "specifications": {}})
        ultra = enrich({"model_key": "motorola|edge 50 ultra", "specifications": {}})
        self.assertIn("13 MP", fusion["audit_extra_specifications"]["rear_ultrawide_note"]["value"])
        self.assertIn("50 MP", ultra["audit_extra_specifications"]["rear_ultrawide_note"]["value"])
        self.assertEqual(ultra["audit_extra_specifications"]["ois"]["source_kind"], "independent_model_review")

    def test_phone_4b_and_oneplus_variant_sources_keep_exact_scope(self):
        from python.phone_spec_completeness_reviews import _field_source
        details = enrich({"model_key": "nothing|phone 4b"})["audit_extra_specifications"]
        self.assertEqual(details["gpu"]["value"], "Qualcomm Adreno 810")
        self.assertEqual(details["gpu"]["source_kind"], "exact_india_listing")
        self.assertFalse(_field_source("nothing|phone 4a pro", "gpu", details["gpu"], ""))
        self.assertFalse(_field_source("nothing|phone 4b", "cpu_layout", details["gpu"], ""))
        self.assertFalse(_field_source("nothing|phone 4b", "battery_capacity_description", details["wired_charge_reference"], ""))
        variant = enrich({"model_key": "oneplus|15r 16gb 512gb"})["audit_extra_specifications"]
        standard = enrich({"model_key": "oneplus|15r"})["audit_extra_specifications"]
        self.assertIn("512 GB", variant["storage_gb"]["value"])
        self.assertNotIn("storage_gb", standard)
        self.assertFalse(_field_source("oneplus|15r", "storage_gb", variant["storage_gb"], ""))
        lite = enrich({"model_key": "oneplus|n6 lite", "specifications": {"rear_main_mp": {"value": 13}}})
        self.assertIn("software upscaling", lite["audit_extra_specifications"]["rear_camera_system"]["value"])
        self.assertEqual(lite["specifications"]["rear_main_mp"]["value"], 13)
        self.assertEqual(lite["audit_extra_specifications"]["ois"]["status"], "not_disclosed")
        n6 = enrich({"model_key": "oneplus|n6 5g"})["audit_extra_specifications"]
        self.assertIn("Mali-G57 dual-core", n6["gpu"]["value"])
        self.assertFalse(_field_source("oneplus|n6 lite", "gpu", n6["gpu"], ""))
        self.assertEqual(n6["display_resolution"]["value"], "1570 × 720 pixels")

    def test_oppo_lte_variants_do_not_inherit_wifi_5ghz_as_cellular_5g(self):
        public = Path(__file__).with_name("public")
        cards = {c["model_key"]: c for c in json.loads((public / "data/mobile_research_catalogue.json").read_text())["model_cards"]}
        for key in ("oppo|a3x 128gb", "oppo|a5x"):
            network = cards[key]["specifications"]["network_support"]
            self.assertEqual(network["value"], "4G LTE")
            self.assertEqual(network["evidence_status"], "MANUFACTURER_CORRECTED")
        self.assertEqual(cards["oppo|a5 5g"]["specifications"]["network_support"]["value"], "5G")
        self.assertEqual(cards["oppo|a6 pro"]["specifications"]["network_support"]["value"], "5G")
        ce6 = cards["oneplus|nord ce 6 5g"]["audit_extra_specifications"]["ois"]
        ce6_lite = cards["oneplus|nord ce 6 lite 5g"]["audit_extra_specifications"]["ois"]
        self.assertIn("Dual-axis", ce6["value"])
        self.assertIn("No optical stabilization", ce6_lite["value"])
        self.assertEqual(ce6_lite["source_kind"], "independent_model_review")

    def test_redmi_india_specs_distinguish_base_pro_and_update_policies(self):
        def more(key):
            return enrich({"model_key": key})["audit_extra_specifications"]

        self.assertEqual(more("redmi|a5")["display_resolution"]["value"], "1650 × 720 pixels")
        self.assertEqual(more("redmi|note 13 5g")["ois"]["status"], "not_disclosed")
        self.assertIn("HP3", more("redmi|note 13 pro 5g")["ois"]["value"])
        self.assertIn("six years", more("redmi|redmi 15a 5g")["comparison_software"]["value"])
        self.assertIn("four years", more("redmi|redmi a7")["comparison_software"]["value"])
        variant = more("samsung|galaxy a06 5g light")["rear_ultrawide_note"]
        self.assertIn("light-gray-64gb-sm-a066bzadins", variant["source_url"])
        self.assertIn("2 MP depth", variant["value"])

    def test_samsung_india_variants_have_model_specific_charging_and_camera(self):
        def more(key):
            return enrich({"model_key": f"samsung|galaxy {key}"})["audit_extra_specifications"]

        a07 = more("a07 5g")
        self.assertEqual(a07["chipset"]["source_kind"], "exact_india_listing")
        self.assertEqual(a07["gpu"]["value"], "Arm Mali-G57 MC2")
        self.assertEqual(a07["gpu"]["source_kind"], "matched_chipmaker")
        self.assertIn("No rear optical", more("a16 5g")["ois"]["value"])
        self.assertIn("50 MP main", more("a17 5g")["ois"]["value"])
        self.assertIn("25 W", more("a27 5g")["wired_charge_reference"]["value"])
        self.assertIn("45 W", more("a37 5g")["wired_charge_reference"]["value"])
        self.assertIn("sm-a376ezagins", more("a37 5g")["ois"]["source_url"])
        f05 = more("f05")
        self.assertEqual(f05["ip_rating"]["status"], "not_disclosed")
        self.assertEqual(f05["comparison_refresh_note"]["value"], "60 Hz display refresh")
        self.assertIn("1080p at 60 fps", f05["rear_video"]["value"])

    def test_samsung_f_series_does_not_inherit_ip_or_confuse_charger_with_phone(self):
        def more(key):
            return enrich({"model_key": f"samsung|galaxy {key}"})["audit_extra_specifications"]

        self.assertIn("No rear optical", more("f06 5g")["ois"]["value"])
        self.assertIn("64gb-sm-e066bzbdins", more("f06 5g bahama")["ip_rating"]["source_url"])
        self.assertEqual(more("f06 5g bahama")["ip_rating"]["status"], "not_disclosed")
        self.assertEqual(more("f70 pro 5g")["ip_rating"]["status"], "conflicting")
        self.assertIn("25 W", more("f22")["wired_charge_reference"]["value"])
        self.assertIn("15 W", more("f22")["wired_charge_reference"]["value"])
        self.assertIn("128-gb", more("m04 128gb")["display_resolution"]["source_url"])

    def test_exact_m_series_corrections_do_not_blend_sibling_hardware(self):
        cards = json.loads((Path(__file__).with_name("public") / "data/mobile_research_catalogue.json").read_text())["model_cards"]
        by_key = {c["model_key"]: c["specifications"] for c in cards}
        m06 = by_key["samsung|galaxy m06 5g"]
        m16 = by_key["samsung|galaxy m16 5g"]
        self.assertEqual(m06["security_support_years"]["value"], 4)
        self.assertEqual(m16["security_support_years"]["value"], 6)
        self.assertIn("Android 14", m16["operating_system"]["value"])
        self.assertIn("Interim_Report.pdf", m16["operating_system"]["source_url"])
        m14 = by_key["samsung|galaxy m14 4g"]
        self.assertIn("5000mAh", m14["battery_and_charging"]["value"])
        self.assertIn("6.7-inch", m14["display_type_description"]["value"])
        self.assertEqual(m14["battery_mah_typical"]["value"], 5000)
        m47 = enrich({"model_key": "samsung|galaxy m47 5g"})["audit_extra_specifications"]
        self.assertIn("IP64", m47["ip_rating"]["value"])

    def test_exact_flagship_sku_keeps_chipset_and_security_source_separate(self):
        cards = json.loads((Path(__file__).with_name("public") / "data/mobile_research_catalogue.json").read_text())["model_cards"]
        by_key = {c["model_key"]: c for c in cards}
        for key in ("samsung|galaxy s24", "samsung|galaxy s24 5g"):
            self.assertIn("Snapdragon 8 Gen 3", by_key[key]["specifications"]["chipset"]["value"])
        self.assertNotIn("security_update_policy", by_key["samsung|galaxy s24 5g"]["specifications"])
        extra = lambda model: by_key[f"samsung|galaxy {model}"]["audit_extra_specifications"]
        self.assertIn("Exynos 2400", extra("s24 plus")["chipset"]["value"])
        self.assertEqual(extra("s24 plus")["gpu"]["value"], "Samsung Xclipse 940")
        self.assertIn("Exynos 2600", extra("s26")["chipset"]["value"])
        self.assertEqual(extra("s26")["gpu"]["value"], "Samsung Xclipse 960")
        self.assertIn("25 W", extra("s26")["wired_charge_reference"]["value"])
        self.assertIn("3× telephoto", extra("s26 fe")["ois"]["value"])

    def test_exact_fold_tecno_vivo_variants_never_promote_unconfirmed_ois(self):
        def more(key):
            return enrich({"model_key": key})["audit_extra_specifications"]

        fold = more("samsung|galaxy z fold 8")
        self.assertIn("2448 × 1848", fold["display_resolution"]["value"])
        self.assertIn("45 W", fold["wired_charge_reference"]["value"])
        self.assertIn("50 MP", fold["rear_ultrawide_note"]["value"])
        curve = more("tecno|pova curve 5g")
        self.assertEqual(curve["display_resolution"]["value"], "2436 × 1080 pixels")
        self.assertIn("no optical", curve["ois"]["value"])
        self.assertEqual(more("tecno|pova 8 5g")["ois"]["status"], "not_disclosed")
        self.assertEqual(more("vivo|s2 5g")["ois"]["status"], "conflicting")
        self.assertIn("Mali-G615", more("vivo|s2 5g")["gpu"]["value"])
        self.assertEqual(more("vivo|s2 fe")["display_resolution"]["value"], "2800 × 1260 pixels")

    def test_exact_vivo_ois_and_india_support_terms(self):
        def extra(k):
            return enrich({"model_key": "vivo|" + k})["audit_extra_specifications"]

        self.assertIn("G625", extra("t5 5g")["gpu"]["value"])
        self.assertIn("IP54", extra("v30 pro")["ip_rating"]["value"])
        self.assertIn("IP68", extra("v40 pro")["ip_rating"]["value"])
        self.assertIn("2750", extra("v80")["display_resolution"]["value"])
        self.assertIn("8 MP", extra("x200 fe")["rear_ultrawide_note"]["value"])

    def test_exact_last_india_models_retain_source_distinctions(self):
        def extra(k):
            return enrich({"model_key": k})["audit_extra_specifications"]

        self.assertIn("2504 × 2312", extra("vivo|x fold6")["display_resolution"]["value"])
        self.assertEqual(extra("xiaomi redmi|redmi note 17 5g")["ip_rating"]["value"], "IP65")
        self.assertEqual(extra("xiaomi|14 civi")["ip_rating"]["status"], "conflicting")
        self.assertIn("0.08 MP auxiliary", extra("vivo|y11 5g")["rear_ultrawide_note"]["value"])  # main MP conflicts on vivo page
        self.assertIn("50 MP", extra("vivo|y21 5g")["rear_ultrawide_note"]["value"])

    def test_remaining_exact_phone_notes_do_not_invent_missing_hardware(self):
        def extra(model):
            return enrich({"model_key": model})["audit_extra_specifications"]

        for model in ("lava|bold n2 5g", "lava|shark 2 5g"):
            f = extra(model)["display_resolution"]
            self.assertEqual(f["status"], "conflicting")
            self.assertIn("1612", f["value"])
            self.assertIn("1600", f["value"])
            self.assertIn(">Evidence checked</a>", render_extra_specs({"audit_extra_specifications": {"display_resolution": f}}))
        self.assertEqual(extra("infinix|smart 8 128gb")["ip_rating"]["status"], "not_disclosed")
        self.assertEqual(extra("motorola|moto g34 5g")["ois"]["status"], "not_disclosed")
        self.assertIn("0.8 MP", extra("karbonn|rebel")["rear_ultrawide_note"]["value"])
        pro = extra("lava|virat v1 pro 5g")
        self.assertNotIn("status", pro["rear_ultrawide_note"])
        self.assertIn("207 g", pro["weight"]["value"])
        from python.phone_spec_completeness_reviews import _field_source
        fact = dict(extra("lava|bold n2 5g")["display_resolution"])
        fact.pop("status")
        self.assertFalse(_field_source("lava|bold n2 5g", "display_resolution", fact, ""))

    def test_source_backed_apple_a_z_keeps_model_and_memory_sku_boundaries(self):
        def extra(k):
            return enrich({"model_key": "apple|" + k})["audit_extra_specifications"]
        self.assertIn("Qi", extra("iphone 11")["wireless_charging"]["value"])
        self.assertIn("Ceramic Shield", extra("iphone 13")["build_material"]["value"])
        self.assertIn("6 (", extra("iphone 15 plus")["wifi"]["value"])
        self.assertIn("26 hours", extra("iphone 15 plus")["battery_endurance"]["value"])
        self.assertNotIn("26 hours", extra("iphone 15")["battery_endurance"]["value"])
        self.assertIn("256", extra("iphone 15 256gb")["storage_gb"]["value"])
        self.assertIn("512", extra("iphone 15 512gb")["storage_gb"]["value"])
        self.assertIn("7 (", extra("iphone 16")["wifi"]["value"])
        self.assertNotIn("battery_capacity_description", extra("iphone 16"))

    def test_apple_india_a_z_keeps_sim_playback_and_camera_boundaries(self):
        def extra(key):
            return enrich({"model_key": "apple|" + key})["audit_extra_specifications"]
        for key, local, streamed in (
            ("iphone 16 pro max", "33", "29"), ("iphone 17", "30", "27"),
            ("iphone 17 pro", "31", "28"), ("iphone 17 pro max", "37", "33")
        ):
            fields = extra(key)
            self.assertIn(f"{local} hours local", fields["battery_endurance"]["value"])
            self.assertIn(f"{streamed} hours streamed", fields["battery_endurance"]["value"])
            self.assertIn("nano-SIM", fields["sim_type"]["value"])
            self.assertNotIn("battery_capacity_description", fields)
        self.assertIn("120 fps", extra("iphone 16 pro")["rear_video"]["value"])
        self.assertNotIn("120 fps", extra("iphone 16 plus")["rear_video"]["value"])
        self.assertIn("Wi-Fi 6", extra("iphone 16e 256gb")["wifi"]["value"])
        self.assertIn("Wi-Fi 7", extra("iphone 17 pro")["wifi"]["value"])
        self.assertIn("512", extra("iphone 17e 512gb")["storage_gb"]["value"])
        self.assertIn("480", extra("iphone 17e 512gb")["charging_port"]["value"])
        self.assertNotIn("Ultra Wideband", extra("iphone 17e")["nfc"]["value"])

    def test_india_weight_preserves_finishes_and_existing_values(self):
        def weight(model):
            return enrich({"model_key": model})["audit_extra_specifications"]["weight"]
        self.assertEqual(weight("iqoo|15")["value"], "216.2 g (Alpha); 220 g (Legend); 221 g (Apex)")
        self.assertEqual(weight("iqoo|z9x 5g")["value"], "199 g (Tornado Green and Storm Grey)")
        self.assertIn("198.9 g", weight("infinix|note 50x")["value"])
        self.assertIn("Frost Silver", weight("realme|narzo 100 lite 5g frost")["value"])
        self.assertIn("protective films", weight("vivo|x300 ultra")["value"])
        self.assertEqual(weight("infinix|smart 20 4g")["source_kind"], "independent_model_review")
        old = {"model_key": "iqoo|15", "specifications": {"weight": {"value": "221 g Apex", "source_url": "https://www.iqoo.com/in/products/param/iqoo15"}}}
        self.assertEqual(enrich(old)["specifications"], old["specifications"])
        self.assertNotIn("weight", enrich(old).get("audit_extra_specifications", {}))

    def test_exact_conflict_does_not_fill_detail_page_resolution_gap(self):
        from python.phone_research_pages import missing_labels
        card = {
            "model_key": "example|exact model", "brand": "Example", "model": "Exact model",
            "missing_specifications": ["display_resolution"],
            "audit_extra_specifications": {
                "display_resolution": {"value": "1600 × 720 versus 1612 × 720", "status": "conflicting",
                                       "source_url": "https://example.test/model"}
            },
        }
        self.assertIn("Display resolution", missing_labels(card, []))
        card["audit_extra_specifications"]["display_resolution"] = {"value": "1600 × 720"}
        self.assertNotIn("Display resolution", missing_labels(card, []))
