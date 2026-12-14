"""One bilingual household durability answer; IP and drop evidence stay separate."""
from html import escape as esc
import re
from urllib.parse import urlsplit

QUERY = "bachon wale ghar ke liye mazboot phone under 25000"
REVIEWED = "2026-12-14"
P3 = "https://www.realme.com/in/realme-p3-5g"
T4X = "https://www.vivo.com/in/products/t4x-5g"
NOTHING = "https://in.nothing.tech/products/phone-3a"
N6 = "https://www.oneplus.in/n6-lite/specs"
PRICE = "https://www.flipkart.com/realme-p3-5g-space-silver-128-gb/p/itm69060f73d27e8"

MODELS = {
    "oneplus|n6 lite": ("OnePlus N6 Lite", N6),
    "vivo|t4x 5g": ("vivo T4x 5G", T4X),
    "nothing|phone 3a": ("Nothing Phone (3a)", NOTHING),
}


def link(url, label, *, retail=False):
    rel = ' rel="sponsored nofollow noopener noreferrer"' if retail else ""
    return f'<a href="{esc(url, quote=True)}"{rel}>{esc(label)}</a>'


def saved_price(card, hi):
    ref = card.get("research_budget_reference") or {}
    price, url, ram, rom = (ref.get(x) for x in ("reference_price_inr", "source_url", "ram_gb", "storage_gb"))
    exact = urlsplit(url or "")
    day = re.search(r"\d{4}-\d{2}-\d{2}", ref.get("checked_at") or "")
    if (ref.get("live_offer") is not False or not day or not all(type(v) is int and v > 0 for v in (price, ram, rom))
            or exact.scheme != "https" or exact.hostname != "www.flipkart.com" or "/p/itm" not in exact.path):
        return "सटीक दाम सत्यापित नहीं" if hi else "Exact price not confirmed"
    return (f'{ram}/{rom} GB · {link(url, f"₹{price:,} · Flipkart", retail=True)}<br><small>{day[0]} · '
            + ("पुराना रिकॉर्ड" if hi else "saved record") + "</small>")


