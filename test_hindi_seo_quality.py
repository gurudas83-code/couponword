"""Ten independent quality contracts for the Hindi phone SEO publication layer."""
from __future__ import annotations

from python.hindi_buyer_pages import PAGES as HINDI_BUYER_PAGES
from python.iqoo_buyer_pages import COMPARE as IQOO_COMPARE
from python.retired_pages import HIDDEN, anchor, merged

import json
import unittest
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit
from xml.etree import ElementTree as ET

from python.phone_research_pages import EDITORIAL_MODEL_KEYS, accepted_specs, eligible, slug_for
from python.phone_fact_pages import made as fact_pages
from python.phone_hindi_pages import BUDGETS, GUIDE_COPY
from python.under25_seo_pages import HI as UNDER25_HI, CATEGORY_TEXT as UNDER25_CATEGORIES, valid_data as under25_data, pth as under25_path
from python.mobile_seo_comparisons import HI as COMPARE_HI, SOURCE as COMPARE_SOURCE, path_for as compare_path

ROOT = Path(__file__).resolve().parent
PUBLIC = ROOT / "public"
SITE = "https://coupon-world.in"


def hindi_static_urls():
    """Hand-written Hindi pages in hi-static/ are published under /hi/."""
    root = Path(__file__).resolve().parent / "hi-static"
    return {SITE + "/hi/" + str(page.parent.relative_to(root)).replace("\\", "/") + "/"
            for page in root.rglob("index.html")} if root.is_dir() else set()

class Parsed(HTMLParser):
    def __init__(self, content):
        super().__init__()
        self.links, self.canonical, self.alternates, self.h1, self.lang = [], [], [], 0, None
        self.feed(content)
    def handle_starttag(self, name, attrs):
        d = dict(attrs)
        if name == "html": self.lang = d.get("lang")
        if name == "h1": self.h1 += 1
        if name == "link" and d.get("rel") == "canonical": self.canonical.append(d.get("href"))
        if name == "link" and d.get("rel") == "alternate": self.alternates.append((d.get("hreflang"),d.get("href")))
        if name == "a": self.links.append(d.get("href") or "")

def get(route):
    target = PUBLIC / route.lstrip("/")
    if route.endswith("/"): target /= "index.html"
    return target.read_text(encoding="utf-8")

