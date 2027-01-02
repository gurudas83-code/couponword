#!/usr/bin/env python3
"""End-to-end smoke test of the *generated public site*, not a mocked DOM.

Requires: pip install playwright && python -m playwright install chromium
Runs against a loopback static server with controlled offer and API responses.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import contextlib
import functools
import http.server
import json
import re
import sys
import threading
from pathlib import Path

from playwright.sync_api import Error as PlaywrightError, sync_playwright

if __package__:
    from .tv_room_checks_smoke import check_room_tools
else:
    from tv_room_checks_smoke import check_room_tools


if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")


def check_compact_a37(page, url, width):
    """Check the generated A37 guide, including hash navigation and collapsed questions."""
    page.goto(url + "phones/samsung-galaxy-a37-5g/")
    page.wait_for_selector(".a37-tap[aria-expanded=false]")
    assert page.locator(".a37-tap").count() == 5
    assert page.locator(".a37-facts dd:visible").count() == 4
    assert not page.locator(".a37-panel:visible").count()
    assert page.locator(".cwg-share").count() == 1
    assert page.locator(".a37-nav .a37-tap").evaluate_all("""tabs => tabs.every(el => {
        const label = el.querySelector("span").getBoundingClientRect();
        const box = el.getBoundingClientRect();
        return Math.abs(label.top + label.height / 2 - box.top - box.height / 2) < 2 &&
            getComputedStyle(el).borderWidth === getComputedStyle(tabs[0]).borderWidth;
    })"""), width
    if page.locator(".a37-cost strong").inner_text() == "₹48,999":
        assert page.locator(".a37-gap").inner_text() == "₹7,000 above launch"
    page.locator(".a37-buy").click()
    page.locator("#a37-prices").wait_for(state="visible")
    assert page.locator(".a37-prices a").first.inner_text().startswith("Buy at ")
    assert page.locator(".a37-cost").get_attribute("aria-expanded") == "true"
    page.locator("#a37-prices .a37-close").click()
    page.locator("#a37-prices").wait_for(state="hidden")
    assert page.locator(".a37-photo img").evaluate("img => img.naturalWidth > 0")
    page.locator(".a37-photo").click()
    page.locator(".a37-zoom button").click()

    for key in ("prices", "specs", "issues", "questions", "choose"):
        page.locator(f'.a37-tap[aria-controls="a37-{key}"]').click()
        panel = page.locator("#a37-" + key)
        panel.wait_for(state="visible")
        assert page.locator(".a37-panel:visible").count() == 1
        assert page.locator(".a37-facts dd:visible").count() == 4
        assert page.evaluate("document.documentElement.scrollWidth") <= width + 8, (key, width)
        if key == "prices":
            assert panel.locator(".a37-prices a").count() >= 2
            assert panel.locator(".a37-prices strong").first.inner_text() == page.locator(".a37-cost strong").inner_text()
        elif key == "specs":
            assert panel.locator(".spec-source-mark:visible").count() >= 40
            assert panel.locator(".spec-source-mark").first.bounding_box()["height"] >= 44
            assert panel.locator("#specifications").is_visible()
        elif key == "issues":
            assert panel.locator("details").count() == 5
            assert panel.locator(".a37-tip:visible").count() == 5
            assert panel.locator(".a37-kind:visible").count() == 5
            panel.locator("summary").first.click()
            assert panel.locator("details[open] p").first.is_visible()
        elif key == "questions":
            assert panel.locator(".a37-question:visible").count() == 5
            assert panel.locator(".a37-question").count() == 13
            search = panel.locator("#a37-query")
            search.fill("SWIMMING")
            assert panel.locator(".a37-question:visible").count() == 1
            panel.locator(".a37-question:visible > summary").click()
            assert panel.locator(".a37-question:visible .a37-refs a").first.is_visible()
            search.fill("zzzzzzz")
            assert "No matches" in panel.locator(".a37-count").inner_text()
            search.fill("")
            assert panel.locator(".a37-question:visible").count() == 5
        else:
            assert panel.locator("#buyer-comparison").is_visible()
            assert panel.locator(".a37-rival h4").count() == 3
            assert panel.locator('.a37-guides a[href="/phones/samsung-galaxy-a06-5g/"]').count() == 0
        panel.locator(".a37-close").click()
        panel.wait_for(state="hidden")
    page.goto(url + "phones/samsung-galaxy-a37-5g/#a37-issues")
    page.locator("#a37-issues.a37-open").wait_for(state="visible")
    assert page.locator(".a37-panel:visible").count() == 1
    assert page.locator('.a37-nav [aria-expanded=true]').get_attribute("href") == "#a37-issues"
    page.reload()
    page.locator("#a37-issues.a37-open").wait_for(state="visible")
    print(f"PASS {width}px Galaxy A37 buying actions, prices, full specs, fixes, FAQ search, alternatives and direct links")


def open_phone_panels(page):
    """Phone pages and the homepage keep their sections in closed panels. Open them all so the detailed checks below can read every one."""
    script = """() => {
        document.querySelectorAll('.hb-panel').forEach(p => p.classList.add('hb-open'));
        document.querySelectorAll('.hb-set').forEach(d => { d.open = true; });
        if (!document.querySelector('main.pc-page')) return;
        document.querySelectorAll('.pc-panel').forEach(p => { p.hidden = false; p.classList.add('pc-open'); });
        document.querySelectorAll('.pc-notes').forEach(d => { d.open = true; });
    }"""
    try:
        page.evaluate(script)
    except PlaywrightError as error:  # a retired address is forwarding to its new page
        if "Execution context was destroyed" not in str(error):
            raise
        page.wait_for_load_state("domcontentloaded")
        page.evaluate(script)


def check_compact_phones(page, url, width):
    """What a visitor meets: a short overview, one panel at a time, working deep links and no sideways scroll."""
    for route, lang in (("phones/samsung-galaxy-a36-5g/", "en"), ("hi/phones/samsung-galaxy-a36-5g/", "hi"),
                        ("phones/apple-iphone-15-plus/", "en"), ("phones/under-15000/cmf-phone-1/", "en"),
                        ("phones/new-india-mobiles/oppo-f35-5g/", "en"), ("phones/iphone-18-pro/", "en")):
        page.goto(url + route, wait_until="domcontentloaded")
        page.wait_for_selector(".pc-tap[aria-expanded=false]")
        assert not page.locator(".pc-panel:visible").count(), (route, width)
        assert page.locator("main h1:visible").count() == 1, (route, width)
        assert page.locator(".pc-facts dd:visible").count() == 4, (route, width)
        page.locator(".pc-buy").click()
        page.locator("#pc-prices").wait_for(state="visible")
        assert page.locator("#pc-prices .pc-prices a").count() >= 2, (route, width)
        amounts = page.locator(".pc-prices li").filter(has=page.locator("strong"))
        assert not amounts.filter(has=page.locator('a[href*="amazon.in"]')).count(), (route, width)
        if amounts.count():
            assert amounts.first.locator("strong").inner_text() == page.locator(".pc-cost strong").inner_text(), (route, width)
        for tap in page.locator(".pc-nav .pc-tap").all():
            tap.click()
            key = tap.get_attribute("aria-controls")
            page.locator("#" + key).wait_for(state="visible")
            assert page.locator(".pc-panel:visible").count() == 1, (route, key, width)
            assert tap.get_attribute("aria-expanded") == "true", (route, key, width)
            assert page.evaluate("document.documentElement.scrollWidth") <= width + 1, (route, key, width)
            if key == "pc-specs":
                assert page.locator("#pc-specs .spec-rows li:visible").count() >= 8, (route, width)
            page.locator(f"#{key} .pc-close").click()
            page.locator("#" + key).wait_for(state="hidden")
    page.goto(url + "phones/samsung-galaxy-a36-5g/#buyer-faq", wait_until="domcontentloaded")
    page.locator("#buyer-faq").wait_for(state="visible")
    assert page.locator(".pc-panel:visible").count() == 1, width
    print(f"PASS {width}px compact phone pages: overview, prices, every panel and an old deep link")


def check_tv_pages(page, url, width):
    """TV pages as a visitor meets them: closed boxes, one open at a time, the question search and the next TV."""
    for route in ("tvs/sony-k-43s20-bravia-2/", "hi/tvs/lg-oled55c6pla/", "tvs/sony-k-55xr35m2/", "hi/tvs/tcl-c655-43/"):
        page.goto(url + route, wait_until="domcontentloaded")
        page.wait_for_selector(".pc-tap[aria-expanded=false]")
        assert not page.locator(".pc-panel:visible").count(), (route, width)
        for box in ("specs", "prices", "advice", "room", "choose", "questions"):
            tap = page.locator(f'.pc-tap[aria-controls="pc-{box}"]')
            tap.click()
            page.locator(f"#pc-{box}").wait_for(state="visible")
            assert page.locator(".pc-panel:visible").count() == 1, (route, box, width)
            assert tap.get_attribute("aria-expanded") == "true", (route, box, width)
            assert page.evaluate("document.documentElement.scrollWidth") <= width + 1, (route, box, width)
        page.locator(".tb-find input").fill("ps5")
        assert 0 < page.locator(".tb-q:visible").count() < page.locator(".tb-q").count(), (route, width)
        following = page.locator(".tb-ring a").last.get_attribute("href")
        page.locator(".tb-ring a").last.click()
        page.wait_for_url("**" + following)
        assert page.locator(".pc-tap").count() == 6, (following, width)
    print(f"PASS {width}px TV pages: six boxes, one at a time, question search and the next TV")


def check_home_boxes(page, url, width, last="box-hindi", search="#heroSearch"):
    """A homepage as a visitor meets it: search on top, one box open at a time, disclaimer last."""
    page.goto(url, wait_until="domcontentloaded")
    page.wait_for_selector(".hb-tap[aria-expanded=false]")
    assert page.locator(search).is_visible(), width
    assert not page.locator(".hb-panel:visible").count(), width
    assert page.locator(".hb-tap").count() == 8, width
    for tap in page.locator(".hb-tap").all():
        key = tap.get_attribute("aria-controls")
        tap.click()
        page.locator("#" + key).wait_for(state="visible")
        assert page.locator(".hb-panel:visible").count() == 1, (key, width)
        assert tap.get_attribute("aria-expanded") == "true", (key, width)
        for group in page.locator(f"#{key} .hb-set > summary").all():
            group.click()
        assert page.locator(f"#{key} .hb-set:not([open])").count() == 0, (key, width)
        assert page.evaluate("document.documentElement.scrollWidth") <= width + 1, (key, width)
        page.locator(f"#{key} .hb-close").click()
        page.locator("#" + key).wait_for(state="hidden")
    page.go_back()
    page.locator("#" + last).wait_for(state="visible")
    page.goto("about:blank")
    page.goto(url + "#home-questions", wait_until="domcontentloaded")
    page.locator("#home-questions a").first.wait_for(state="visible")
    assert page.locator(".hb-panel:visible").count() == 1, width
    assert page.locator("footer > :last-child").get_attribute("class") == "cw-disclaimer", width
    print(f"PASS {width}px homepage boxes ({last}): search first, each box, Back, a direct link and the disclaimer last")


def check_indexed_buyer_boxes(browser, url, width):
    routes = ("accessories/apple-20w-usb-c-adapter/", "accessories/xiaomi-power-bank-4i-20000-33w/",
              "tvs/tv-size-calculator/", "hi/")
    page = browser.new_page(viewport={"width": width, "height": 900}, java_script_enabled=False)
    try:
        for route in routes:
            page.goto(url + route, wait_until="domcontentloaded")
            nav = page.locator(".ib-jump a")
            assert nav.count() == 5, (route, width)
            for link in nav.all():
                target = link.get_attribute("href")
                assert page.locator(target).is_visible(), (route, target, width)
                # Return to the navigation after each actual anchor jump.
                # Scrolling the tile into view also tests that it remains reachable.
                link.scroll_into_view_if_needed()
                link.click()
                page.wait_for_url("**" + target)
                assert page.url.endswith(target), (route, target, width)
            assert page.locator(".ib-panel:visible").count() >= 4, (route, width)
            assert page.evaluate("document.documentElement.scrollWidth") <= width + 1, (route, width)
    finally:
        page.close()
    print(f"PASS {width}px, four indexed buyer pages: all five anchors and answer boxes visible without JS")


BOX_PAGES = ("tvs/42-inch/", "hi/tvs/55-inch/", "tvs/65-inch/", "tvs/43-inch/", "hi/tvs/32-inch/", "tvs/75-inch/", "answers/5g-mobile-under-25000/", "hi/answers/5g-mobile-under-30000/",
             "answers/gaming-phone-under-30000/", "hi/answers/phone-under-20k-camera-achha-but-battery-more-important/",
             "seo/phones-under-10000.html", "hi/guides/smartphone-buying-guide/")


def check_box_pages(page, url, width):
    """Guide pages: the answer first, closed boxes, one open at a time, Back and a direct link."""
    for route in BOX_PAGES:
        page.goto("about:blank")
        page.goto(url + route, wait_until="domcontentloaded")
        page.wait_for_selector(".bx-tap[aria-expanded=false]")
        assert page.locator(".bx-short").is_visible(), (route, width)
        assert not page.locator(".bx-panel:visible").count(), (route, width)
        assert page.locator("main h1:visible").count() == 1, (route, width)
        taps = page.locator(".bx-tap").all()
        assert len(taps) >= 4, (route, width)
        for tap in taps:
            key = tap.get_attribute("aria-controls")
            tap.click()
            page.locator("#" + key).wait_for(state="visible")
            assert page.locator(".bx-panel:visible").count() == 1, (route, key, width)
            assert tap.get_attribute("aria-expanded") == "true", (route, key, width)
            assert page.evaluate("document.documentElement.scrollWidth") <= width + 1, (route, key, width)
            # The menu bar stays on top of the page and must not cover the box heading.
            bar = page.locator(".cwg-bar").bounding_box()
            assert page.locator(f"#{key} .bx-head").bounding_box()["y"] >= bar["y"] + bar["height"] - 1, (route, key, width)
        page.locator(f"#{key} .bx-close").click()
        page.locator("#" + key).wait_for(state="hidden")
        page.go_back()
        page.locator("#" + key).wait_for(state="visible")
    page.goto("about:blank")
    page.goto(url + "answers/5g-mobile-under-30000/#answer-checks", wait_until="domcontentloaded")
    page.locator("#answer-checks").wait_for(state="visible")
    assert page.locator(".bx-panel:visible").count() == 1, width
    print(f"PASS {width}px guide pages in boxes: answer first, each box, Back and an old direct link")


def run(root: Path):
    root = root.resolve()
    if not (root / "index.html").is_file():
        raise FileNotFoundError(root / "index.html")

    budget_table = (root / "phones/under-15000/index.html").read_text(encoding="utf-8")
    poco_row = budget_table.split('id="buyer-poco-m7-pro-5g"', 1)[1].split("</tr>", 1)[0]
    poco_observation_date = re.search(r'<time datetime="(\d{4}-\d{2}-\d{2})">', poco_row)[1]

    inventory_coverage = {}
    newly_reviewed_refs = set()
    for filename in ("mobile_research_catalogue", "india_sales_eight_research",
                     "india_recent_manufacturer_research", "india_18_budget_phone_research"):
        data = json.loads((root / "data" / (filename + ".json")).read_text(encoding="utf-8"))
        newly_reviewed_refs.update(c["model_key"] for c in data.get("current_review_cards", []) if c.get("research_budget_reference"))
        for card in data["model_cards"] + data.get("current_review_cards", []):
            key = card["model_key"]
            inventory_coverage[key] = inventory_coverage.get(key, False) or bool(card["specifications"])
    # The homepage counts distinct phones, so it must agree with the cards on /phones/all/.
    listed = (root / "phones/all/index.html").read_text(encoding="utf-8").split('<article class="repo-phone"')[1:]
    expected_stats = [str(len(listed)), str(sum("Specifications are being checked" not in x for x in listed)), "20"]

    class SilentHandler(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *args):
            pass

    handler = functools.partial(SilentHandler, directory=str(root))
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    url = f"http://127.0.0.1:{server.server_port}/"
    results = []
    try:
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch(headless=True, args=["--no-sandbox"])
            try:
                if __package__:
                    from .tv_home_smoke import assert_pilot
                else:
                    from tv_home_smoke import assert_pilot
                assert_pilot(browser, url, root)
                static_home = browser.new_page(java_script_enabled=False, viewport={"width": 390, "height": 844})
                static_home.goto(url, wait_until="domcontentloaded", timeout=30000)
                assert static_home.locator(".hb-panel:visible").count() == 8
                static_home.get_by_text("New and coming soon", exact=True).click()
                assert static_home.locator("#mobileResearchNew").is_visible()
                recent_links = static_home.locator("#mobileResearchNewGrid h3 a")
                assert recent_links.count() == 6
                assert len(set(recent_links.evaluate_all("links => links.map(a => a.getAttribute('href'))"))) == 6
                assert static_home.locator('a[href="/phones/all/"]').count() > 0
                assert "India phone repository: all" not in static_home.content()
                for status in ("Loading recently added phones", "Loading verified mobile research",
                               "Loading phone catalogue", "Loading existing mobile research"):
                    assert status not in static_home.content(), status
                more_gaming_tvs = static_home.locator(".cw-pick-more-tvs")
                assert more_gaming_tvs.get_attribute("open") is None
                assert more_gaming_tvs.locator("article:visible").count() == 0
                more_gaming_tvs.locator(":scope > summary").click()
                assert more_gaming_tvs.locator("article:visible").count() > 0
                price_note = more_gaming_tvs.locator("article .cw-home-store-evidence").first
                price_note.locator(":scope > summary").click()
                assert price_note.get_attribute("open") is not None
                assert "Check price at store" in price_note.inner_text()
                # What no card can confirm (bank, exchange) is said once, above the cards.
                assert static_home.locator("main .cw-once", has_text="bank offer or exchange").count() == 1
                assert static_home.evaluate("document.documentElement.scrollWidth") <= 398
                static_home.close()

                offline_feeds = browser.new_page(viewport={"width": 390, "height": 844})
                offline_feeds.route("**/data/*research*.json*", lambda route: route.abort())
                offline_feeds.goto(url, wait_until="domcontentloaded", timeout=30000)
                open_phone_panels(offline_feeds)
                assert offline_feeds.locator("#mobileResearchNewGrid h3 a:visible").count() == 6
                assert offline_feeds.locator('#mobileResearchNew a[href="/phones/new-india-mobiles/"]').is_visible()
                offline_feeds.close()

                for width in (390, 768, 1440):
                    gallery = browser.new_page(viewport={"width": width, "height": 900}, java_script_enabled=False)
                    for route, expected in (("phones/samsung-galaxy-s25-ultra", 3),
                                            ("phones/realme-16x-5g", 1),
                                            ("hi/phones/realme-16x-5g", 1),
                                            ("phones/redmi-note-17-5g", 3)):
                        gallery.goto(url + route + "/#phone-photos")
                        images = gallery.locator("#phone-photos img")
                        assert images.count() == expected, (route, width)
                        assert images.evaluate_all("""imgs => imgs.every(img => {
                            const box = img.getBoundingClientRect();
                            return img.complete && img.naturalWidth > 0 && img.closest('a').href === img.src
                                && box.left >= 0 && box.right <= innerWidth && box.width >= 40
                                && ['contain', 'cover'].includes(getComputedStyle(img).objectFit);
                        })"""), (route, width)
                    gallery.goto(url + "phones/samsung-galaxy-a37-5g/#specifications")
                    assert gallery.locator("#specifications").is_visible(), width
                    assert gallery.locator(".a37-panel:visible").count() == 1
                    gallery.goto(url + "phones/samsung-galaxy-a37-5g/#a37-issues")
                    assert gallery.locator("#a37-issues").is_visible()
                    assert gallery.locator("#a37-issues details").count() == 5
                    assert gallery.locator(".a37-question").count() == 13
                    gallery.close()
                    page = browser.new_page(viewport={"width": width, "height": 900})
                    check_compact_phones(page, url, width)
                    check_tv_pages(page, url, width)
                    check_home_boxes(page, url, width)
                    check_home_boxes(page, url + "hi/", width, last="box-video", search=".cwh-find input")
                    check_indexed_buyer_boxes(browser, url, width)
                    check_box_pages(page, url, width)
                    visit = page.goto

                    def goto_with_open_panels(*args, visit=visit, page=page, **kwargs):
                        response = visit(*args, **kwargs)
                        open_phone_panels(page)
                        return response
                    page.goto = goto_with_open_panels
                    page_errors = []
                    page.on("pageerror", lambda error: page_errors.append(str(error)))
                    # Tracking, not the application, is excluded from deterministic QA.
                    page.route("https://www.googletagmanager.com/**", lambda route: route.abort())
                    pending_offers = []
                    page.route("**/api/recommend?*", lambda route: pending_offers.append(route))
                    page.goto(url, wait_until="domcontentloaded", timeout=30000)
                    # New visitors have a clear way to browse, compare and reach retailers.
                    assert page.locator("#howToShop").is_visible(), width
                    assert "Tap the phone photo" in page.locator("#howToShop").inner_text(), width
                    assert page.locator(".cw-primary-actions a").count() == 5, width
                    assert page.locator('.cw-primary-actions a[href="/phones/new-india-mobiles/"]').count() == 1, width
                    assert page.locator('.cw-primary-actions a[href="/seo/top-30-phone-research-india.html"]').count() == 1, width
                    primary_shortcuts = (10000, 15000, 20000, 25000, 30000)
                    assert page.locator(".mobile-budget-chips [data-mobile-query]").count() == 5, width
                    for cap in primary_shortcuts:
                        assert page.locator(
                            f'.mobile-budget-chips [data-mobile-query="mobile under {cap}"]'
                        ).is_visible(), (width, cap)
                    assert page.locator(".cw-budget-more").count() == 0, width
                    assert page.locator("#mobileResearchSearch").evaluate(
                        "(el) => !!(el.compareDocumentPosition(document.getElementById('researchCategories')) & Node.DOCUMENT_POSITION_FOLLOWING)"
                    ), width
                    page.wait_for_function("() => !!window.CouponWorldMobileResearch", timeout=15000)
                    # First-party chat must answer via the published local catalogues,
                    # without a paid AI API or changing the existing mobile search.
                    page.wait_for_function(
                        "() => !!window.CouponWorldAssistant && !!window.CouponWorldAssistantCore && !!window.CouponWorldQueryParser",
                        timeout=15000,
                    )
                    assistant_form = page.locator("#cwAssistantForm")
                    assert not assistant_form.is_visible(), width
                    page.locator("#cwAssistant > summary").click()
                    assert assistant_form.is_visible(), width
                    page.locator("#cwAssistantInput").fill("55 inch Xiaomi TV")
                    page.locator('#cwAssistantForm button[type="submit"]').click()
                    page.wait_for_function(
                        "() => document.querySelector('#cwAssistantMessages').innerText.includes('Xiaomi')",
                        timeout=12000,
                    )
                    page.locator("#cwAssistantMessages .cw-assistant-bot").last.locator('a[href^="https://"]').first.wait_for(timeout=12000)
                    affiliate = page.locator("#cwAssistantMessages .cw-assistant-bot").last.locator('a[href*="amazon.in"]').first
                    affiliate.wait_for(timeout=12000)
                    assert "tag=guru07cc-21" in affiliate.get_attribute("href"), width
                    assert "sponsored" in affiliate.get_attribute("rel"), width
                    label = affiliate.inner_text().lower()
                    assert "matched model listing" in label or "search amazon" in label, (width, label)
                    if "search amazon" in label:
                        assert "not an exact listing" in label, (width, label)
                    assert "research" in page.locator("#cwAssistantMessages .cw-assistant-bot").last.inner_text().lower(), width
                    assert page.evaluate("document.documentElement.scrollWidth") <= width + 8, width
                    # Wait for the real fetch->catalogue->browser filtering chain.
                    page.wait_for_function(
                        "() => window.CouponWorldMobileResearch.search('phone under 30000').length > 0",
                        timeout=20000,
                    )
                    # Top 3 must never invent 3 winners, exceed the correct
                    # ₹5k band or include price-unknown phones among ranked picks.
                    for cap in (10000, 15000, 20000, 25000, 30000):
                        top3 = page.evaluate("""cap => {
                            const t0=performance.now();
                            const matches=window.CouponWorldMobileResearch.search('top 3 mobile under '+cap);
                            const elapsed=performance.now()-t0;
                            const tier=document.querySelector('#mobileResearchResults .research-verified-top3');
                            const picks=[...document.querySelectorAll('#mobileResearchResults .research-top3-result')];
                            return {
                                elapsed, count:picks.length, matched:matches.length,
                                text:tier?.innerText||'',
                                prices:matches.map(x=>x.card.research_budget_reference?.reference_price_inr),
                                keys:matches.map(x=>x.card.model_key)
                            };
                        }""", cap)
                        assert top3['count'] <= 3, (width, cap, top3)
                        assert top3['elapsed'] < 1000, (width, cap, top3['elapsed'])
                        assert 'Research-Verified' in top3['text'], (width, cap)
                        assert 'current price' in top3['text'].lower() or 'current stock' in top3['text'].lower(), (width, cap)
                        print('TOP3_BUDGET_AUDIT', width, cap, json.dumps({
                            'ranked':top3['count'], 'strict_matches':top3['matched'],
                            'local_js_ms':round(top3['elapsed'],1)
                        }), flush=True)

                    # Select the complete, India-sourced shortlist in one action.
                    page.evaluate("window.CouponWorldMobileResearch.search('top 3 mobile under 20000')")
                    assert page.locator(".research-top3-result").count() == 3, width
                    page.locator("[data-research-compare-picks]").click()
                    assert "3/3" in page.locator("#mobileResearchCompare").inner_text(), width
                    page.locator("[data-compare-differences]").check()
                    assert page.locator("#mobileResearchCompare tr[hidden]").count() >= 1, width
                    page.locator("[data-compare-differences]").uncheck()
                    assert page.locator("#mobileResearchCompare tr[hidden]").count() == 0, width
                    page.locator("[data-research-compare-clear]").click()

                    # Corrupted saved evidence must not qualify in Top 3 or
                    # ordinary budget filters; restore the record each time.
                    gated = page.evaluate("""() => {
                        const query='phone under 15000';
                        const before=window.CouponWorldMobileResearch.search(query);
                        if(!before.length)return {error:'no dated references'};
                        const item=before[0].card, ref=item.research_budget_reference;
                        const original={...ref};
                        const tests=[
                            ['missing date',{checked_at:''}],
                            ['expired evidence',{checked_at:'not-a-date'}],
                            ['ranking weight',{ranking_weight:0.5}],
                            ['sold out',{stock_indication:'OUT_OF_STOCK'}],
                            ['no offer distinction',{live_offer:true}],
                            ['string price',{reference_price_inr:'12999'}]
                        ];
                        const result=[];
                        try {
                            for(const [name,patch] of tests){
                                Object.keys(ref).forEach(k=>delete ref[k]);
                                Object.assign(ref,original,patch);
                                const ranked=window.CouponWorldMobileResearch.search('top 3 '+query);
                                const budget=window.CouponWorldMobileResearch.search(query);
                                result.push({name,excluded:!budget.some(x=>x.card.model_key===item.model_key),
                                    excludedFromTop3:!ranked.some(x=>x.card.model_key===item.model_key)});
                            }
                        } finally {
                            Object.keys(ref).forEach(k=>delete ref[k]);
                            Object.assign(ref,original);
                        }
                        return {result};
                    }""")
                    assert 'error' not in gated, (width, gated)
                    assert all(row['excluded'] and row['excludedFromTop3'] for row in gated['result']), (width, gated)
                    # Market additions are searchable alongside the core models.
                    page.wait_for_function(
                        "() => window.CouponWorldMobileResearch.search('OPPO A6x 5G').some("
                        "item => item.card.model_key === 'oppo|a6x 5g' && item.card.market_intake === true)",
                        timeout=20000,
                    )
                    a6 = page.locator("#mobileResearchResults [data-mobile-model-card='oppo|a6x 5g']")
                    assert a6.count() == 1, width
                    assert "Current price not verified" in a6.inner_text(), width
                    assert a6.locator(".cw-compact-store").get_attribute("open") is None
                    a6.locator(".cw-compact-store summary").click()
                    assert a6.locator('a[aria-label="Search Amazon"]').count() == 1, width
                    assert a6.locator('a[aria-label="Search Flipkart"]').count() == 1, width
                    assert "Search Croma" in a6.inner_text(), width
                    assert page.evaluate(
                        "() => window.CouponWorldMobileResearch.search('Samsung Galaxy A07 5G').some("
                        "item => item.card.model_key === 'samsung|galaxy a07 5g' && item.card.market_intake === true)"
                    ), width
                    # Verify all 26 research additions actually appear after fetch.
                    page.wait_for_function(
                        "() => !!document.querySelector('#mobileResearchNew') && "
                        "!document.querySelector('#mobileResearchNew').hidden && "
                        "document.querySelector('#mobileResearchNewCount').textContent.includes('26 recently added phones')",
                        timeout=20000,
                    )
                    assert page.locator("#mobileResearchNewGrid [data-mobile-model-card]").count() == 6, width
                    assert page.locator(".hero-stats strong").all_text_contents() == expected_stats, width
                    page.wait_for_function(
                        "() => window.CouponWorldMobileResearch.search('POCO X6 Neo 5G').some("
                        "x => x.card.model_key === 'poco|x6 neo 5g' && x.card.source_audit_overlay === true)",
                        timeout=20000,
                    )
                    assert page.evaluate(
                        "() => window.CouponWorldMobileResearch.search('Samsung Galaxy M36 5G').filter("
                        "x => x.card.model_key === 'samsung|galaxy m36 5g').length === 1"
                    ), width
                    assert page.locator("#mobileResearchNewGrid a.research-model-name-link").count() == 6, width
                    assert "26 recently added phones" in page.locator("#mobileResearchNewCount").inner_text(), width
                    if width == 390:
                        for name, key, slug in (
                            ("Infinix Smart 20 4G", "infinix|smart 20 4g", "infinix-smart-20-4g"),
                            ("Lava Bold N2 5G", "lava|bold n2 5g", "lava-bold-n2-5g"),
                            ("Lava Shark 2 5G", "lava|shark 2 5g", "lava-shark-2-5g"),
                            ("Karbonn Rebel 4G", "karbonn|rebel", "karbonn-rebel-4g"),
                            ("POCO C85 5G", "poco|c85 5g", "poco-c85-5g"),
                        ):
                            page.evaluate("(name) => { window.CouponWorldMobileResearch.submit(name); }", name)
                            card = page.locator('#mobileResearchResults [data-mobile-model-card="' + key + '"]')
                            assert card.count() == 1, name
                            assert card.locator('h3 a').get_attribute('href') == "/phones/under-15000/" + slug + "/", name
                            page.evaluate("(name) => { window.CouponWorldMobileResearch.submit('top 3 ' + name + ' under 15000'); }", name)
                            if key not in newly_reviewed_refs:
                                assert page.locator("#mobileResearchResults .research-top3-result").count() == 0, name
                    recent_preview = page.locator("#mobileResearchNewGrid")
                    assert recent_preview.locator("article.cw-home-recent-brief").count() == 6, width
                    assert recent_preview.locator("button, img:not(.cw-front-photo img)").count() == 0, width
                    assert page.locator('#mobileResearchNew a[href="/phones/new-india-mobiles/"]').count() == 1, width
                    assert page.locator('#indiaPhoneSources').count() == 0, width
                    assert "store prices dated where verified" in page.locator("#mobileResearchNew").inner_text().lower(), width
                    recent_card = recent_preview.locator('article[data-mobile-model-card="realme|16 5g"]')
                    assert recent_card.locator(".cw-front-photo img").get_attribute("src") == "/assets/phone-photos/realme-16-5g.webp", width
                    assert "₹34,499" in recent_card.locator(".cw-front-store-list").inner_text(), width
                    assert recent_card.locator(".cw-home-store-evidence").get_attribute("open") is None, width
                    assert recent_card.locator(".cw-front-amount").first.evaluate("(el) => Number.parseFloat(getComputedStyle(el).fontSize)") >= 17, width
                    assert page.evaluate(
                        "() => window.CouponWorldMobileResearch.search('Samsung Galaxy F70 5G').some("
                        "item => item.card.model_key === 'samsung|galaxy f70 5g' && item.card.market_intake === true)"
                    ), width
                    page.evaluate("window.CouponWorldMobileResearch.search('phone under 30000')")
                    assert page.locator("#mobileResearchResults [data-mobile-model-card]").count() > 0, width
                    assert page.locator("#mobileResearchResults").is_visible(), width
                    research_text = page.locator("#mobileResearchResults").text_content() or ""
                    visible_text = page.locator("#mobileResearchResults").inner_text()
                    print("RESEARCH-DIAGNOSTIC", width, "DOM:", repr(research_text[:180]), "visible:", repr(visible_text[:180]), flush=True)
                    assert "Research only" in research_text, width
                    assert page.locator("#browse").is_hidden(), width
                    assert page.locator("#hot-deals").is_hidden(), width
                    assert "Browse Hot Deals" not in page.content(), width

                    # Hold the offer request while proving local results render.
                    page.locator("#heroSearch").fill("phone under 25000")
                    with page.expect_request("**/api/recommend?*"):
                        research_visible_ms = page.evaluate("""() => new Promise(resolve => {
                            const started = performance.now();
                            document.getElementById("heroSearchButton").click();
                            requestAnimationFrame(() => requestAnimationFrame(
                                () => resolve(performance.now() - started)
                            ));
                        })""")
                    print(f"Search click to next painted frame at {width}px: {research_visible_ms:.1f} ms", flush=True)
                    assert research_visible_ms < 300, (width, research_visible_ms)
                    # The immediate research answer stays ahead of the full
                    # saved catalogue while the separate stock check is held.
                    assert page.locator("#mobileResearchResults .research-verified-top3").is_visible(), width
                    assert page.locator("#mobileResearchResults .research-position").first.is_visible(), width
                    more_budget = page.locator("#mobileResearchResults .research-more-budget")
                    assert more_budget.count() == 1 and more_budget.get_attribute("open") is None, width
                    more_budget.locator(":scope > summary").click()
                    assert page.locator("#mobileResearchResults .research-budget-evidenced").is_visible(), width
                    assert page.locator("#mobileResearchResults .research-budget-unpriced").is_visible(), width
                    assert page.locator("#mobileResearchResults .research-budget-primary-grid [data-mobile-model-card]").count() > 0, width
                    assert page.locator("#mobileResearchResults .research-budget-related-item").count() > 0, width
                    assert "price not verified" in page.locator("#mobileResearchResults .research-budget-unpriced").inner_text().lower(), width
                    assert not page.locator("#mobileResearchResults .research-budget-unpriced .purchase-cta").count(), width
                    assert page.locator("#mobileResearchResults [data-mobile-model-card]").count() > 0, width
                    assert page.locator("#aiRecommendation").is_hidden(), width
                    pending_offers.pop().fulfill(status=503, headers={"Access-Control-Allow-Origin": "*"})
                    assert page.locator("#mobileResearchResults [data-mobile-model-card]").first.is_visible(), width
                    assert page.locator("#aiRecommendation").is_hidden(), width
                    page.unroute("**/api/recommend?*")
                    # Reproduce the screenshot: a failed live check must keep the
                    # same research picks visible, with no unverified purchase CTA.
                    page.route("**/api/recommend?*", lambda route: route.fulfill(
                        json={"recommendations": [{"title":"Research-only API fixture"}],
                              "result_status": "PARTIAL", "response_reason":"NO_CURRENT_VERIFIED_OFFER",
                              "market_data_status":"CURRENT_OFFERS_UNAVAILABLE"},
                        headers={"Access-Control-Allow-Origin": "*"},
                    ))
                    pick = page.evaluate("window.CouponWorldMobileResearch.budgetPicks('phone under 25000')[0]")
                    stamp = datetime.now(timezone.utc).isoformat()
                    matched = {"variant": f"{pick['ram']}GB RAM / {pick['storage']}GB · Black",
                               "retailer":"flipkart", "pincode":"110001", "conditional_price": False,
                               "currency":"INR", "availability":"in_stock", "price":pick["price"],
                               "observed_at":stamp}
                    page.route("**/data/india_daily_price_watch_snapshot.json", lambda route: route.fulfill(
                        json={"stores": {pick["model_key"]: {"Flipkart": {
                            "checked_at":stamp, "last_attempt":"checked", "pincode":"110001",
                            "offers":[dict(matched, price=1), dict(matched, conditional_price=True),
                                      dict(matched, variant="99GB RAM / 999GB · Black"), matched]
                        }}}},
                    ))
                    page.locator("[data-research-verified-recommend]").click()
                    live_check = page.locator("#aiRecommendation")
                    live_check.get_by_text("No verified live offer for this search").wait_for()
                    assert live_check.get_by_text(pick["name"], exact=True).is_visible(), width
                    live_check.get_by_text("Price Watch: Flipkart observed", exact=False).wait_for()
                    assert live_check.locator("[data-saved-pick] small").count() == 1, width
                    assert not live_check.locator(".shop-button").count(), width
                    assert "Research-only API fixture" not in live_check.inner_text(), width
                    assert "CURRENT_OFFERS_UNAVAILABLE" not in live_check.inner_text(), width
                    page.unroute("**/data/india_daily_price_watch_snapshot.json")
                    page.unroute("**/api/recommend?*")
                    page.route("**/api/recommend?*", lambda route: route.fulfill(
                        json={"recommendations": [
                            {"title": "Unverified fixture", "current_offer_verified": False},
                            {"title": "Verified offer fixture", "current_offer_verified": True,
                             "purchase_cta_eligible": True, "retailer_offers": [{
                                 "retailer": "flipkart", "price": 14999, "availability": "in_stock",
                                 "product_url": "https://www.flipkart.com/test/p/itmfixture",
                                 "cta_eligibility": {"eligible": True},
                             }]},
                        ]},
                        headers={"Access-Control-Allow-Origin": "*"},
                    ))
                    page.locator("#heroSearchButton").click()
                    page.locator("#aiRecommendation").wait_for(state="visible", timeout=10000)
                    assert "Verified offer fixture" in page.locator("#aiRecommendation").inner_text(), width
                    assert "Unverified fixture" not in page.locator("#aiRecommendation").inner_text(), width
                    assert page.locator("#mobileResearchResults [data-mobile-model-card]").first.is_visible(), width
                    page.locator("#researchClearSearch").click()
                    assert page.locator("#aiRecommendation").is_hidden(), width
                    page.unroute("**/api/recommend?*")
                    page.route("**/api/recommend?*", lambda route: route.fulfill(
                        json={"recommendations": []}, headers={"Access-Control-Allow-Origin": "*"}
                    ))
                    # Regression: exact-model, brand exclusion and memory hard
                    # constraints are also preserved for price-unverified leads.
                    elapsed_ms = page.evaluate("""() => {
                      const started = performance.now();
                      window.CouponWorldMobileResearch.search('Samsung Galaxy F70 5G under 25000');
                      return performance.now() - started;
                    }""")
                    assert elapsed_ms < 1000, (width, elapsed_ms)
                    related_text = page.locator("#mobileResearchResults .research-budget-unpriced").inner_text()
                    assert "galaxy f70 5g" in related_text.lower(), (width, related_text[:400])
                    assert "Price not verified" in related_text, width
                    assert not page.locator("#mobileResearchResults .research-budget-primary-grid [data-mobile-model-card]").count(), (
                        width,
                        page.locator("#mobileResearchResults .research-budget-primary-grid [data-mobile-model-card]").evaluate_all(
                            "(nodes) => nodes.map(n => ({ key: n.dataset.mobileModelCard, text: n.innerText.slice(0,120) }))"
                        )
                    )
                    page.evaluate("window.CouponWorldMobileResearch.search('Samsung Galaxy F70 5G 8GB RAM under 30000')")
                    assert not page.locator("#mobileResearchResults .research-budget-related-item").count(), width
                    page.evaluate("window.CouponWorldMobileResearch.search('phone under 30000 exclude Samsung')")
                    assert not any("Samsung" in name for name in page.locator(
                        "#mobileResearchResults .research-budget-related-item>strong"
                    ).all_inner_texts()), width
                    page.evaluate("window.CouponWorldMobileResearch.search('phone under 30000')")

                    # Ordinary under-budget searches now default to strict previous-₹5k windows.
                    nearby = page.evaluate("""() => window.CouponWorldMobileResearch.search('phone under 30000 nearby band').map(x => x.card.research_budget_reference.reference_price_inr)""")
                    assert nearby and all(25000 <= price < 30000 for price in nearby), width
                    # Full-budget is an explicit opt-in exception, not the default.
                    details = page.locator("details.research-guided-search")
                    details.locator("summary").click()
                    page.locator("#researchGuidedBudget").select_option("30000")
                    page.locator("#researchGuidedScope").select_option("all")
                    page.locator("#researchGuidedApply").click()
                    assert "full budget" in page.locator("#mobileResearchQuery").input_value(), width
                    expanded = page.evaluate("""() => window.CouponWorldMobileResearch.search('phone under 30000 full budget').map(x => x.card.research_budget_reference.reference_price_inr)""")
                    assert len(expanded) > len(nearby), width
                    assert all(0 < price < 30000 for price in expanded), width
                    assert any(price < 25000 for price in expanded), width
                    ordinary = page.evaluate("() => window.CouponWorldMobileResearch.search('phone under 30000').map(x => x.card.model_key)")
                    full = page.evaluate("() => window.CouponWorldMobileResearch.search('phone under 30000 full budget').map(x => x.card.model_key)")
                    assert ordinary == page.evaluate("() => window.CouponWorldMobileResearch.search('phone under 30000 nearby band').map(x => x.card.model_key)"), width
                    assert ordinary != full, width

                    # Exercise all 40 five-thousand-rupee public budget filters using the generated catalogue.
                    # These are dated references, not live retailer prices or buy claims.
                    # Stub unrelated backend recommendations while testing chip click handlers.
                    page.route("**/api/recommend?*", lambda route: route.fulfill(
                        status=503, headers={"Access-Control-Allow-Origin": "*"}))
                    budget_audit = []
                    previous_keys = set()
                    for limit in range(5000, 200001, 5000):
                        # Every band stays searchable. The selector lists five narrow
                        # bands and five wider tiers above ₹30,000.
                        button = page.locator(
                            f'.mobile-budget-chips [data-mobile-query="mobile under {limit}"]'
                        )
                        if limit in primary_shortcuts:
                            assert button.count() == 1, (width, limit)
                            button.evaluate("(el) => el.click()")
                            expected_query = f"mobile under {limit}"
                        else:
                            assert button.count() == 0, (width, limit)
                            page.evaluate("(limit) => window.CouponWorldMobileResearch.search('phone under ' + limit + ' nearby band')", limit)
                            expected_query = None
                        if expected_query:
                            assert page.locator("#heroSearch").input_value() == expected_query, (width, limit)
                        if limit in primary_shortcuts:
                            # Quick buttons intentionally target local Research Top 3.
                            assert page.locator("#mobileResearchResults .research-verified-top3").count() == 1, (width, limit)
                            assert "research picks" in page.locator("#mobileResearchSearchStatus").inner_text(), (width, limit)
                            # The 40-band audit below exercises the ordinary two-lane budget query.
                            page.evaluate("(limit) => window.CouponWorldMobileResearch.search('phone under ' + limit)", limit)
                        assert "dated budget-reference matches" in page.locator("#mobileResearchSearchStatus").inner_text(), (width, limit)
                        measure = page.evaluate("""limit => {
                          const matches = window.CouponWorldMobileResearch.search('phone under ' + limit);
                          const prices = matches.map(item => Number(item.card.research_budget_reference.reference_price_inr));
                          const names = matches.map(item => [item.card.brand, item.card.model].join(' '));
                          const keys = matches.map(item => item.card.model_key);
                          const heading = document.querySelector('#mobileResearchResults .research-budget-evidenced h3')?.textContent || '';
                          const status = document.getElementById('mobileResearchSearchStatus')?.textContent || '';
                          const related = document.querySelectorAll('#mobileResearchResults .research-budget-related-item').length;
                          const rendered = document.querySelectorAll('#mobileResearchResults .research-budget-primary-grid [data-mobile-model-card]').length;
                          return {
                            limit, count: matches.length, min_reference: prices.length ? Math.min(...prices) : null,
                            max_reference: prices.length ? Math.max(...prices) : null,
                            invalid_references: prices.filter(price => !(price >= limit - 5000 && price < limit)).length,
                            keys, sample_names: names.slice(0, 5), related_unverified_preview: related,
                            rendered_cards_initial: rendered, heading, status
                          };
                        }""", limit)
                        assert measure["invalid_references"] == 0, (width, limit, measure)
                        assert len(measure["keys"]) == len(set(measure["keys"])), (width, limit, measure)
                        assert previous_keys.isdisjoint(set(measure["keys"])), (width, limit, "overlapping adjacent ₹5k budgets")
                        assert str(measure["count"]) in measure["heading"], (width, limit, measure["heading"])
                        assert "below ₹" in measure["status"], (width, limit, measure["status"])
                        assert measure["rendered_cards_initial"] <= measure["count"], (width, limit)
                        previous_keys = set(measure["keys"])
                        del measure["keys"]
                        budget_audit.append(measure)
                        print("BUDGET_FILTER_AUDIT", width, json.dumps(measure, ensure_ascii=False), flush=True)
                    # Select each guided range and actually click the Apply action.
                    ranges = page.locator("#researchGuidedBudget option").evaluate_all("els => els.map(e => e.value).filter(Boolean)")
                    assert len(ranges) == 10, (width, ranges)
                    edge = 5000
                    for value in ranges:
                        low, high = map(int, value.split("-")) if "-" in value else (int(value) - 5000, int(value))
                        assert low == edge, (width, value, "gap or overlap between ranges")
                        edge = high
                        page.locator("#researchGuidedBudget").select_option(value)
                        page.locator("#researchGuidedScope").select_option("band")
                        page.locator("#researchGuidedApply").evaluate("(el) => el.click()")
                        expected_count = sum(a["count"] for a in budget_audit if low < a["limit"] <= high)
                        assert page.locator("#mobileResearchSearchStatus").inner_text().startswith(
                            f"{expected_count} dated budget-reference matches"
                        ), (width, value, expected_count, page.locator("#mobileResearchSearchStatus").inner_text())
                    assert edge == 200000, (width, edge)
                    page.locator("#researchGuidedBudget").select_option("30000-40000")
                    page.locator("#researchGuidedScope").select_option("all")
                    page.locator("#researchGuidedApply").evaluate("(el) => el.click()")
                    assert "under 40000 full budget" in page.locator("#heroSearch").input_value(), width
                    page.unroute("**/api/recommend?*")
                    page.evaluate("window.CouponWorldMobileResearch.search('phone under 30000')")
                    # Identity-only research is never mistaken for a valid budget match.
                    page.evaluate("window.CouponWorldMobileResearch.search('Infinix 5G mobile 10k ke andar')")
                    identity_text = page.locator("#mobileResearchResults .research-identity-only").inner_text().lower()
                    assert "verification pending" in identity_text, (width, identity_text[:300])
                    assert "not budget-qualified" in identity_text, width
                    assert not page.locator("#mobileResearchResults .research-identity-only .purchase-cta").count(), width
                    page.evaluate("window.CouponWorldMobileResearch.search('exact model Smart 8 HD phone under 25000')")
                    # The exact identity may already qualify for the source-linked
                    # unpriced lane, in which case it must NOT repeat in identity-only.
                    related_names = page.locator(
                        "#mobileResearchResults .research-budget-unpriced .research-budget-related-item strong, "
                        "#mobileResearchResults .research-identity-only .research-budget-related-item strong"
                    ).all_inner_texts()
                    assert any("Smart 8 HD" in name for name in related_names), (width, related_names)
                    assert all("GT 30 Pro" not in name for name in related_names), (width, related_names)
                    assert sum("Smart 8 HD" in name for name in related_names) == 1, (width, related_names)
                    page.evaluate("window.CouponWorldMobileResearch.search('Samsung nahi chahiye phone under 8000')")
                    assert "Samsung" not in page.locator("#mobileResearchResults .research-identity-only").inner_text(), width
                    page.evaluate("window.CouponWorldMobileResearch.search('exact model Unknown Phantom 888 phone under 25000')")
                    assert not page.locator("#mobileResearchResults .research-identity-only").count(), width
                    # Exact brand exclusion must survive mixed-language searches.
                    excluded = page.evaluate("""() => window.CouponWorldMobileResearch.search(
                        'phone under 30000 exclude samsung'
                    ).map(item => String(item.card.brand).toLowerCase())""")
                    assert all(brand != 'samsung' for brand in excluded), (width, excluded)
                    # No invented recommendation when a nonsensical exact variant is requested.
                    impossible = page.evaluate("""() => window.CouponWorldMobileResearch.search(
                        'Galaxy A36 99GB RAM 9999GB storage'
                    ).length""")
                    assert impossible == 0, (width, impossible)
                    # Research results must disclose their nature rather than claim a tested winner.
                    page.evaluate("window.CouponWorldMobileResearch.search('best camera phone under 30000')")
                    response_text = page.locator("#mobileResearchResults").inner_text().lower()
                    assert "research coverage" in response_text, (width, response_text[:400])
                    assert "performance-based recommendation" in response_text, width

                    # Priority answers are evidence-limited, not synthetic benchmark rankings.
                    priority_cautions = {
                        "camera": "megapixels alone do not establish photo quality",
                        "battery": "capacity is not measured battery life",
                        "gaming": "chipset names alone do not establish sustained fps",
                        "software": "an update promise is not the remaining support period",
                        "reliability": "an ip rating does not establish drop resistance",
                    }
                    for priority, caution in priority_cautions.items():
                        count = page.evaluate("""priority => window.CouponWorldMobileResearch.search(
                            'best ' + priority + ' phone under 30000'
                        ).length""", priority)
                        assert count > 0, (width, priority, 'no research results')
                        # Priority context and sources remain available in native details.
                        for evidence in page.locator("#mobileResearchResults .cw-compact-evidence").all():
                            evidence.evaluate("el => { el.open = true; }")
                        priority_text = page.locator("#mobileResearchResults").inner_text().lower()
                        assert caution in priority_text, (width, priority, priority_text[:500])
                        assert "research coverage" in priority_text, (width, priority)
                        assert "check eligible recommendations" in priority_text, (width, priority)
                        assert "decision evidence checklist" in priority_text, (width, priority)
                        assert "source linked" in priority_text or "not source-confirmed" in priority_text, (width, priority)
                        assert "not a measured performance verdict" in priority_text, (width, priority)


                    page.evaluate("window.CouponWorldMobileResearch.search('Galaxy A36 8GB 256GB')")
                    names = page.locator("#mobileResearchResults [data-mobile-model-card]")
                    assert names.count() == 1, f"{width}: exact-variant result count {names.count()}"
                    assert "8GB RAM" in names.first.inner_text(), width
                    assert "256GB storage" in names.first.inner_text(), width
                    assert names.first.locator(".cw-compact-facts > div").count() <= 4
                    shop = names.first.locator(".cw-compact-store")
                    assert shop.is_visible() and shop.get_attribute("open") is None
                    shop.locator("summary").click()
                    assert "Flipkart" in shop.inner_text()
                    shop.locator("summary").click()
                    photo = names.first.locator("figure.research-phone-photo")
                    assert photo.locator("img").get_attribute("src") == "/assets/phone-photos/samsung-galaxy-a36-5g.jpg", width
                    assert photo.locator("figcaption a").count() == 2, width
                    assert page.request.get(url + "assets/phone-photos/samsung-galaxy-a36-5g.jpg").ok, width
                    # Existing product image opens the same-page model details,
                    # exposes all three retailer choices, and toggles closed.
                    trigger = photo.locator("button.research-photo-open")
                    assert trigger.count() == 1, width
                    assert "Galaxy A36" in trigger.get_attribute("aria-label"), width
                    assert trigger.get_attribute("aria-expanded") == "false", width
                    assert "Tap photo to see retailer choices" in photo.locator("figcaption").inner_text(), width
                    trigger.click()
                    panel = photo.locator(".research-photo-retailer-panel")
                    assert panel.is_visible(), width
                    retailer_choices = panel.locator(".retailer-search-links")
                    assert "View saved price & stock checks" in panel.inner_text(), width
                    for retailer in ("Flipkart", "Amazon", "Croma"):
                        assert retailer in retailer_choices.inner_text(), (width, retailer)
                    assert "Search Croma for this model" in retailer_choices.inner_text(), width
                    assert panel.locator(".shop-button,.purchase-cta").count() == 0, width
                    assert trigger.get_attribute("aria-expanded") == "true", width
                    assert page.url == url, width
                    panel.locator("[data-research-detail]").click()
                    detail = page.locator("#mobileResearchDetail")
                    assert detail.is_visible(), width
                    assert page.locator("#mobileResearchDetailContent details.mobile-research-model-details").get_attribute("open") is not None, width
                    assert page.url.startswith(url + "#mobileResearchDetail/"), width
                    trigger.click()
                    assert panel.count() == 0, width
                    assert trigger.get_attribute("aria-expanded") == "false", width
                    variants = page.evaluate("""() => window.CouponWorldMobileResearch.search(
                        'OnePlus 13 24GB RAM 1TB storage'
                    ).map(item => item.card.model_key)""")
                    assert variants == ["oneplus|13"], (width, variants)

                    page.evaluate("window.CouponWorldMobileResearch.search('Galaxy A36 vs Galaxy A56')")
                    assert page.locator("#mobileResearchCompare table").count() == 1, width
                    assert "no performance winner" in page.locator("#mobileResearchCompare").inner_text().lower(), width
                    saved = page.evaluate("() => JSON.parse(localStorage.getItem('cw-saved-phone-shortlist-v1'))")
                    assert len(saved) == 2, (width, saved)
                    assert page.locator("#researchSavedShortlist").is_visible(), width
                    # Reload the same origin to verify persistent selection
                    # even when all document/JS state is reconstructed.
                    page.reload(wait_until="domcontentloaded", timeout=30000)
                    page.locator("#researchSavedShortlist").wait_for(state="visible", timeout=20000)
                    assert page.locator("#mobileResearchCompare table").count() == 1, width
                    assert "2/3" in page.locator("#researchSavedShortlist").inner_text(), width
                    page.locator("[data-research-compare-clear]").click()
                    assert page.evaluate("() => localStorage.getItem('cw-saved-phone-shortlist-v1')") is None, width
                    assert page.locator("#researchSavedShortlist").is_hidden(), width

                    page.evaluate(
                        """() => {
                          window.__handedOff = null;
                          window.CouponWorldShoppingRecommend = q => { window.__handedOff = q; };
                          window.CouponWorldMobileResearch.search('camera phone under 30000 exclude Samsung');
                        }"""
                    )
                    bridge = page.locator("[data-research-verified-recommend]")
                    assert bridge.is_visible(), width
                    bridge.click()
                    handed_off = page.evaluate("window.__handedOff")
                    assert handed_off == "camera phone under 30000 exclude Samsung", (width, handed_off)

                    # Front-end research does not turn historical budgets into purchase CTAs.
                    assert page.locator("#mobileResearchResults .shop-button").count() == 0, width
                    # The evidence-rich pages must also work without submitting
                    # any JavaScript search or relying on generated hidden data.
                    page.goto(url + "phones/samsung-galaxy-a56-5g/", wait_until="domcontentloaded", timeout=30000)
                    assert page.locator("#variant-12-256").get_by_text("Manufacturer India source").is_visible(), width
                    assert page.locator("figcaption").get_by_text("CC BY-SA 4.0").is_visible(), width
                    assert "Galaxy A56 5G" in page.locator("h1").inner_text(), width
                    assert page.locator(".cw-spec-sheet .spec-rows li").count() >= 8, width
                    assert page.locator('.cw-spec-sheet a.spec-source-mark[title="Manufacturer source"]').count() >= 8, width
                    assert page.locator('link[rel="canonical"]').get_attribute("href") == (
                        "https://coupon-world.in/phones/samsung-galaxy-a56-5g/"
                    ), width
                    assert not page.locator(".shop-button").count(), width
                    document_width = page.evaluate("document.documentElement.scrollWidth")
                    assert document_width <= width + 8, (
                        f"Phone research page overflows {width}px viewport: {document_width}"
                    )
                    # Reproduce the iPhone 17 / 17 Pro chooser journey, not just initial markup.
                    page.goto(url + "phones/apple-iphone-17/#iphone-compare", wait_until="domcontentloaded", timeout=30000)
                    compare = page.locator("#iphone-compare")
                    chooser = compare.locator(".iphone-compare-wrap")
                    output = compare.locator("#iphone-compare-side-by-side")
                    base_choice = compare.locator('[data-iphone-compare="Apple iPhone 17"]')
                    pro_choice = compare.locator('[data-iphone-compare="Apple iPhone 17 Pro"]')
                    assert not output.is_visible(), width
                    if width <= 700:
                        assert chooser.evaluate("(el) => el.scrollWidth <= el.clientWidth + 1"), width
                    base_choice.click()
                    assert not output.is_visible(), width
                    pro_choice.press("Enter")
                    assert output.is_visible(), width
                    assert output.locator("thead th").all_inner_texts() == [
                        "Specification", "Apple iPhone 17", "Apple iPhone 17 Pro"
                    ], width
                    assert output.locator("tbody tr").count() >= 8, width
                    assert "A19 Pro" in output.locator("tbody").inner_text(), width
                    if width <= 700:
                        assert output.locator(".iphone-compare-side-wrap").evaluate(
                            "(el) => el.scrollWidth <= el.clientWidth + 1"
                        ), width
                    pro_choice.click()
                    assert not output.is_visible(), width
                    # The 42-inch shelf opening and desk support are different tests.
                    page.goto(url + "hi/tvs/42-inch/#tv-42-desk", wait_until="domcontentloaded", timeout=30000)
                    desk = page.locator("#tv-42-desk")
                    assert desk.is_visible(), width
                    form = desk.locator("#tv42-form")
                    result = desk.locator("#tv42-result")
                    form.locator("button").press("Enter")
                    assert "6.8 सेमी" in result.inner_text() and "7.1 सेमी कम" in result.inner_text(), width
                    form.locator("#tv42-slot").fill("")
                    form.locator("#tv42-depth").fill("20")
                    assert not result.inner_text(), width
                    form.locator("button").press("Enter")
                    assert "बंद जगह नहीं जाँची" in result.inner_text() and "3 सेमी कम" in result.inner_text(), width
                    assert page.evaluate("document.documentElement.scrollWidth") <= width + 8, width
                    # New editorial formats also work at both mobile and desktop widths.
                    for guide_route, marker in (
                        ("phones/new-india-mobiles/oppo-f35-5g/", "expandable storage"),
                        ("phones/india-market-demand-q3-2026/oppo-reno16-5g/", "6,490 mAh rated"),
                        ("phones/under-15000/lava-virat-v1-pro-5g/", "LXX527"),
                    ):
                        page.goto(url + guide_route, wait_until="domcontentloaded", timeout=30000)
                        assert page.locator("#buyer-verdict").is_visible(), (width, guide_route)
                        assert page.locator("#buyer-comparison a").count() >= 2, (width, guide_route)
                        assert marker in page.locator("main").inner_text(), (width, guide_route)
                        assert page.evaluate("document.documentElement.scrollWidth") <= width + 8, (width, guide_route)
                    page.goto(url + "phones/", wait_until="domcontentloaded", timeout=30000)
                    assert page.locator(".phone-catalogue-card").count() == 50, width
                    finder = page.locator("#phone-hub-query")
                    finder.fill("Galaxy A36")
                    assert page.locator(".phone-catalogue-card:visible").count() == 1
                    assert "Galaxy A36" in page.locator(".phone-catalogue-card:visible").inner_text()
                    finder.fill("no-such-model-zzz")
                    assert page.locator(".phone-hub-empty").is_visible()
                    page.locator("#phone-hub-clear").click()
                    assert page.locator(".phone-catalogue-card:visible").count() == 50
                    assert page.evaluate("document.activeElement.id") == "phone-hub-query"
                    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 2")
                    assert page.locator('a[href="/phones/samsung-galaxy-a56-5g/"]').count() >= 1, width
                    assert page.locator('a[href="/phones/apple-iphone-17/"]').count() >= 1, width
                    assert page.locator('a[href="/phones/google-pixel-10/"]').count() >= 1, width
                    page.goto(url + "phones/samsung-galaxy-f05/", wait_until="domcontentloaded", timeout=30000)
                    f05_specs = page.locator(".cw-spec-sheet details.cw-final-section")
                    assert f05_specs.count() == 1 and f05_specs.get_attribute("open") is None, width
                    f05_specs.locator("summary").press("Enter")
                    assert f05_specs.get_attribute("open") is not None, width
                    f05_sheet = f05_specs.locator(".spec-sheet")
                    assert f05_sheet.is_visible(), width
                    assert "4G LTE" in f05_sheet.inner_text(), width
                    assert "5G" not in f05_sheet.inner_text(), width
                    page.goto(url + "phones/google-pixel-10/", wait_until="domcontentloaded", timeout=30000)
                    assert page.locator(".cw-spec-sheet .spec-rows li").count() >= 10, width
                    assert not page.locator(".shop-button").count(), width
                    # New research categories must work in the same public
                    # artifact at mobile, tablet and desktop widths.
                    for category in ("accessories", "tvs"):
                        page.goto(url + category + "/", wait_until="domcontentloaded", timeout=30000)
                        page.locator("#cr-grid .cr-card").first.wait_for(timeout=10000)
                        assert page.locator("#cr-grid .cr-card").count() == 4, (width, category)
                        page.locator("#cr-query").fill("Sony" if category == "tvs" else "Apple")
                        assert page.locator("#cr-grid .cr-card:visible").count() == 1, (width, category)
                        page.locator("#cr-query").fill("")
                        if category == "accessories":
                            for anchor in ("charger-guide", "earbud-guide", "power-bank-guide"):
                                page.locator(f'.ax-tiles a[href="#{anchor}"]').click()
                                assert page.evaluate("location.hash") == "#" + anchor
                            assert page.locator(".ax-hero").evaluate(
                                "el => getComputedStyle(el).backgroundColor"
                            ) == "rgb(16, 47, 44)"
                            page.locator("#ax-mah").fill("10000")
                            page.locator("#ax-wh-form button").click()
                            assert page.locator("#ax-wh-result").inner_text() == "37 Wh"
                            candidates = page.locator('#cr-grid .cr-card[data-type="Chargers"] input[data-compare]')
                        else:
                            candidates = page.locator('#cr-grid input[data-compare]')
                        candidates.nth(0).check()
                        candidates.nth(1).check()
                        assert page.locator("#cr-comparison").is_visible(), (width, category)
                        assert page.locator("#cr-comparison-table table tbody tr").count() >= 5
                        assert page.locator(".shop-button, .purchase-cta").count() == 0
                        cr_width = page.evaluate("document.documentElement.scrollWidth")
                        assert cr_width <= width + 8, (category, width, cr_width)
                        page.goto(url + category + "/" + (
                            "samsung-ep-t2510-25w" if category == "accessories" else "sony-k-43s20-bravia-2"
                        ) + "/", wait_until="domcontentloaded", timeout=30000)
                        if category == "accessories":
                            assert page.locator(".cr-detail-facts .cr-fact").count() >= 5
                            assert page.locator('a:has-text("Maker source")').count() >= 5
                        else:  # the boxes themselves are tried in check_tv_pages
                            assert page.locator("#pc-specs .spec-rows li").count() >= 5
                            assert page.locator('#pc-specs a[title="Maker source"]').count() >= 5
                            assert page.locator(".tb-ring a").count() == 2
                        assert page.locator(".purchase-cta, .shop-button").count() == 0
                        cr_width = page.evaluate("document.documentElement.scrollWidth")
                        assert cr_width <= width + 8, (category, width, cr_width)
                    for new_path in ("accessories/earbuds-20/",):
                        page.goto(url + new_path, wait_until="domcontentloaded", timeout=30000)
                        page.locator("#cr-grid .cr-card").first.wait_for(timeout=10000)
                        assert page.locator("#cr-grid .cr-card").count() == 20, (width, new_path)
                        assert page.locator(".cw-full-earbud-facts").count() == 20
                        assert page.locator(".cw-earbud-hero h1").evaluate(
                            "el => getComputedStyle(el).color"
                        ) == "rgb(255, 255, 255)"
                        assert page.locator(".cw-earbud-hero img").evaluate(
                            "el => Math.abs(el.clientHeight - el.clientWidth) <= 2"
                        )

                        assert page.locator(".cw-earbud-index a").count() == 20
                        assert page.locator(".cw-full-earbud .cw-retailer-prices a").count() == 60
                        page.locator("#cr-query").fill("Noise ALT Buds")
                        assert page.locator("#cr-grid .cr-card:visible").count() == 1
                        page.locator('.cw-earbud-index a[href="#eb20"]').click()
                        assert page.evaluate("location.hash") == "#eb20"
                        assert page.locator("#eb20").is_visible()
                        specs = page.locator("#eb20 details.cw-earbud-specs")
                        assert specs.get_attribute("open") is None
                        assert not specs.locator("dl").is_visible()
                        specs.locator("summary").click()
                        assert specs.locator("dl").is_visible()
                        assert "5.4" in specs.locator("dl").inner_text()
                        specs.locator("summary").click()
                        assert not specs.locator("dl").is_visible()
                        page.locator('.cw-blind-compare summary').first.click()
                        assert page.locator(".cw-earbud-table tbody tr").count() == 20
                        assert page.evaluate("document.documentElement.scrollWidth") <= width + 8

                        page.locator("#cr-grid input[data-compare]").nth(0).check()
                        page.locator("#cr-grid input[data-compare]").nth(1).check()
                        assert page.locator("#cr-comparison-table table tbody tr").count() >= 3
                        assert page.locator(".purchase-cta, .shop-button").count() == 0
                    page.goto(url + "answers/", wait_until="domcontentloaded", timeout=30000)
                    find_question = page.locator("#cw-answer-query")
                    find_question.wait_for(state="visible", timeout=8000)
                    shown_questions = page.locator("#cw-answer-links li:visible")
                    assert shown_questions.count() == 27, width
                    find_question.fill("battery")
                    assert 0 < shown_questions.count() < 27, width
                    find_question.fill("no-such-mobile-question")
                    assert shown_questions.count() == 0
                    assert "No matches" in page.locator("#cw-answer-count").inner_text()
                    find_question.fill("")
                    assert shown_questions.count() == 27
                    assert page.evaluate("document.documentElement.scrollWidth") <= width + 8, width
                    # One indexable editorial page lists the 15 added official sources,
                    # rather than manufacturing thin product SEO pages.
                    page.goto(url + "phones/new-india-mobiles/", wait_until="domcontentloaded", timeout=30000)
                    assert page.locator(".cr-grid .cr-card").count() == 18, width
                    assert "Galaxy F70 5G" in page.locator("main").inner_text(), width
                    assert "REDMI 17C 5G" in page.locator("main").inner_text(), width
                    assert "P4s Lite" in page.locator("main").inner_text(), width
                    assert page.locator('link[rel="canonical"]').get_attribute("href") == "https://coupon-world.in/phones/new-india-mobiles/"
                    assert page.locator(".purchase-cta, .shop-button").count() == 0, width
                    assert page.evaluate("document.documentElement.scrollWidth") <= width + 8, width
                    # Title click opens a real full-detail HTML page (not a search-only hash).
                    new_model = "phones/new-india-mobiles/samsung-galaxy-f70-5g/"
                    page.goto(url + new_model, wait_until="domcontentloaded", timeout=30000)
                    assert "Samsung Galaxy F70 5G" in page.locator("h1").inner_text(), width
                    assert "₹19,999" in page.locator(".pc-money").inner_text(), width
                    assert page.locator("img[src='/assets/phone-illustrations/recent-india-pairs/samsung-galaxy-f70-5g.webp']").count() == 1, width
                    assert "AI-generated" in page.locator("main figcaption").inner_text(), width
                    assert page.locator(".cw-spec-sheet .spec-rows li").count() >= 5, width
                    assert page.locator('meta[name="robots"]').get_attribute("content").startswith("index,follow"), width
                    assert page.locator(".pc-notes a:has-text('Search Amazon')").count() == 1, width
                    assert page.locator(".pc-notes a:has-text('Search Flipkart')").count() == 1, width
                    assert page.locator(".pc-notes a:has-text('Search Croma')").count() == 1, width
                    assert page.evaluate("document.documentElement.scrollWidth") <= width + 8, width
                    # The merged market list opens the one list of all phones, which filters and compares.
                    page.goto(url + "phones/india-market-demand-q3-2026/", wait_until="domcontentloaded", timeout=30000)
                    page.wait_for_url("**/phones/all/", timeout=15000)
                    page.wait_for_function("() => document.querySelectorAll('.cwl-pick').length > 200", timeout=15000)
                    page.select_option("#cwl-need", "battery")
                    assert "phones found" in page.locator("#repo-count").inner_text(), width
                    assert "need=battery" in page.url, width
                    page.locator(".cwl-pick:visible input").nth(0).check()
                    page.locator(".cwl-pick:visible input").nth(1).check()
                    page.locator(".cwl-bar button", has_text="Compare").click()
                    assert page.locator(".cwl-dialog tbody tr").count() >= 5, width
                    assert page.evaluate("document.documentElement.scrollWidth") <= width + 8, width
                    page.goto(url + "phones/india-market-demand-q3-2026/samsung-galaxy-a07-5g/", wait_until="domcontentloaded", timeout=30000)
                    page.wait_for_url("**/india-sales-coverage-2026/samsung-galaxy-a07-5g/", timeout=15000)
                    assert "Galaxy A07 5G" in page.locator("h1").inner_text()
                    assert page.locator(".cw-spec-sheet .spec-rows li").count() >= 5
                    assert page.locator('meta[name="robots"]').get_attribute("content").startswith("index,follow")
                    assert not page.locator(".shop-button,.purchase-cta").count()
                    for guide in ("compare/", "hi/compare/", "phones/under-25000/", "hi/phones/under-25000/"):
                        response=page.goto(url+guide, wait_until="domcontentloaded")
                        assert response.status == 200
                        assert page.locator('h1').count() == 1
                        assert page.evaluate('document.documentElement.scrollWidth') <= width+8
                        assert not page.locator('.rank,.answer-model,.comparison-list').count()
                    for answer in ("answers/phone-for-student-under-18000/", "hi/answers/phone-for-student-under-18000/"):
                        response=page.goto(url+answer, wait_until="domcontentloaded")
                        assert response.status == 200, answer
                        assert page.locator('h1').count() == 1
                        assert "noindex" not in page.locator('meta[name="robots"]').get_attribute("content")
                    for removed in ("answers/best-apple-phone-under-7000/", "compare/apple-iphone-17-vs-apple-iphone-16/", "phones/under-25000/best-camera/"):
                        response=page.goto(url+removed, wait_until="domcontentloaded")
                        assert response.status == 404, removed
                    page.goto(url, wait_until="domcontentloaded")
                    watch_link = page.locator("#homeGuides a[href='/seo/india-30-phone-price-watch.html']")
                    assert watch_link.is_visible(), width
                    hero_phone = page.locator(".hero-copy h1 img[src$='phone-in-magnifier.webp']")
                    assert hero_phone.is_visible(), width
                    hero_phone.evaluate("img => img.decode()")
                    assert hero_phone.bounding_box()["width"] <= 64, width
                    watch_link.click()
                    page.wait_for_url("**/seo/india-30-phone-price-watch.html")
                    cards = page.locator(".phone-watch-card")
                    count = cards.count()
                    assert count == 30, width
                    images = cards.locator("figure img")
                    art_images = cards.locator('img[src$="/original-generic-phone.svg"]')
                    photo_images = cards.locator('figure img:not([src$="/original-generic-phone.svg"])')
                    assert images.count() == count, width
                    assert 0 < photo_images.count() < count, width
                    assert photo_images.count() + art_images.count() == count, width
                    art_cards = cards.filter(has=page.locator('img[src$="/original-generic-phone.svg"]'))
                    # The note is said once above the cards; each drawing also says so in its description.
                    assert page.locator(".cw-once", has_text="Illustration · not a photo of this model").count() == 1, width
                    assert all(alt.startswith("Illustration, not a photo of the ") for alt in art_cards.locator("figure img").evaluate_all("els => els.map(el => el.alt)")), width
                    assert page.locator("#reported-top-five .phone-watch-details h2").all_text_contents() == [
                        "OPPO A6x 5G", "vivo Y11 5G", "vivo Y31 5G", "Apple iPhone 17", "vivo Y21 5G",
                    ], width
                    assert cards.locator(".phone-watch-store-link").count() == count * 3, width
                    assert cards.locator(".phone-watch-status").count() == count, width
                    for store in ("Amazon", "Flipkart", "Croma"):
                        assert cards.get_by_role("link", name=f"Check price on {store} ↗", exact=True).count() > 0, width
                    if count:
                        photo_card = cards.first
                        loaded_image = photo_card.locator("img")
                        loaded_image.scroll_into_view_if_needed()
                        assert loaded_image.get_attribute("loading") == "eager", width
                        # Wait for a real, successful image load, not just DOM attachment.
                        # Calling decode immediately can fail while a lazy request has not started.
                        page.wait_for_function(
                            """() => {const img = document.querySelector('.phone-watch-card img');
                                       return img && img.complete && img.naturalWidth > 0;}"""
                        )
                        loaded_image.evaluate("img => img.decode()")
                        assert photo_card.locator(".phone-watch-details h2").bounding_box()["x"] > loaded_image.bounding_box()["x"], width
                    for card in cards.all() if width == 1440 else [cards.first]:
                        title = card.locator("h2 button")
                        title.click()
                        dialog = card.locator("dialog")
                        assert dialog.is_visible(), width
                        assert dialog.locator(".modal-title").inner_text() == title.inner_text(), width
                        if card.locator(".phone-watch-allspecs").count():
                            assert dialog.get_by_role("link", name="Battery source", exact=True).count() + dialog.get_by_role("link", name="Battery and charging source", exact=True).count() == 1, width
                        else:  # the full sheet is on the phone's own page
                            assert dialog.locator(".phone-watch-internal-link a").count() == 1, width
                        assert dialog.locator(".phone-watch-store-link").count() == 3, width
                        page.keyboard.press("Escape")
                        assert not dialog.is_visible(), width
                    photo_card.locator(".phone-watch-image-button").click()
                    assert photo_card.locator("dialog").is_visible(), width
                    photo_card.locator("dialog").get_by_role("button", name="Close").click()
                    assert page.evaluate("document.documentElement.scrollWidth") <= width + 8, width
                    page.locator('main a[href="/phones/upcoming-india/"]').click()
                    page.wait_for_url("**/phones/upcoming-india/")
                    assert "Already launched in 2026" in page.locator("main").inner_text(), width
                    first = page.locator(".uc-card h3 a").first
                    first.click()
                    pamphlet = page.locator("dialog.uc-pamphlet[open]")
                    assert pamphlet.locator("h2").inner_text() == first.inner_text(), width
                    assert pamphlet.locator(".uc-sources a").count() >= 1, width
                    page.keyboard.press("Escape")
                    pamphlet.wait_for(state="hidden")
                    # Closing steps Back in history; let that finish or it cancels the next page load.
                    page.wait_for_function("() => !(history.state && history.state.ucPamphlet)")
                    assert page.evaluate("document.documentElement.scrollWidth") <= width + 8, width
                    assert "₹" not in page.locator("main").inner_text(), width
                    # Reproduce the full-catalogue view shown in the narrow-card bug.
                    page.goto(url + "#mobileResearchCatalogue", wait_until="domcontentloaded")
                    page.locator("#mobileResearchCatalogueGrid .mobile-research-model-card").first.wait_for(state="visible")
                    for inventory_card in page.locator("#mobileResearchCatalogueGrid .mobile-research-model-card").all()[:3]:
                        dimensions = inventory_card.evaluate("""card => {
                            const style = getComputedStyle(card);
                            const body = card.querySelector('.mobile-research-inventory-body');
                            return {
                                available: card.clientWidth - parseFloat(style.paddingLeft) - parseFloat(style.paddingRight),
                                body: body.getBoundingClientRect().width
                            };
                        }""")
                        assert dimensions["body"] >= dimensions["available"] - 2, (width, dimensions)
                        assert dimensions["body"] > 180, (width, dimensions)
                    # The buyer comparison remains visible above the collapsed market audit.
                    page.goto(url + "phones/under-15000/#india-eighteen-audit", wait_until="domcontentloaded")
                    assert page.locator("#compare-india-variants tbody tr").count() == 4
                    assert page.locator("#u15-buyer-guide").is_visible()
                    assert page.evaluate("document.documentElement.scrollWidth") <= width + 8, width
                    table_region = page.locator(".cw-u15-table")
                    if width < 900:
                        assert table_region.evaluate("el => el.scrollWidth > el.clientWidth"), width
                    assert page.locator(".cw-u15-research-order").get_attribute("open") is None
                    mobile_layout = page.locator(".cw-u15-cost").evaluate("""el => {
                        const inputs = [...el.querySelectorAll("input:not([type=checkbox]),select")].filter(n => n.getClientRects().length);
                        const rect = n => n.getBoundingClientRect();
                        const within = inputs.every(n => rect(n).right <= rect(el).right
                            && rect(n).right <= rect(n.closest("label")).right + 1 && rect(n).height >= 44);
                        const separate = inputs.every((n,i) => inputs.slice(i+1).every(m => {
                            const a = rect(n), b = rect(m);
                            return a.right <= b.left || b.right <= a.left || a.bottom <= b.top || b.bottom <= a.top;
                        }));
                        return {within,separate,columns:getComputedStyle(el.querySelector(".cw-u15-cost-inputs")).gridTemplateColumns.split(" ").length};
                    }""")
                    assert mobile_layout == {"within": True, "separate": True, "columns": 1 if width < 672 else 2}, (width, mobile_layout)
                    market_audit = page.locator(".u15-market-audit").filter(has=page.locator("a.compare-button"))
                    assert market_audit.get_attribute("open") is None
                    market_audit.locator(":scope > summary").click()
                    assert market_audit.get_attribute("open") is not None
                    compare_links = page.locator("main.u15 a.compare-button")
                    assert compare_links.count() == 16, width
                    for link in compare_links.all():
                        assert link.evaluate("""el => {
                            const style = getComputedStyle(el);
                            return style.color === "rgb(37, 45, 50)" && style.backgroundColor === "rgba(0, 0, 0, 0)"
                                && el.getBoundingClientRect().height >= 44;
                        }"""), width
                    market_audit.locator(":scope > summary").click()
                    assert market_audit.get_attribute("open") is None
                    mode = page.locator("#u15-mode")
                    assert mode.input_value() == "checkout"
                    assert not page.locator("#u15-fees").is_visible() and page.locator("#u15-fees").is_disabled()
                    page.locator("#u15-checkout").fill("14999")
                    extras = page.locator("#u15-add-extras")
                    assert not page.locator("#u15-adapter").is_visible() and page.locator("#u15-adapter").is_disabled()
                    page.get_by_role("button", name="Calculate total").click()
                    assert "14,999" in page.locator("#u15-cost-result").inner_text()
                    charger_estimate = page.get_by_role("button", name="Add ₹1,200 charger estimate")
                    charger_estimate.click()
                    assert extras.is_checked() and page.locator("#u15-adapter").input_value() == "1200"
                    assert "16,199" in page.locator("#u15-cost-result").inner_text()
                    charger_estimate.click()
                    assert "16,199" in page.locator("#u15-cost-result").inner_text()  # no double add
                    extras.uncheck()
                    page.get_by_role("button", name="Calculate total").click()
                    assert "14,999" in page.locator("#u15-cost-result").inner_text()
                    extras.check()
                    page.locator("#u15-adapter").fill("0.50")
                    page.locator("#u15-accessories").fill("0.50")
                    page.get_by_role("button", name="Calculate total").click()
                    answer = page.locator("#u15-cost-result").inner_text()
                    assert "Exactly ₹15,000" in answer and "store amount" in answer, answer
                    page.get_by_role("button", name="Reset", exact=True).last.click()
                    assert not extras.is_checked() and not page.locator("#u15-adapter").is_visible()
                    mode.select_option("estimate")
                    extras.check()
                    assert not page.locator("#u15-checkout").is_visible()
                    assert page.locator("#u15-fees").is_visible() and page.locator("#u15-fees").is_enabled()
                    page.locator("#u15-preset").select_option("14999")
                    page.locator("#u15-adapter").fill("100")
                    page.get_by_role("button", name="Calculate total").click()
                    answer = page.locator("#u15-cost-result").inner_text()
                    assert "dated phone price" in answer and "15,099" in answer and "over ₹15,000" in answer and "Unknown store fees" in answer, answer
                    page.locator("#u15-price").fill("14000")
                    page.locator("#u15-adapter").fill("1299")
                    page.locator("#u15-fees").fill("100")
                    page.locator("#u15-bank").fill("800")
                    page.locator("#u15-exchange").fill("1000")
                    page.get_by_role("button", name="Calculate total").click()
                    answer = page.locator("#u15-cost-result").inner_text()
                    assert "13,599" in answer and "1,401" in answer and "Unknown store fees" not in answer, answer
                    mode.select_option("checkout")
                    page.locator("#u15-checkout").fill("14000")
                    page.get_by_role("button", name="Calculate total").click()
                    answer = page.locator("#u15-cost-result").inner_text()
                    assert "15,299" in answer and "over ₹15,000" in answer, answer
                    extras.uncheck()
                    page.get_by_role("button", name="Calculate total").click()
                    assert "14,000" in page.locator("#u15-cost-result").inner_text()
                    page.get_by_role("button", name="Reset", exact=True).last.click()
                    assert not page.locator("#u15-cost-result").inner_text()
                    assert mode.input_value() == "checkout" and not page.locator("#u15-fees").is_visible()
                    audit = page.locator("#india-eighteen-audit")
                    audit_cards = audit.locator("article[data-audit-state]")
                    assert audit_cards.count() == 18, width
                    assert audit.get_attribute("open") is None and not audit_cards.first.is_visible()
                    assert audit.locator("img").count() == 0
                    audit.locator(":scope > summary").click()
                    assert audit_cards.first.is_visible()
                    assert page.evaluate("document.documentElement.scrollWidth") <= width + 8, width
                    more = audit_cards.first.locator("details")
                    assert more.get_attribute("open") is None
                    more.locator("summary").click()
                    assert audit_cards.first.locator(".cw-u15-card-facts").is_visible()
                    if width == 390:
                        no_js = browser.new_page(java_script_enabled=False, viewport={"width": width, "height": 844})
                        try:
                            no_js.goto(url + "phones/under-15000/", wait_until="domcontentloaded")
                            native_audit = no_js.locator("#india-eighteen-audit")
                            assert native_audit.get_attribute("open") is None
                            native_audit.locator(":scope > summary").press("Enter")
                            assert native_audit.get_by_role("heading", name="Samsung Galaxy M35 5G").is_visible()
                        finally:
                            no_js.close()
                    label = "Illustration · not a photo of this model"
                    audit_cards.first.locator("h4 a").click()
                    page.wait_for_load_state("domcontentloaded")
                    open_phone_panels(page)
                    if page.url.endswith(tuple("/phones/under-15000/" + slug + "/" for slug in (
                        "moto-g45-5g", "realme-p1-5g", "poco-m7-5g", "poco-m7-pro-5g",
                        "lava-virat-v1-5g", "moto-g34-5g", "iqoo-z10x-5g", "cmf-phone-1",
                        "samsung-galaxy-m35-5g", "iqoo-z9x-5g", "redmi-15c-5g", "redmi-15-5g",
                        "samsung-galaxy-m36-5g", "tecno-pova-curve-5g", "samsung-galaxy-a16-5g",
                        "infinix-note-40x-5g",
                    ))):
                        detail_visual = page.locator("main .cw-final-overview")
                        assert page.locator("main h1").is_visible(), width
                        assert detail_visual.locator(".cw-final-highlights dt").count() >= 4, width
                        assert page.locator('main img[src*="india-budget-audit-3d"]').count() == 0, width
                        assert page.get_by_text(label, exact=True).count() == 0, width
                        assert detail_visual.evaluate("el => el.scrollWidth <= el.clientWidth + 2"), width
                    else:
                        detail_visual = page.locator(".audit-phone-name-detail")
                        assert detail_visual.locator("h1").is_visible(), width
                        if page.url.endswith("/phones/under-15000/cmf-phone-1/"):
                            # This reviewed detail puts the single artwork disclosure
                            # after the buying guide rather than inside the hero.
                            caption = page.locator("main > p.muted").filter(has_text=label)
                            assert caption.count() == 1 and caption.is_visible(), width
                            assert caption.inner_text() == label, width
                            assert detail_visual.locator("figcaption").count() == 0, width
                        else:
                            assert " ".join(detail_visual.locator("figcaption").inner_text().split()) == label, width
                        assert detail_visual.locator("img").evaluate("img => img.decode().then(() => img.naturalWidth === 640 && img.naturalHeight === 480)"), width
                        assert detail_visual.evaluate("el => el.scrollWidth <= el.clientWidth + 2"), width
                    if width == 390:
                        research_query = "top+3+phones+under+15000"
                        for suffix, robots in (("?q=" + research_query, "noindex,follow"),
                                               ("#mobileResearchSearch?q=" + research_query, "index, follow")):
                            page.goto(url + suffix, wait_until="domcontentloaded")
                            assert page.locator('meta[name="robots"]').get_attribute("content") == robots
                            page.wait_for_function("""
                                () => Array.from(document.querySelectorAll('h2,h3,h4')).some(
                                    el => el.textContent.includes('Research-Verified Top 3') && el.getClientRects().length)
                            """)
                            assert page.locator('link[rel="canonical"]').get_attribute("href") == "https://coupon-world.in/"
                    for phone_hub in ("phones/", "hi/phones/"):
                        page.goto(url + phone_hub, wait_until="domcontentloaded")
                        assert page.locator(".phone-catalogue-card").count() == 50
                        assert page.evaluate("document.documentElement.scrollWidth") <= width + 8
                    boltt = "phones/under-15000/boltt-ace-5g/"
                    page.goto(url + boltt, wait_until="domcontentloaded")
                    assert page.locator('link[rel="canonical"]').get_attribute("href") == "https://coupon-world.in/" + boltt
                    assert page.locator("main h1").count() == 1
                    assert page.locator(".cw-final-overview .cw-final-highlights dt").count() == 4
                    assert "BGMP5G01" in page.locator(".cw-final-overview").inner_text()
                    assert page.locator('img[src*="india-budget-audit-3d"]').count() == 0
                    assert page.locator("#buyer-verdict li").count() == 4
                    assert page.locator("#price-first-specs tbody tr").count() == 6, width
                    assert page.locator("#prices tbody tr").count() == 3, width
                    assert "₹" not in page.locator("#prices tbody").inner_text()
                    assert page.locator("#prices a.compare-button").evaluate_all(
                        "links => links.length === 4 && links.every(link => link.getBoundingClientRect().height >= 44)"
                    )
                    assert page.locator("#buyer-verdict").evaluate(
                        "(el) => !!(el.compareDocumentPosition(document.getElementById('prices')) & Node.DOCUMENT_POSITION_FOLLOWING)"
                    )
                    archive = page.locator("#prices .boltt-history")
                    assert archive.get_attribute("open") is None
                    archive.locator("summary").press("Enter")
                    assert archive.locator('time[datetime="2026-12-13"]').is_visible()
                    for amount in ("₹13,999", "₹14,999", "₹15,999", "₹129"):
                        assert amount in archive.inner_text()
                    assert "wattage is not confirmed" in page.locator("#box-and-protection").inner_text()
                    assert page.evaluate("document.documentElement.scrollWidth") <= width + 8
                    assert page.locator("#buyer-comparison li").count() == 2
                    assert page.locator("#buyer-faq details").count() == 3
                    hybrid_faq = page.locator("#buyer-faq details").filter(has_text="microSD card together")
                    hybrid_faq.locator("summary").press("Enter")
                    assert hybrid_faq.get_attribute("open") is not None
                    assert hybrid_faq.locator('a[href$="/itmc7395bddbb3a4"]').count() == 1
                    page.get_by_role("link", name="Full 22 specifications and sources").click()
                    assert page.locator("#compare-boltt-ace-5g").count() == 1
                    print(f"PASS {width}px Boltt variant links, dated prices, specs and hybrid SIM FAQ")
                    for slug, title_id, claim in (
                        ("lava-shark-2-5g", "shark-title", "6,000 mAh"),
                        ("karbonn-rebel-4g", "karbonn-title", "7,000 mAh"),
                        ("poco-c85-5g", "c85-title", "MZB0LVEIN"),
                    ):
                        page.goto(url + "phones/under-15000/" + slug + "/", wait_until="domcontentloaded")
                        hero = page.locator("main .cw-final-overview")
                        assert page.locator("main h1#" + title_id).is_visible(), (slug, width)
                        assert claim in hero.inner_text(), (slug, width)
                        assert hero.locator(".cw-final-highlights dt").count() >= 4, (slug, width)
                        assert page.locator('main img[src*="india-budget-audit-3d"]').count() == 0, (slug, width)
                        assert page.locator("#buyer-faq details").count() >= 3, (slug, width)
                        assert page.evaluate("document.documentElement.scrollWidth") <= width, (slug, width)
                        assert hero.evaluate(r"""el => {
                            const rgb = e => getComputedStyle(e).color.match(/\d+/g).map(Number);
                            const bg = getComputedStyle(el).backgroundColor.match(/\d+/g).map(Number);
                            const lum = c => c.slice(0,3).map(v=>v/255).map(v=>v<=0.04045?v/12.92:((v+0.055)/1.055)**2.4)
                                .reduce((n,v,i)=>n+v*[0.2126,0.7152,0.0722][i],0);
                            return [el.querySelector('p strong'),el.querySelector('p')].every(t=>{
                                const x=lum(rgb(t)),y=lum(bg);
                                return (Math.max(x,y)+0.05)/(Math.min(x,y)+0.05)>=4.5;
                            });
                        }"""), (slug,width)
                    a6x = "phones/under-15000/oppo-a6x-5g/"
                    page.goto(url + a6x, wait_until="domcontentloaded")
                    assert page.locator('link[rel="canonical"]').get_attribute("href") == "https://coupon-world.in/" + a6x
                    assert page.locator("#source-linked-specs details").count() == 4
                    assert page.locator("#source-linked-specs dt").count() == 19
                    assert page.locator("#box-and-protection dt").count() == 3
                    assert page.locator("main h1").count() == 1
                    assert page.locator(".cw-final-highlights").is_visible()
                    assert page.evaluate("document.documentElement.scrollWidth") <= width + 8
                    assert page.evaluate("""() => {
                        const price = document.querySelector('#prices > .cw-final-price-note');
                        const variants = document.querySelector('#india-price-availability');
                        const ids = ['buyer-verdict','prices','bank-offers','specs','buyer-comparison','box-and-protection','buyer-faq'];
                        return price.textContent.includes('Check the exact variant at the store:')
                             && !['₹17,680', '₹17,999', '₹26,999'].some(n => document.querySelector('#prices').textContent.includes(n))
                             && document.querySelector('#cw-dated-phone-prices a[href*="5011110214"]').textContent === 'OPPO India'
                             && variants.querySelectorAll('a[href*="tag=guru07cc-21"]').length === 3
                             && !!(variants.compareDocumentPosition(price) & Node.DOCUMENT_POSITION_FOLLOWING)
                             && !variants.textContent.includes('₹') && variants.querySelectorAll('a.compare-button').length === 5
                             && [...variants.querySelectorAll('a.compare-button')].every(a => a.getBoundingClientRect().height >= 44)
                             && ids.every((id, i) => document.getElementById(id) && (i === 0 ||
                                document.getElementById(ids[i-1]).compareDocumentPosition(document.getElementById(id)) & Node.DOCUMENT_POSITION_FOLLOWING));
                    }""")
                    assert page.locator("#buyer-faq details").count() == 4
                    a6x_faq = page.locator("#buyer-faq details").filter(has_text="OIS, an ultrawide")
                    a6x_faq.locator("summary").press("Enter")
                    assert a6x_faq.get_attribute("open") is not None
                    assert "60 fps" in a6x_faq.inner_text()
                    print(f"PASS {width}px OPPO A6x pilot order, grouped specs, store links and 60 fps FAQ")

                    for slug in ("realme-14x-5g", "infinix-note-50x-5g", "iqoo-z10-lite-5g", "mivi-one-5g", "moto-g37-power"):
                        route = "phones/under-15000/" + slug + "/"
                        page.goto(url + route, wait_until="domcontentloaded")
                        assert page.locator('link[rel="canonical"]').get_attribute("href") == "https://coupon-world.in/" + route
                        assert page.locator("main h1").count() == 1
                        assert page.locator(".cw-final-overview .cw-final-highlights dt").count() >= 4
                        assert page.locator("#buyer-verdict li").count() == 4
                        assert page.locator("#buyer-verdict").evaluate(
                            "(el) => !!(el.compareDocumentPosition(document.getElementById('prices')) & Node.DOCUMENT_POSITION_FOLLOWING)"
                        )
                        assert page.evaluate("document.documentElement.scrollWidth") <= width + 8
                        assert page.locator("#prices a.compare-button").evaluate_all(
                            "links => links.length >= 2 && links.every(link => link.getBoundingClientRect().height >= 44)"
                        )
                        assert "Earlier market reference" not in page.locator("#prices").inner_text()
                        full = page.locator("#source-linked-specs")
                        assert full.get_attribute("open") is None
                        full.locator("summary").press("Enter")
                        assert full.locator("tbody tr").count() == 22
                        assert full.locator("tbody a").count() >= 20
                        assert page.locator("#buyer-comparison li").count() == 2
                        assert 3 <= page.locator("#buyer-faq details").count() <= 6
                        faq = page.locator("#buyer-faq details").first
                        faq.locator("summary").press("Enter")
                        assert faq.get_attribute("open") is not None
                        assert page.locator("#box-and-protection a").count() >= 1
                        if slug == "realme-14x-5g":
                            assert page.locator('#prices a.compare-button[href*="itmb45ae2fd70ae9"]').is_visible()
                            assert "₹14,999" not in page.locator("#prices").inner_text()
                            assert page.locator('#before-you-pay a[href*="itmb45ae2fd70ae9"]').count() == 1
                        print(f"PASS {width}px {slug} spec sources, seller targets and practical questions")

                    for slug in ("moto-g45-5g", "realme-p1-5g", "poco-m7-pro-5g", "poco-m7-5g"):
                        detail_route = "phones/under-15000/" + slug + "/"
                        page.goto(url + detail_route, wait_until="domcontentloaded")
                        assert page.locator('link[rel="canonical"]').get_attribute("href") == "https://coupon-world.in/" + detail_route
                        if slug == "moto-g45-5g":
                            assert page.locator("main h1").count() == 1
                            assert page.locator(".cw-final-highlights dt").count() == 5
                            assert page.locator('main img[src*="india-budget-audit-3d"]').count() == 0
                            assert page.locator("#buyer-verdict li").count() == 4
                            assert page.evaluate("document.documentElement.scrollWidth") <= width + 8
                            assert page.evaluate("""() => {
                                const ids = ['buyer-verdict','india-price-availability','bank-offers','specs','buyer-comparison','g45-ownership'];
                                const nodes = ids.map(id => document.getElementById(id));
                                return nodes.every((node,i) => node && (!i ||
                                    nodes[i-1].compareDocumentPosition(node) & Node.DOCUMENT_POSITION_FOLLOWING));
                            }""")
                            spec = page.locator("#india-phone-evidence-audit")
                            assert spec.get_attribute("open") is None
                            spec.locator(":scope > summary").press("Enter")
                            assert spec.locator(".cw-spec-sheet").is_visible()
                            assert spec.locator(".spec-group").count() >= 4
                            assert spec.get_by_text("Checked observation:", exact=True).count() == 0
                            assert page.locator('nav[aria-label="Breadcrumb"] a[href="/phones/under-15000/"]').count() == 1
                            table = page.locator("#india-price-availability table")
                            assert table.locator("tbody tr").count() == 2
                            assert table.locator('tr:has-text("Viva Magenta") a[href*="itma7339032613f8"]').is_visible()
                            assert table.locator('tr:has-text("Brilliant Green") a[href*="itm4f3bbebe58a57"]').is_visible()
                            assert "₹11,999" not in table.inner_text()
                            assert page.locator("#india-price-availability a.compare-button").evaluate_all(
                                "links => links.length === 3 && links.every(link => link.getBoundingClientRect().height >= 44)"
                            )
                            saved = page.locator("#g45-saved-store-price")
                            assert saved.get_attribute("open") is None and not saved.locator("p").is_visible()
                            saved.locator("summary").press("Enter")
                            assert saved.locator('time[datetime="2026-12-20"]').is_visible()
                            assert "₹11,999" in saved.inner_text() and "not today’s price" in saved.inner_text()
                            assert page.locator("#g45-launch-prices").get_attribute("open") is None
                            assert page.locator("#box-and-protection").evaluate("(e) => e.parentElement.id") == "g45-ownership"
                            assert page.locator("#before-you-pay").evaluate("(e) => e.parentElement.id") == "g45-ownership"
                            assert page.locator("#buyer-faqs details").count() == 5
                            faq = page.locator("#buyer-faqs details").first
                            faq.locator("summary").press("Enter")
                            assert faq.get_attribute("open") is not None and "8 GB only" in faq.inner_text()
                            assert "doesn't guarantee coverage" in page.locator("#buyer-faqs details").last.text_content()
                            print(f"PASS {width}px {slug} safe model layout, collapsible sources, exact prices and FAQ")
                            continue
                        if slug in {"realme-p1-5g", "poco-m7-pro-5g", "poco-m7-5g"}:
                            overview = page.locator(".cw-final-overview")
                            assert page.locator("main h1").count() == 1
                            assert overview.locator(".cw-final-highlights dt").count() >= 4
                            assert page.locator('main img[src*="india-budget-audit-3d"]').count() == 0
                            assert page.locator("#buyer-verdict li").count() == 4
                            assert page.evaluate("document.documentElement.scrollWidth") <= width + 8
                            assert page.evaluate("""() => {
                                const ids=['buyer-verdict','india-price-availability','specs','buyer-comparison','box-and-protection','buyer-faqs'];
                                const nodes=ids.map(id=>document.getElementById(id));
                                return nodes.every((el,i)=>el && (!i ||
                                    nodes[i-1].compareDocumentPosition(el) & Node.DOCUMENT_POSITION_FOLLOWING));
                            }""")
                            prices = page.locator("#india-price-availability")
                            assert prices.locator("tbody tr").count() == (3 if slug == "realme-p1-5g" else 2)
                            assert "₹" not in prices.locator("table").inner_text()
                            assert prices.locator('a[href*="amazon.in/s?k="]').count() == 1
                            assert prices.locator("a.compare-button").evaluate_all(
                                "(links) => links.length >= 3 && links.every(el => el.getBoundingClientRect().height >= 44)"
                            )
                            assert prices.locator("time").evaluate_all(
                                "(nodes)=>nodes.map(n=>n.dateTime)"
                            ) == {
                                "realme-p1-5g": ["2026-12-20"],
                                "poco-m7-pro-5g": [poco_observation_date, "2026-12-05"],
                                "poco-m7-5g": ["2026-12-20", "2026-12-05"],
                            }[slug]
                            spec = page.locator("#india-phone-evidence-audit")
                            assert spec.get_attribute("open") is None
                            spec.locator(":scope > summary").press("Enter")
                            assert spec.locator(".cw-spec-sheet").is_visible()
                            assert spec.locator(".spec-group").count() >= 4
                            assert spec.get_by_text("Checked observation:", exact=True).count() == 0
                            assert page.locator('nav[aria-label="Breadcrumb"] a[href="/phones/under-15000/"]').count() == 1
                            assert page.locator("#buyer-faqs details").count() == 4
                            faq = page.locator("#buyer-faqs details").first
                            faq.locator("summary").press("Enter")
                            assert faq.get_attribute("open") is not None
                            assert faq.locator("a").count() >= 1
                            if slug == "realme-p1-5g":
                                for variant in ("itmae4447062b5b5","itm855b3041eb227"):
                                    assert prices.locator(f'table a[href*="{variant}"]').is_visible()
                                historical=prices.locator("#recorded-price")
                                historical.locator("summary").press("Enter")
                                assert "This is not the current price" in historical.inner_text()
                                assert "₹13,999" in historical.inner_text()
                                assert page.locator('#bank-offers a[href*="itmae4447062b5b5"]').is_visible()
                                box=page.locator("#box-and-protection")
                                box.locator("summary").press("Enter")
                                assert "wattage" in box.inner_text()
                            else:
                                assert "not a guarantee of coverage" in page.locator("#buyer-faqs details").last.text_content()
                                if slug == "poco-m7-5g":
                                    assert page.locator('#before-you-pay a[href*="itm413f09c80c1c9"]').is_visible()
                                else:
                                    assert prices.locator('a[href*="itmf2e9e7e09f237"]').is_visible()
                                    assert "1080p at 30 fps" in faq.inner_text()
                            print(f"PASS {width}px {slug} source-linked specs, exact offers and FAQs")
                            continue
                    cmf_route = "phones/under-15000/cmf-phone-1/"
                    page.goto(url + cmf_route, wait_until="domcontentloaded")
                    assert page.locator('link[rel="canonical"]').get_attribute("href") == "https://coupon-world.in/" + cmf_route
                    assert page.locator("main h1").count() == 1
                    assert page.locator(".cw-final-highlights dt").count() >= 4
                    assert page.locator("#buyer-verdict li").count() == 4
                    assert page.locator('main img[src*="india-budget-audit-3d"]').count() == 0
                    assert page.evaluate("""() => {
                        const seq=['buyer-verdict','india-price-availability','specs','buyer-comparison','box-and-protection','buyer-faqs'].map(id=>document.getElementById(id));
                        return seq.every((el,i)=>el && (!i || !!(seq[i-1].compareDocumentPosition(el)&Node.DOCUMENT_POSITION_FOLLOWING)));
                    }""")
                    cmf_prices = page.locator("#india-price-availability")
                    assert cmf_prices.locator("time").get_attribute("datetime") == "2026-12-05"
                    assert page.locator("main h1 + p time").count() == 0
                    assert cmf_prices.locator('table a[href$="/p/308344"]').is_visible()
                    assert cmf_prices.locator('table a[href$="/p/308336"]').is_visible()
                    assert cmf_prices.locator('table a[href*="flipkart"]').count() == 0
                    cmf_launch = cmf_prices.locator(".cmf-launch")
                    assert cmf_launch.get_attribute("open") is None
                    cmf_launch.locator("summary").press("Enter")
                    assert cmf_launch.get_attribute("open") is not None
                    assert page.evaluate("document.documentElement.scrollWidth") <= width + 8
                    cmf_box = page.locator("#box-and-protection")
                    assert cmf_box.locator("summary").is_visible()
                    cmf_box.locator("summary").press("Enter")
                    assert cmf_box.get_attribute("open") is not None
                    cmf_audit = page.locator("#india-phone-evidence-audit")
                    assert cmf_audit.get_attribute("open") is None
                    cmf_audit.locator(":scope > summary").press("Enter")
                    assert cmf_audit.locator(".cw-spec-sheet").is_visible()
                    cmf_faq = page.locator("#buyer-faqs details").first
                    cmf_faq.locator("summary").press("Enter")
                    assert cmf_faq.get_attribute("open") is not None
                    print(f"PASS {width}px CMF Phone 1 dated variant, box and full specification access")

                    ranking_route = "answers/5g-mobile-under-30000/"
                    page.goto(url + ranking_route, wait_until="domcontentloaded")
                    assert page.locator('link[rel="canonical"]').get_attribute("href") == "https://coupon-world.in/" + ranking_route
                    page.locator('#answer-quick a[href="#answer-compare"]').click()
                    assert page.evaluate("location.hash") == "#answer-compare"
                    page.locator("#answer-compare").wait_for(state="visible")
                    assert page.locator("#quality-ranking tbody tr:visible").count() == 5
                    more = page.locator("#ranking-more-phones summary")
                    more.press("Enter")
                    # The list moves with dated prices and stock; opening it must show every row.
                    listed = page.locator("#quality-ranking tbody tr").count()
                    assert 15 <= listed == page.locator("#quality-ranking tbody tr:visible").count()
                    score = page.locator('button.cw-score-info[popovertarget="quality-score-11"]')
                    score.press("Enter")
                    panel = page.locator("#quality-score-11:popover-open")
                    assert panel.locator("dt").count() == 9
                    assert any(f"{n / 100:.2f} / 10.00" in panel.inner_text() for n in range(100, 1001))
                    page.keyboard.press("Escape")
                    assert panel.count() == 0
                    more.press("Enter")
                    assert page.locator("#quality-ranking tbody tr:visible").count() == 5
                    assert page.locator("#top-picks .cw-pick .cw-pick-price").count() == 5
                    assert page.evaluate("document.documentElement.scrollWidth") <= width + 8
                    print(f"PASS {width}px English ₹30,000 rankings, hidden rows and score popup")

                    gaming_route = "answers/gaming-phone-under-30000/"
                    page.goto(url + gaming_route, wait_until="domcontentloaded")
                    assert page.locator('link[rel="canonical"]').get_attribute("href") == "https://coupon-world.in/" + gaming_route
                    assert 3 <= page.locator(".gaming-compare tbody tr").count() <= 8  # moves with dated prices and stock
                    assert page.evaluate("document.documentElement.scrollWidth") <= width + 8
                    assert page.locator("#gaming-first-picks li").count() in (2, 3)  # a phone seen sold out drops out
                    quick_test = page.locator('#answer-quick a[href="#answer-tests"]')
                    quick_test.press("Enter")
                    assert page.url.endswith("#answer-tests")
                    page.locator("#answer-tests").wait_for(state="visible")
                    assert page.locator("#gaming-comparable-test").is_visible()
                    page.locator('#gaming-first-picks a[href="#gaming-poco-x7-pro"]').click()
                    assert page.url.endswith("#gaming-poco-x7-pro")
                    page.locator("#gaming-poco-x7-pro").wait_for(state="visible")
                    assert page.locator("#gaming-poco-x7-pro").is_visible()
                    assert page.locator("#gaming-poco-x7-pro").get_by_text("90 W charger listed in box", exact=True).is_visible()
                    page.locator('.bx-tap[href="#bx-questions"]').click()
                    page.locator("#answer-faq").wait_for(state="visible")
                    first_faq = page.locator("#answer-faq details").first
                    first_faq.locator("summary").press("Enter")
                    assert first_faq.get_attribute("open") is not None
                    print(f"PASS {width}px gaming guide, comparison anchor and keyboard FAQ")

                    page.goto(url + "tvs/how-to-choose/", wait_until="domcontentloaded")
                    for selector, light_color in ((".world-copy h1", "rgb(255, 255, 255)"),
                                                  (".choice-flow h2", "rgb(255, 255, 255)"),
                                                  (".tech-visual h2", "rgb(255, 255, 255)"),
                                                  (".lab-copy h3", "rgb(254, 240, 138)"),
                                                  (".tvguide-side a", "rgb(255, 255, 255)")):
                        assert page.locator(selector).first.evaluate("el => getComputedStyle(el).color") == light_color, selector
                    for choice, expected_text in (("tech", "Mini LED"), ("use", "depends on use"), ("size", "Start with size")):
                        button = page.locator(f'.choice-tabs [data-choice="{choice}"]')
                        assert button.bounding_box()["height"] >= 44
                        button.press("Enter")
                        assert button.get_attribute("aria-selected") == "true"
                        assert expected_text.casefold() in page.locator("#choicePanel").inner_text().casefold()
                    assert page.locator(".tvguide-main, .tvguide-side, .world-copy, .choice-tabs").evaluate_all(
                        """items => items.every(item => {
                            const box = item.getBoundingClientRect();
                            return box.left >= 0 && box.right <= document.documentElement.clientWidth + 1;
                        })"""
                    )
                    assert page.evaluate("document.documentElement.scrollWidth") <= width
                    for anchor in ("lcd-panel-types", "dth-and-sport", "before-tv-delivery"):
                        target = page.locator(f"#{anchor}")
                        page.locator(f'.tv-answer a[href="#{anchor}"]').click()
                        assert page.url.endswith("#" + anchor)
                        assert target.is_visible()
                        assert target.evaluate("el => el.getBoundingClientRect().right <= innerWidth + 1")
                    print(f"PASS {width}px TV buying guide contrast, keyboard tabs and unclipped content")

                    page.goto(url + "tvs/", wait_until="domcontentloaded")
                    tv_cards = page.locator("#grid .tv50-card")
                    tv_visible = page.locator("#grid .tv50-card:visible")
                    assert tv_cards.count() == 64 and not tv_visible.count()
                    for inches, count in (("32", 11), ("42", 4), ("55", 22), ("65", 5)):
                        control = page.locator(f'details[data-tv-size="{inches}"] > summary')
                        control.click()
                        assert tv_visible.count() == count
                        assert tv_visible.evaluate_all("els => els.every(el => el.closest('details.tv-size-group').dataset.tvSize === el.dataset.size)")
                        control.click()
                    for panel, count in (("oled", 7), ("qled", 14), ("qd-mini-led", 9)):
                        page.locator(f'[data-tv-panel="{panel}"]').click()
                        assert tv_visible.count() == count
                        assert set(tv_visible.evaluate_all("els => els.map(el => el.dataset.panel)")) == {panel}
                    page.locator('#tv-filter-status button[type="reset"][form="tv-picker"]').click()
                    page.wait_for_function("document.querySelector('#tv-filter-status').hidden")
                    assert not tv_visible.count()
                    page.locator('#tv-more-filters > summary').click()
                    search_tv = page.locator('#tv-picker input[name="model"]')
                    search_tv.fill("OLED42C6PLA")
                    assert tv_visible.count() == 1
                    search_tv.fill("")
                    sizes = page.locator('#tv-picker select[name="size"] option').evaluate_all(
                        "items => items.map(item => item.value).filter(Boolean)"
                    )
                    assert sizes == ["32", "42", "43", "50", "55", "65", "75", "85", "100"], sizes
                    for size in sizes:
                        page.locator('#tv-picker select[name="size"]').select_option(size)
                        assert tv_visible.count() > 0
                        assert set(tv_visible.evaluate_all("els => els.map(el => el.dataset.size)")) == {size}
                    page.locator('#tv-picker select[name="size"]').select_option("42")
                    more_tv = tv_visible.first.locator(".tv-card-more")
                    assert more_tv.get_attribute("open") is None
                    more_tv.locator("summary").click()
                    assert "Flipkart" in more_tv.inner_text()
                    assert page.evaluate("document.documentElement.scrollWidth") <= width + 8
                    page.goto(url + "tvs/?size=55&room=dim&budget=30000#picker", wait_until="domcontentloaded")
                    assert not tv_visible.count()
                    budget_only_reset = page.locator("#tv-budget-clear")
                    assert budget_only_reset.is_visible()
                    budget_only_reset.click()
                    assert page.locator('#tv-picker select[name="budget"]').input_value() == ""
                    assert page.locator('#tv-picker select[name="room"]').input_value() == "dim"
                    assert page.locator('#tv-picker select[name="size"]').input_value() == "55"
                    assert tv_visible.count() > 0
                    assert not budget_only_reset.is_visible()
                    check_room_tools(page, url, width)
                    check_compact_a37(page, url, width)
                    assert not page_errors, f"{width}px uncaught JS errors: {page_errors}"
                    results.append({"width": width, "search": "PASS", "full_budget_opt_in": "PASS", "exact_variant": "PASS",
                                    "comparison": "PASS", "engine_handoff": "PASS",
                                    "page_errors": len(page_errors), "budget_filters": budget_audit})
                    print(f"PASS {width}px responsive smartphone research, comparison and engine handoff")
                    page.close()
            finally:
                browser.close()
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=5)
    return results


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=Path("public"))
    parser.add_argument("--report", type=Path)
    args = parser.parse_args()
    result = {"status": "PASS", "scope": "loopback public-site Chromium QA (not real retailer availability)",
              "results": run(args.root)}
    if args.report:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