def body(rows, hi, title, *, phone_page):
    def l(en, hn):
        return hn if hi else en

    p3_link = "/hi/phones/model-specs/realme-p3/" if hi else P3 + "/specs"
    table_rows = [(
        link(p3_link, "realme P3 5G"),
        link(P3, "IP66 / IP68 / IP69"),
        l("IP testing does not establish drop protection.", "IP टेस्ट गिरने से सुरक्षा नहीं बताता।"),
        f'8/128 GB · Space Silver<br>{link(PRICE, "₹16,999 · Flipkart", retail=True)}<br><small>13 Dec 2026</small>',
    )]
    found = {c["model_key"]: c for c in rows}
    for key in ("vivo|t4x 5g", "nothing|phone 3a", "oneplus|n6 lite"):
        if key not in found:
            continue
        card = found[key]
        name, oem = MODELS[key]
        ph = phone_page(card, hi) or phone_page(card, False) or oem
        note = (l("vivo reports lab shock testing; this is not a drop guarantee.",
                  "vivo ने लैब में झटके का टेस्ट बताया है; गिरने से बचने की गारंटी नहीं।")
                if key == "vivo|t4x 5g" else
                l("No like-for-like drop result established in this check.",
                  "गिरने का बराबरी से तुलना करने लायक टेस्ट नहीं मिला।"))
        table_rows.append((link(ph, name), link(oem, "IP64"), note, saved_price(card, hi)))
    columns = l(("Phone and specs", "Maker’s IP rating", "Drops and shocks", "Dated variant price"),
                ("फ़ोन और स्पेक्स", "कंपनी की IP रेटिंग", "गिरना और झटका", "तारीख़ वाला दाम"))
    thead = "".join(f'<th scope="col">{esc(c)}</th>' for c in columns)
    trs = "".join('<tr><th scope="row">' + r[0] + '</th>' +
                  "".join(f'<td data-label="{esc(c, quote=True)}">{v}</td>' for c, v in zip(columns[1:], r[1:])) +
                  '</tr>' for r in table_rows)
    make_box = l(
        "For a tiled floor, look for a case with raised corners and a grip you can hold one-handed. A screen protector is replaceable; neither makes the phone unbreakable.",
        "टाइल पर अक्सर फ़ोन गिरता है? उभरे कोनों और अच्छी पकड़ वाला कवर देखें। इससे बचाव में मदद मिल सकती है, लेकिन फ़ोन न टूटने की गारंटी नहीं।",
    )
    hero = l(
        "If spills are the main worry, start with the realme P3 5G: the manufacturer lists separate IP66, IP68 and IP69 tests. If drops are the main worry, compare the case and the warranty, not the IP number.",
        "पानी गिरने की चिंता ज़्यादा है तो पहले realme P3 5G देखें: कंपनी ने IP66, IP68 और IP69 के अलग टेस्ट बताए हैं। फ़ोन हाथ से गिरता है तो IP नंबर नहीं, कवर और वारंटी की शर्तें पहले देखें।",
    )
    dated = l("These are dated India listings, not current prices, stock, or checkout totals. Check the same variant, your PIN and any case cost before paying.",
              "ये भारतीय लिस्टिंग में तारीख़ पर दर्ज दाम हैं, आज के दाम या स्टॉक की पुष्टि नहीं। खरीद से पहले वही वेरिएंट, अपना PIN और कवर का खर्च मिलाएँ।")
    box_check = (
        '<p>' + link(P3 + "/specs", "realme India की बॉक्स सूची") +
        ' में P3 5G के साथ कवर और स्क्रीन की प्रोटेक्टिव फ़िल्म दर्ज हैं। अपना पैक मिलाएँ; बेहतर कवर चाहिए या सामान साथ नहीं है, तभी उसका खर्च जोड़ें।</p>'
    ) if hi else ""
    return (
        f'<h1>{esc(title)}</h1><p class="byline">{l("Coupon World editorial research · Reviewed 14 Dec 2026", "Coupon World संपादकीय रिसर्च · जाँच 14 दिसंबर 2026")}</p>'
        f'<section id="answer-quick" class="quick-answer"><h2>{l("Short answer", "सीधा जवाब")}</h2><p>{esc(hero)}</p>'
        f'<p><a href="#answer-compare">{l("Compare the four records", "चारों फ़ोन की तुलना देखें")}</a></p></section>'
        f'<section id="household-protection-check"><h2>{l("What protection do you actually need?", "आपको किससे बचाव चाहिए?")}</h2><ul>'
        f'<li><strong>{l("Spills:", "पानी के छींटे:")}</strong> '
        + l("IP64 covers splashes under stated conditions, not immersion. IP68 immersion and IP69 jet tests measure different things.",
            "IP64 बताई गई परिस्थितियों में छींटों का टेस्ट है, डुबाने का नहीं। IP68 का डुबाव टेस्ट और IP69 का तेज़ धार वाला टेस्ट अलग हैं।")
        + f'</li><li><strong>{l("Drops:", "गिरना:")}</strong> {esc(make_box)}</li>'
        f'<li><strong>{l("After damage:", "खरोंच:")}</strong> '
        + l("An IP rating is not accidental damage cover. Look for liquid and screen-breakage exclusions in writing before buying.",
            "फ़ोन को चाबी या खिलौनों के साथ एक ही जेब में न रखें। स्क्रीन की फ़िल्म पर खरोंच आए तो उसे बदल सकते हैं; फ़िल्म गिरने पर स्क्रीन को टूटने से बचाने की गारंटी नहीं देती।")
        + '</li></ul></section>'
        f'<section id="answer-compare" class="answer-numbers"><h2>{l("Compare protection and the exact variant", "बचाव और सही वेरिएंट की तुलना")}</h2>'
        f'<p>{esc(dated)}</p><div class="table-wrap" tabindex="0" role="region" aria-label="{esc(columns[0])}">'
        f'<table class="answer-glance curated-compare"><thead><tr>{thead}</tr></thead><tbody>{trs}</tbody></table></div></section>'
        f'<div id="answer-faq" class="answer-faq-wrap"><h2>{l("Buyer questions", "खरीदारों के सवाल")}</h2>'
        f'<details><summary>{l("Does IP69 mean I can rinse the phone?", "क्या IP69 वाले फ़ोन को नल के नीचे धो सकते हैं?")}</summary>'
        f'<p>{l("Do not assume that. realme’s stated tests have laboratory limits, and it excludes immersion damage. Do not charge a wet phone.",
                 "ऐसा न मानें। realme के टेस्ट तय लैब परिस्थितियों में हैं और पानी में डूबने से हुआ नुकसान वारंटी में नहीं है। गीले फ़ोन को चार्ज न करें।")}</p></details>'
        f'<details><summary>{l("Is a shock test the same as surviving a drop?", "क्या झटके का टेस्ट गिरने से बचने का प्रमाण है?")}</summary>'
        f'<p>{l("No. vivo describes specified lab conditions. Your case, floor surface and the point of impact can all change the outcome.",
                 "नहीं। vivo ने तय लैब परिस्थितियों का टेस्ट बताया है। कवर, फ़र्श और फ़ोन किस तरफ़ से गिरा, इनसे नतीजा बदल सकता है।")}</p></details></div>'
        f'<section id="answer-checks"><h2>{l("Before you pay", "पैसे देने से पहले")}</h2>'
        f'<p>{l("Add the cost of the exact-model case to the total. Save the seller invoice and read any protection-plan exclusions and claim limit.",
                "IP रेटिंग से एक्सीडेंटल डैमेज कवर नहीं मिलता। बिल रखें और लिखित शर्तों में देखें कि पानी से नुकसान या स्क्रीन टूटना कवर है या नहीं, और कितनी बार क्लेम कर सकते हैं।")}</p>{box_check}</section>'
    )