class HindiSEOContracts(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.guides=json.loads((ROOT/"data/phone-guides.json").read_text(encoding="utf-8"))["pages"]
        catalogue=json.loads((PUBLIC/"data/mobile_research_catalogue.json").read_text(encoding="utf-8"))
        cards={c["model_key"]: c for c in catalogue["model_cards"]}
        cls.phones=[cards[k] for k in EDITORIAL_MODEL_KEYS if k in cards and eligible(cards[k])]
        cls.cards=cards
        cls.comparison_intake=json.loads(COMPARE_SOURCE.read_text(encoding="utf-8"))["pairs"]
        cls.routes=["/hi/seo/"+g["slug"]+".html" for g in cls.guides]
        cls.routes+=["/hi/phones/"+slug_for(card)+"/" for card in cls.phones]
        cls.routes+=["/hi/guides/phone-budget-guides/","/hi/phones/","/hi/phones/all/","/hi/"]
        cls.routes+=["/hi/seo/top-30-phone-research-india.html", "/hi/guides/smartphone-buying-guide/"]
        coverage=json.loads((PUBLIC/"data/mobile_query_answer_coverage.json").read_text(encoding="utf-8"))
        from python.crawl_focus import NOINDEX_ROUTES  # spam-risk duplicates are noindex after the answers build
        cls.answer_routes=["/hi/answers/"]+[x["hindi_route"] for x in coverage["answers"]
                                            if x["indexable"] and x["hindi_route"] not in NOINDEX_ROUTES]
        cls.answer_routes=[r for r in cls.answer_routes if r not in merged()]
        cls.guide_count=sum("/hi/seo/"+g["slug"]+".html" not in merged() for g in cls.guides)
        cls.routes=[r for r in cls.routes if r not in merged()]
        cls.routes+=cls.answer_routes
        # Hindi TV section: hub, size guides and calculator (English twins live at the same path without /hi).
        cls.tv_routes=["/hi/tvs/","/hi/tvs/tv-size-calculator/"]+[f"/hi/tvs/{size}-inch/" for size in (32,42,43,55,65,75)]
        cls.sitemap={e.text for e in ET.parse(PUBLIC/"sitemap.xml").getroot().iter() if e.tag.endswith("}loc")}

    def test_hindi_bgmi_under_30k_does_not_treat_display_hz_as_game_fps(self):
        route = "/hi/answers/phone-for-bgmi-under-30000/"  # now a part of the ₹30,000 gaming page
        html = get(merged()[route]).split(f'id="{anchor(route)}"', 1)[1].split("</section>", 1)[0]
        self.assertIn("BGMI के लिए दो सबूत: मेनू और असली मैच", html)
        self.assertIn("अगर वीडियो में गेम का मापा FPS नहीं दिखता", html)
        self.assertIn("/faq/709-guide-on-enabling-90-fps/", html)
        self.assertIn("/faq/626-why-am-i-experiencing-frame-drop/", html)
        self.assertNotIn("हर ज़रूरी शर्त पूरी करते हैं", html)
        self.assertNotIn("BGMI के लिए दो सबूत", get("/hi/answers/phone-for-bgmi-under-25000/"))

    def test_hindi_40k_gaming_explains_when_extra_budget_helps(self):
        route = "/hi/answers/gaming-phone-under-40000/"
        html = get(merged()[route]).split(f'id="{anchor(route)}"', 1)[1].split("</section>", 1)[0]
        self.assertIn("₹30,000 से ₹40,000: ज़्यादा पैसे कब दें?", html)
        self.assertIn("आख़िरी दस मिनट", html)
        self.assertIn("https://www.realme.com/in/realme-p4s-5g/specs", html)
        self.assertIn("https://www.vivo.com/in/products/param/t5-pro-5g", html)
        self.assertNotIn("OnePlus 12R", html)  # seen sold out
        self.assertNotIn("₹30,000 से ₹40,000: ज़्यादा पैसे कब दें?", get("/answers/gaming-phone-under-40000/"))

    def test_retired_hindi_20k_gaming_answer_forwards_to_the_kept_one(self):
        route = "/hi/answers/gaming-phone-under-20k/"
        body = get(route)
        self.assertIn('content="0; url=/hi/answers/5g-mobile-under-20000/"', body)
        self.assertIn('content="noindex,follow"', body)
        self.assertNotIn(SITE + route, self.sitemap)

    def test_01_exact_twenty_english_topic_mirrors(self):
        self.assertEqual(len(self.guides),20)
        self.assertEqual(set(GUIDE_COPY),{p["slug"] for p in self.guides})
        for page in self.guides:
            if "/hi/seo/"+page["slug"]+".html" not in merged(): self.assertIn("हिंदी",get("/hi/seo/"+page["slug"]+".html"))
            self.assertTrue((PUBLIC/"seo"/(page["slug"]+".html")).is_file())

    def test_02_exact_fifty_eligible_model_mirrors(self):
        self.assertEqual(len(self.phones),50)
        self.assertEqual(len({slug_for(c) for c in self.phones}),50)
        for card in self.phones:
            self.assertTrue((PUBLIC/"phones"/slug_for(card)/"index.html").is_file())
            self.assertIn("स्पेसिफिकेशन",get("/hi/phones/"+slug_for(card)+"/"))

    def test_03_unique_hindi_canonical_urls_and_single_h1(self):
        self.assertEqual(len(self.routes),56+self.guide_count+len(self.answer_routes))
        self.assertEqual(len(set(self.routes)),56+self.guide_count+len(self.answer_routes))
        for route in self.routes:
            parsed=Parsed(get(route))
            self.assertEqual(parsed.lang,"hi-IN",route)
            self.assertEqual(parsed.h1,1,route)
            self.assertEqual(parsed.canonical,[SITE+route],route)

    def test_04_self_referencing_english_and_hindi_hreflang(self):
        pairs=[("/seo/"+p["slug"]+".html","/hi/seo/"+p["slug"]+".html") for p in self.guides if "/seo/"+p["slug"]+".html" not in merged()]
        pairs += [("/phones/"+slug_for(c)+"/","/hi/phones/"+slug_for(c)+"/") for c in self.phones]
        pairs += [("/phones/","/hi/phones/"),("/guides/phone-budget-guides/","/hi/guides/phone-budget-guides/"),("/guides/smartphone-buying-guide/","/hi/guides/smartphone-buying-guide/")]
        pairs += [(route.removeprefix("/hi"),route) for route in self.answer_routes]
        for english,hindi in pairs:
            required={("en-IN",SITE+english),("hi-IN",SITE+hindi)}
            self.assertTrue(required<=set(Parsed(get(english)).alternates),english)
            self.assertTrue(required<=set(Parsed(get(hindi)).alternates),hindi)

    def test_05_manufacturer_evidence_links_and_values_kept(self):
        for card in self.phones:
            page=get("/hi/phones/"+slug_for(card)+"/")
            links=set(Parsed(page).links)
            for _,value in accepted_specs(card):
                self.assertIn(str(value["source_url"]),links,card["model_key"])
            self.assertIn("कीमत",page)

    def test_06_hindi_indexables_in_sitemap_and_no_english_duplicates(self):
        for route in self.routes:
            (self.assertNotIn if HIDDEN.match(route) else self.assertIn)(SITE+route,self.sitemap,route)
        expected_under25 = {SITE + UNDER25_HI}
        expected_compare = {SITE + COMPARE_HI} | {SITE + r for r in HINDI_BUYER_PAGES if r.startswith(COMPARE_HI)} | {SITE + "/hi" + IQOO_COMPARE}
        self.assertEqual({u for u in self.sitemap if u.startswith(SITE + UNDER25_HI)}, expected_under25)
        self.assertEqual({u for u in self.sitemap if u.startswith(SITE + COMPARE_HI)}, expected_compare)
        self.assertEqual(
            {u for u in self.sitemap if u.startswith(SITE + "/hi/")},
            {SITE + route for route in [r for r in self.routes if not HIDDEN.match(r)] + self.tv_routes + fact_pages(PUBLIC, "/hi/phones/")} | expected_under25 | expected_compare
            | hindi_static_urls() | {SITE + r for r in HINDI_BUYER_PAGES} | {SITE + "/hi/guides/charger-in-box/", SITE + "/hi/guides/phone-price-now-or-wait/"},
        )

    def test_06b_hindi_tv_pages_are_hindi_with_english_twins(self):
        for route in self.tv_routes:
            parsed=Parsed(get(route))
            self.assertEqual(parsed.lang,"hi-IN",route)
            self.assertEqual(parsed.h1,1,route)
            self.assertEqual(parsed.canonical,[SITE+route],route)
            self.assertIn('hreflang="en-IN" href="'+SITE+route.removeprefix("/hi")+'"',get(route))

    def test_07_old_budget_pages_open_the_filtered_hindi_list(self):
        self.assertEqual(BUDGETS,tuple(range(10000,100001,5000)))
        page=get("/hi/phones/all/")
        for amount in BUDGETS:
            route=f"/hi/budgets/{amount}/"
            old=get(route)
            self.assertIn('content="noindex,follow"',old)
            self.assertNotIn(SITE+route,self.sitemap)
            band=old.split('url=/hi/phones/all/#budget=',1)[1].split('"',1)[0]
            low,high=map(int,band.split("-"))
            self.assertTrue(low<amount<=high,band)
            self.assertIn(f'<option value="{band}">',page)

    def test_08_hindi_list_makes_no_ranking_or_live_offer_claim(self):
        page=get("/hi/phones/all/")
        self.assertIn("यह रैंकिंग नहीं है",page)
        self.assertEqual(page.count("आख़िरी दाम दुकान पर मिलाएँ"),1)
        self.assertNotIn('"Offer"',page)
        self.assertNotIn("AggregateRating",page)

    def test_10_no_broken_internal_hindi_links(self):
        for route in self.routes:
            page=get(route)
            if not HIDDEN.match(route): self.assertNotIn("noindex",page)
            for href in Parsed(page).links:
                url=urlsplit(href)
                # An external retailer may legitimately use /hi/ in its own
                # product path; only local/relative URLs are internal pages.
                if url.netloc and url.netloc.casefold() not in {"coupon-world.in", "www.coupon-world.in"}:
                    continue
                if not url.path.startswith("/hi/"): continue
                target=PUBLIC/unquote(url.path).lstrip("/")
                self.assertTrue(target.is_file() or (target/"index.html").is_file(),
                                (route,href))

if __name__ == "__main__":
    unittest.main()
