"""Publish a small, useful guide hierarchy instead of keyword permutations.

Google does not certify sites through these checks. The contract removes the
identified low-value batches, preserves factual research, and validates actual
URLs, canonicals, disclosure and sitemap membership before publication.
"""
from __future__ import annotations

import html
import json
import re
import shutil
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit, unquote
from xml.etree import ElementTree as ET

from python.page_feedback import markup as feedback_markup

ROOT=Path(__file__).resolve().parents[1]
SITE='https://coupon-world.in'
RETIRED=ROOT/'data/retired_public_routes_20261106.json'
RETAINED_HUBS=('/compare/','/hi/compare/','/phones/under-25000/','/hi/phones/under-25000/')
RETAINED_STATIC_ROUTES=RETAINED_HUBS+('/seo/apple-iphone-17e-512gb-india.html',)
POLICY_SOURCES={
 'Helpful content':'https://developers.google.com/search/docs/fundamentals/creating-helpful-content',
 'Spam policies':'https://developers.google.com/search/docs/essentials/spam-policies',
 'AI-assisted content':'https://developers.google.com/search/docs/fundamentals/using-gen-ai-content',
 'Reviews':'https://developers.google.com/search/docs/specialty/ecommerce/write-high-quality-reviews',
 'Removed URLs':'https://developers.google.com/crawling/docs/troubleshooting/http-status-codes',
 'Structured data':'https://developers.google.com/search/docs/appearance/structured-data/sd-policies',
}

def esc(v):return html.escape(str(v),quote=True)

def route_file(root,route):
    return root/route.lstrip('/')/('index.html' if route.endswith('/') else '')

def doc(path,title,body,hi=False,index=True,description=None):
    alternate=path[3:] if hi else '/hi'+path
    updated='2026-12-11' if 'under-25000' in path else '2026-11-12'
    buyer_assets = '<link rel="stylesheet" href="/assets/under-15000-buyer.css?v=20261211-mobile"><script defer src="/assets/under-15000-buyer.js?v=20261211-dual"></script>' if 'under-25000' in path else ''
    if path == '/hi/phones/under-25000/':
        buyer_assets += (
            '<style>#u25-buyer-guide .cw-u15-choices{grid-template-columns:repeat(2,minmax(0,1fr));align-items:stretch;gap:.85rem}'
            '#u25-buyer-guide .cw-u15-choices>article{margin:0;max-width:none;padding:1rem;border:1px solid #bdddd1;border-radius:.7rem}'
            '#u25-buyer-guide .cw-u15-choices>article p:last-child{margin-bottom:0}'
            '@media(max-width:600px){#u25-buyer-guide .cw-u15-choices{grid-template-columns:minmax(0,1fr)}}</style>'
        )
    schema={'@context':'https://schema.org','@type':'WebPage','name':title,'url':SITE+path,'inLanguage':'hi-IN' if hi else 'en-IN','dateModified':updated}
    feedback=feedback_markup('budget_guide' if 'under-25000' in path else 'comparison_guide', hi)
    return f'''<!doctype html><html lang="{'hi-IN' if hi else 'en-IN'}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{esc(title)} | Coupon World</title><meta name="description" content="{esc(description or (title + ': practical decisions, source-linked facts and clearly explained evidence limits.'))}"><meta name="robots" content="{'index,follow' if index else 'noindex,follow'}"><link rel="canonical" href="{SITE+path}"><link rel="alternate" hreflang="{'hi-IN' if hi else 'en-IN'}" href="{SITE+path}"><link rel="alternate" hreflang="{'en-IN' if hi else 'hi-IN'}" href="{SITE+alternate}"><link rel="stylesheet" href="/assets/phone-guides.css"><link rel="stylesheet" href="/assets/page-feedback.css?v=20261112">{buyer_assets}<style>main{{max-width:960px;margin:2rem auto;padding:1rem}}nav{{display:flex;flex-wrap:wrap;gap:1rem;padding:1rem}}table{{border-collapse:collapse;width:100%}}td,th{{text-align:left;border-bottom:1px solid #d8dfd6;padding:.7rem;vertical-align:top}}.table-wrap{{overflow:auto}}a{{overflow-wrap:anywhere}}h1{{font-size:clamp(1.8rem,4vw,3rem)}}footer{{max-width:960px;margin:2rem auto;padding:1rem}}</style><script async src="https://www.googletagmanager.com/gtag/js?id=G-921WL91ZGW"></script><script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}gtag("js",new Date());gtag("config","G-921WL91ZGW");</script><script defer src="/assets/discovery-analytics.js?v=20261104"></script><script type="application/ld+json">{json.dumps(schema,ensure_ascii=False).replace('<','\\u003c')}</script></head><body><a class="skip" href="#content">{'मुख्य सामग्री पर जाएँ' if hi else 'Skip to content'}</a><header><nav><a href="/">Coupon World</a><a href="{'/hi/guides/phone-budget-guides/' if hi else '/guides/phone-budget-guides/'}">{'ख़रीदारी गाइड' if hi else 'Buying guides'}</a><a href="{'/hi/phones/' if hi else '/phones/'}">{'फोन स्पेसिफिकेशन' if hi else 'Phone specifications'}</a><a href="{alternate}">{'English' if hi else 'हिंदी'}</a></nav></header><main id="content"><h1>{esc(title)}</h1><p>{'Coupon World संपादकीय शोध · गाइड अपडेट' if hi else 'Coupon World editorial research · Guide revised'} {('11 December 2026' if 'under-25000' in path and not hi else '11 दिसंबर 2026' if 'under-25000' in path and hi else '12 नवंबर 2026' if hi else '12 November 2026')}</p>{body}{feedback}</main><script defer src="/assets/page-feedback.js?v=20261112"></script><footer><a href="/guides/about-coupon-world/">{'हमारे बारे में, रिसर्च का तरीका और सुधार' if hi else 'About, research method and corrections'}</a><p>{'दस्तावेज़ी स्रोतों से AI की मदद से तैयार। फोन हाथ से टेस्ट नहीं किए गए; लाइव कीमत, स्टॉक या टेस्ट किए गए विजेता का दावा नहीं है।' if hi else 'Prepared with AI assistance from documented sources. No hands-on testing, live price, stock, or tested overall winner is claimed.'} As an Amazon Associate I earn from qualifying purchases.</p></footer></body></html>'''

def write(root,path,content):
    file=route_file(root,path);file.parent.mkdir(parents=True,exist_ok=True);file.write_text(content,encoding='utf-8')

def evidence_comparison_matrix(root: Path, hi: bool = False) -> str:
    """Show documented A36/A56 facts, retaining source provenance in each cell.

    This is a factual table on the retained guide, not a benchmark or a new
    ranking/offer engine. Require publisher-approved exact model identities.
    """
    from python.phone_research_pages import (
        accepted_specs, eligible, model_title, specification_value,
    )

    catalogue = json.loads((root / "data/mobile_research_catalogue.json").read_text(encoding="utf-8"))
    by_key = {card["model_key"]: card for card in catalogue["model_cards"]}
    models = [
        by_key["samsung|galaxy a36 5g"],
        by_key["samsung|galaxy a56 5g"],
    ]
    if any(not eligible(card) for card in models):
        raise ValueError("Retained comparison guide needs two eligible manufacturer-backed phones")
    documented = [dict(accepted_specs(card)) for card in models]
    keys = (
        ("chipset", "Processor", "प्रोसेसर"),
        ("display_type", "Display technology", "स्क्रीन तकनीक"),
        ("display_inches", "Screen diagonal", "स्क्रीन आकार"),
        ("display_refresh_max_hz", "Maximum refresh rate", "अधिकतम रिफ्रेश रेट"),
        ("rear_main_mp", "Main camera resolution", "मुख्य कैमरा रिज़ॉल्यूशन"),
        ("rear_ultrawide_mp", "Ultrawide camera resolution", "अल्ट्रावाइड कैमरा रिज़ॉल्यूशन"),
        ("front_mp", "Front camera resolution", "फ्रंट कैमरा रिज़ॉल्यूशन"),
        ("battery_mah_typical", "Typical battery capacity", "सामान्य बैटरी क्षमता"),
        ("wired_charging_max_w", "Maximum wired charging", "अधिकतम वायर्ड चार्जिंग"),
        ("launch_android", "Android at launch", "लॉन्च के समय एंड्रॉयड"),
        ("os_upgrade_generations", "Promised OS upgrades", "घोषित OS अपडेट"),
        ("security_support_years", "Promised security support", "घोषित सुरक्षा अपडेट"),
    )
    if sum(all(key in fields for fields in documented) for key, _, _ in keys) < 10:
        raise ValueError("Insufficient comparable verified specifications for the retained guide")

    def cell(key: str, values: dict) -> str:
        item = values.get(key)
        if not item:
            return "<td>" + ("अभी स्रोत उपलब्ध नहीं" if hi else "Source not documented") + "</td>"
        url = str(item["source_url"])
        value = specification_value(key, item)
        if hi:
            # Hindi page: translate the unit word only; the number stays as recorded.
            value = re.sub(r"^(\d+) Android generations$", r"\1 Android पीढ़ियाँ", value)
            value = re.sub(r"^(\d+) years$", r"\1 वर्ष", value)
        source_label = "मूल स्रोत" if hi else "Original source"
        return (
            "<td><strong>" + esc(value) + "</strong> "
            '<a href="' + esc(url) +
            '" rel="nofollow noopener noreferrer" target="_blank">' + source_label +
            "</a></td>"
        )

    rows = "".join(
        "<tr><th scope=\"row\">" + esc(label_hi if hi else label_en) + "</th>" +
        cell(key, documented[0]) + cell(key, documented[1]) + "</tr>"
        for key, label_en, label_hi in keys
    )
    lead = (
        "एक ही पंक्ति में दोनों निर्माता-स्रोतों के तकनीकी तथ्य दिए हैं। "
        "मॉडल-स्तर की जानकारी को सटीक भारतीय RAM/स्टोरेज वेरिएंट की खरीद पुष्टि न मानें। "
        "मेगापिक्सल, बैटरी क्षमता और प्रोसेसर नाम वास्तविक फोटो, गेम FPS या रनटाइम के परीक्षण नहीं हैं।"
        if hi else
        "Twelve facts from the makers' own pages, each with its source beside it. "
        "These model-level facts do not certify a specific India RAM/storage SKU. "
        "Megapixels, capacity and processor names are not independently tested photo quality, sustained FPS or battery runtime."
    )
    title = "मूल स्रोतों के साथ तकनीकी तुलना" if hi else "Side-by-side specifications with manufacturer sources"
    first, second = (esc(model_title(card)) for card in models)
    return (
        '<section id="manufacturer-evidence" aria-labelledby="manufacturer-evidence-title">'
        '<h2 id="manufacturer-evidence-title">' + title + "</h2>"
        "<p>" + lead + "</p>"
        '<div class="table-wrap"><table>'
        "<caption>" + ("प्रत्येक तथ्य के लिए स्रोत उपलब्ध" if hi else "Manufacturer-backed recorded values; check regional SKU applicability") + "</caption>"
        "<thead><tr><th scope=\"col\">" + ("विशेषता" if hi else "Feature") + "</th>"
        '<th scope="col">' + first + '</th><th scope="col">' + second +
        "</th></tr></thead><tbody>" + rows + "</tbody></table></div></section>"
    )


def comparison_guide(root,hi=False):
    path='/hi/compare/' if hi else '/compare/'
    title='दो फोन की उपयोगी तुलना कैसे करें' if hi else 'How to compare two phones for your own needs'
    body=('''<p>पहले दोनों सटीक मॉडल और भौतिक RAM/स्टोरेज तय करें। नाम में Pro, Plus या 5G बदलने पर दूसरा उपकरण हो सकता है। अपने काम—कॉल, फोटो, गेमिंग या पढ़ाई—को प्राथमिकता दें।</p><h2>एक वास्तविक उदाहरण: Galaxy A36 5G और A56 5G</h2><p>निर्माता के रिकॉर्ड में A36 का Snapdragon 6 Gen 3 और A56 का Exynos 1580 अलग हैं। इससे अपने-आप वास्तविक गेमिंग FPS या कैमरा विजेता तय नहीं होता। दोनों के लिए दर्ज 5000 mAh क्षमता और 45 W अधिकतम चार्जिंग समान होने पर भी रनटाइम और चार्जिंग समय की गारंटी समान नहीं है।</p>''' if hi else '''<p>Start with the two exact model names and physical RAM/storage configurations. Pro, Plus and 5G suffixes can identify different devices. Then name the task that matters most: calls, photographs, games or study.</p><h2>A concrete example: Galaxy A36 5G and Galaxy A56 5G</h2><p>The documented A36 Snapdragon 6 Gen 3 and A56 Exynos 1580 are different processors. That difference alone cannot identify a real gaming-FPS or camera winner. Both records list 5000 mAh typical batteries and 45 W maximum wired charging, but equal headline numbers do not guarantee equal runtime or charging duration.</p>''')
    body+=('<p><a href="/hi/phones/samsung-galaxy-a36-5g/">Galaxy A36: स्पेसिफिकेशन के मूल स्रोत</a> · <a href="/hi/phones/samsung-galaxy-a56-5g/">Galaxy A56: स्पेसिफिकेशन के मूल स्रोत</a></p>' if hi else '<p><a href="/phones/samsung-galaxy-a36-5g/">Galaxy A36: original specification sources</a> · <a href="/phones/samsung-galaxy-a56-5g/">Galaxy A56: original specification sources</a></p>')
    body+=evidence_comparison_matrix(root,hi)
    if hi:
        body+='''<h2>तुलना का क्रम</h2><ol><li>भारतीय SKU, भौतिक RAM और स्टोरेज समान संदर्भ में रखें। दूसरे वेरिएंट की कीमत न लें।</li><li>ज़रूरी शर्तें और पसंद अलग-अलग लिखें। OIS ज़रूरी है तो जिस फोन के स्रोत में इसकी पुष्टि न हो, उसे बाहर रखें।</li><li>कैमरे के लिए एक जैसी परिस्थितियों के नमूने, गेमिंग के लिए समान सेटिंग के लंबे सत्र और बैटरी के लिए समान काम का रनटाइम देखें।</li><li>OS पीढ़ियाँ और सुरक्षा अपडेट के वर्ष अलग-अलग मिलाएँ; शेष समर्थन की शुरुआत या अंतिम तारीख भी देखें।</li><li>अंत में उसी वेरिएंट का विक्रेता, वारंटी, अंतिम भुगतान और डिलीवरी जाँचें।</li></ol><h2>क्या निष्कर्ष निकाला जा सकता है?</h2><p>निर्माता की तालिका हार्डवेयर अंतर दिखाती है। समान परीक्षण के बिना कैमरा, FPS या बैटरी का प्रमाणित विजेता नहीं चुना जा सकता। अलग प्रकाश, गेम सेटिंग या रनटाइम पद्धति के स्कोर सीधे न जोड़ें।</p>'''
    else:
        body+='''<h2>A comparison sequence that avoids misleading results</h2><ol><li>Keep the India SKU, physical RAM and storage explicit. Never reuse another memory variant's price.</li><li>Write mandatory conditions separately from preferences. If OIS is a must, leave out any phone whose source does not confirm it.</li><li>For cameras, compare samples in similar conditions. For gaming, compare sustained sessions with the same settings. For battery life, compare the same workload.</li><li>Separate OS generations from security-update years and check the stated support start or end date.</li><li>Finally verify the actual retailer listing, warranty, payable price and delivery for that SKU.</li></ol><h2>What can you conclude?</h2><p>A manufacturer table establishes documented hardware differences. A controlled camera, FPS or endurance winner needs compatible tests. Scores from different lighting, graphics settings or runtime protocols must not be averaged as if they measured the same thing.</p>'''
    body+=('<p><a href="/?q=Galaxy+A36+vs+Galaxy+A56#mobileResearchSearch">इन दोनों मॉडल की तुलना रिसर्च टूल में करें</a></p><p><a href="/hi/seo/compare-phones-exact-variants.html">सटीक वेरिएंट की जाँच-सूची</a> · <a href="/hi/seo/phone-research-evidence-method.html">प्रमाण का तरीका</a></p>' if hi else '<p><a href="/?q=Galaxy+A36+vs+Galaxy+A56#mobileResearchSearch">Compare the two documented models in the existing research tool</a></p><p><a href="/seo/compare-phones-exact-variants.html">Exact-variant checklist</a> · <a href="/seo/phone-research-evidence-method.html">Evidence method</a></p>')
    questions = (
        (("दो अलग चिपसेट की तुलना कैसे करें?", "अपना काम चुनें और उसी गेम या ऐप को समान सेटिंग पर चलाने वाले स्वतंत्र टेस्ट देखें। चिप का नाम अकेले स्पीड या FPS तय नहीं करता।"),
         ("क्या ज़्यादा मेगापिक्सल से फोटो बेहतर आती है?", "ज़रूरी नहीं। सेंसर, लेंस, प्रोसेसिंग और रोशनी भी असर डालते हैं। समान हालत में ली गई तस्वीरें देखें।"),
         ("क्या दोनों फोन की एक जैसी RAM और स्टोरेज चाहिए?", "स्पेक्स अलग हो सकते हैं, लेकिन दाम की तुलना करते समय साफ़ लिखें कि दोनों में कितनी असली RAM और स्टोरेज मिलती है।"))
        if hi else
        (("How do I compare phones with different processors?", "Use independent tests of the same app or game at comparable settings. A chipset name alone does not establish speed or sustained frame rate."),
         ("Does more megapixels mean a better camera?", "No. The sensor, lens, processing and lighting also matter. Look for sample photos taken under comparable conditions."),
         ("Should I compare the same RAM and storage?", "For a fair price comparison, match physical RAM and storage where possible. If the configurations differ, state exactly what each price buys.")))
    body += ('<section><h2>' + ('आम सवाल' if hi else 'Common questions') + '</h2>'
             + ''.join(f'<details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>' for q,a in questions) + '</section>')
    description=('दो फोन की सही तुलना: सटीक मॉडल और RAM/स्टोरेज, Galaxy A36 5G बनाम A56 5G के निर्माता-स्रोत वाले 12 तथ्य, और स्पेसिफिकेशन से क्या पता नहीं चलता।' if hi else
                 'Compare two phones properly: exact model and RAM/storage, 12 maker-sourced facts for Galaxy A36 5G vs A56 5G, and what a spec sheet cannot tell you.')
    return path,doc(path,title,body,hi,description=description)

def budget_guide(root,hi=False):
    path='/hi/phones/under-25000/' if hi else '/phones/under-25000/'
    title='₹25,000 से कम के फोन (2026): सही फोन कैसे चुनें' if hi else 'Phones under ₹25,000 in India (2026): how to choose'
    description=('₹25,000 तक का फोन लेने से पहले क्या देखें: कैमरा, गेमिंग, बैटरी और अपडेट। चार सही भारतीय वेरिएंट, चार्जर, तारीख़ वाली कीमतें और कुल खर्च का कैलकुलेटर।' if hi else
                 'Buying a phone under ₹25,000 in India? Decide what matters (camera, gaming, battery, updates), compare four exact India variants, box chargers, dated prices and total cost.')
    from python.under25_buyer_panel import render
    body=render(hi)
    body+=('''<h2 id="u25-check">खरीद से पहले अंतिम जाँच</h2><p>विक्रेता पर भौतिक RAM/स्टोरेज, भारतीय वारंटी, स्टॉक और पिनकोड की डिलीवरी देखें। बैंक कार्ड, एक्सचेंज और सदस्यता की छूट को बिना शर्त कीमत से अलग रखें। और सस्ते फोन को नज़रअंदाज़ न करें: ₹20,000 का फोन भी आपके काम का हो सकता है।</p>''' if hi else '''<h2 id="u25-check">Before you pay</h2><p>On the store page, confirm the RAM and storage (not “virtual RAM”), India warranty, stock and delivery to your PIN code. Bank card, exchange and membership discounts are conditional, so compare the price without them too. And don’t skip cheaper phones: a ₹20,000 phone may suit you just as well.</p>''')
    body+=('''<h2>आम खरीद सवाल</h2><h3>कैमरा, गेमिंग या बैटरी के लिए किस गाइड से शुरू करें?</h3><p>अपनी प्राथमिकता वाली गाइड खोलें: <a href="/hi/seo/camera-phone-buying-guide.html">कैमरा</a>, <a href="/hi/seo/gaming-phone-buying-guide.html">गेमिंग</a> या <a href="/hi/seo/battery-phone-buying-guide.html">बैटरी</a>। हर गाइड में स्रोत और जो अभी पता नहीं है, दोनों दिखते हैं। हम किसी एक फोन को विजेता नहीं बताते, क्योंकि सभी फोन एक ही लैब टेस्ट से नहीं जाँचे गए।</p><h3>क्या आज की कीमत और स्टॉक सत्यापित हैं?</h3><p>नहीं। दुकान या वेबसाइट पर सही मॉडल, RAM, स्टोरेज, विक्रेता, वारंटी, पिनकोड और अंतिम कीमत खुद जाँचें।</p>''' if hi else '''<h2>Questions people ask before buying</h2><h3>Which guide should I start with for camera, gaming or battery?</h3><p>Open the guide that matches your priority: <a href="/seo/camera-phone-buying-guide.html">camera</a>, <a href="/seo/gaming-phone-buying-guide.html">gaming</a> or <a href="/seo/battery-phone-buying-guide.html">battery</a>. Each guide shows its sources and what is still unknown. We don’t name an overall winner, because no single lab test covers every phone.</p><h3>Are today’s price and stock verified?</h3><p>No. Confirm the exact model, RAM, storage, seller, warranty, postcode and final payable price on the retailer.</p>''')
    body+=('''<h2>अब क्या करें?</h2><ol><li>अपनी प्राथमिकता चुनें: हर काम के लिए, कैमरा, गेमिंग या बैटरी।</li><li>दो या तीन फोन के सही RAM/स्टोरेज वेरिएंट की तुलना करें।</li><li>फिर दुकान या वेबसाइट पर विक्रेता, वारंटी, पिनकोड पर डिलीवरी और चुकाई जाने वाली अंतिम कीमत जाँचें।</li></ol><p><a href="/compare/">तुलना शुरू करें ↗</a> · <a href="/?q=phone+under+25000#mobileResearchSearch">रिसर्च टूल खोलें ↗</a></p>''' if hi else '''<h2>What to do next</h2><ol><li>Choose your priority: overall, camera, gaming or battery.</li><li>Compare the exact RAM/storage variants of two or three models.</li><li>Then check seller, warranty, postcode delivery and final payable price at the retailer.</li></ol><p><a href="/compare/">Start comparing ↗</a> · <a href="/?q=phone+under+25000#mobileResearchSearch">Open research tool ↗</a></p>''')
    body+=('<p><a href="/?q=phone+under+25000#mobileResearchSearch">₹25,000 से कम के फोन रिसर्च करें</a> · <a href="/hi/seo/phone-price-stock-verification.html">पुरानी तारीख़ की कीमत और आज के ऑफर में फ़र्क</a></p>' if hi else '<p><a href="/?q=phone+under+25000#mobileResearchSearch">Research phones below ₹25,000</a> · <a href="/seo/phone-price-stock-verification.html">How dated prices differ from live offers</a></p>')
    return path,doc(path,title,body,hi,description=description)

class Links(HTMLParser):
    def __init__(self,text):super().__init__();self.links=[];self.feed(text)
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag=='a' and a.get('href'):self.links.append(a['href'])

def link_retained_comparison_guide(root):
    """Add crawlable, truthful navigation to the retained EN/HI guide.

    The 100 old pairwise comparison pages are intentionally retired; only the
    two useful guides remain. Generate entry links after those guides exist.
    """
    entries = (
        ("index.html", "/compare/", "Evidence-backed phone comparison guide",
         "Learn how to compare documented India phone variants with original sources."),
        ("phones/index.html", "/compare/", "Evidence-backed phone comparison guide",
         "See source-backed Galaxy A36 and A56 facts, then compare your own exact models."),
        ("hi/phones/index.html", "/hi/compare/", "स्रोत-आधारित फोन तुलना गाइड",
         "Galaxy A36 और A56 के प्रमाण तथा सही भारतीय वेरिएंट चुनने की जाँच-पद्धति देखें।"),
    )
    for relative, href, label, description in entries:
        file = root / relative
        if not file.is_file():
            raise FileNotFoundError("Comparison guide navigation missing source: " + relative)
        page = file.read_text(encoding="utf-8")
        marker = 'id="cw-comparison-guide-entry"'
        if marker in page:
            raise ValueError("Comparison guide navigation was added twice: " + relative)
        if "</main>" not in page:
            raise ValueError("Comparison guide navigation needs main landmark: " + relative)
        section = (
            '<section class="comparison-discovery" id="cw-comparison-guide-entry">'
            '<h2><a href="' + href + '">' + html.escape(label) + '</a></h2>'
            '<p>' + html.escape(description) + '</p></section>'
        )
        file.write_text(page.replace("</main>", section + "</main>", 1), encoding="utf-8")


def apply_policy(destination):
    root=Path(destination)
    # No page-per-query or arbitrary pair/budget permutation publishing.
    for prefix in ('answers','hi/answers','compare','hi/compare','phones/under-25000','hi/phones/under-25000'):
        path=root/prefix
        if path.exists():shutil.rmtree(path)
    for hi in (False,True):
        for renderer in (comparison_guide,budget_guide):
            path,content=renderer(root,hi);write(root,path,content)
    link_retained_comparison_guide(root)
    guides=json.loads((ROOT/'data/phone-guides.json').read_text(encoding='utf-8'))['pages']
    # Two reviewed Top30 research hubs are substantive bilingual editorial resources,
    # not per-model keyword permutations; retain the English hub through cleanup.
    long_tail_mobile_pages = {
        'phones-under-15000.html',
        'mobiles-under-15000-5g.html',
        'best-phone-under-15000-5g.html',
        'mobile-under-10000-to-15000-5g.html',
        'best-5g-phone-under-15000-8gb-ram-256gb-rom.html',
        'phones-under-20000.html',
        'mobiles-under-15000-reliance-digital.html',
        'best-phone-under-15000-in-india.html',
    }
    approved={g['slug']+'.html' for g in guides} | long_tail_mobile_pages | {'india-smartphone-search-demand.html', 'top-30-phone-research-india.html', 'india-30-phone-price-watch.html', 'apple-iphone-17e-512gb-india.html'}
    for file in (root/'seo').glob('*.html'):
        if file.name not in approved:file.unlink()
    # The legacy guide directory must list real reviewed pages, not 50
    # ready-labelled keyword placeholders pointing to missing templates.
    (root/'data/seo-pages.json').write_text(json.dumps([{'slug':g['slug'],'title':g['title'],'metaDescription':g['intro'],'category':'Smartphone','intent':'Research guide','priority':i,'status':'ready'} for i,g in enumerate(guides,1)],ensure_ascii=False,indent=2)+'\n', encoding='utf-8')
    for filename in ('mobile_query_answer_coverage.json',):
        path=root/'data'/filename
        if path.exists():path.unlink()
    # Real 404 status is supplied by GitHub Pages, with no blanket redirect.
    (root/'404.html').write_text('''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex,follow"><title>Page not found | Coupon World</title><style>main{box-sizing:border-box;max-width:760px;margin:0 auto;padding:24px 16px}.cwg-share{display:none!important}</style></head><body><main><h1>Page not found</h1><p>This page is no longer available. Choose a research guide or search for an exact phone.</p><ul><li><a href="/guides/phone-budget-guides/">Phone buying guides</a></li><li><a href="/phones/">Source-linked phone specifications</a></li><li><a href="/#mobileResearchSearch">Search phone research</a></li></ul></main></body></html>''',encoding='utf-8')
    ns='{http://www.sitemaps.org/schemas/sitemap/0.9}'
    ET.register_namespace('',ns[1:-1]);tree=ET.parse(root/'sitemap.xml');sitemap=tree.getroot()
    for node in list(sitemap):
        loc=node.find(ns+'loc');url=urlsplit(loc.text or '') if loc is not None else None
        if url is None:continue
        path=route_file(root,url.path)
        if not path.is_file() or re.search(r'name="robots"\s+content="[^"]*noindex',path.read_text(encoding='utf-8'),re.I):sitemap.remove(node)
    locations={n.text for n in sitemap.iter(ns+'loc')}
    for path in RETAINED_STATIC_ROUTES:
        if SITE+path not in locations:
            item=ET.SubElement(sitemap,ns+'url');ET.SubElement(item,ns+'loc').text=SITE+path
    tree.write(root/'sitemap.xml',encoding='utf-8',xml_declaration=True)
    retired=json.loads(RETIRED.read_text(encoding='utf-8'))['routes']
    for route in retired:
        if route_file(root,route).exists():raise ValueError('Retired page was republished: '+route)
    # Check all retained static internal navigation. A removed page must not
    # remain reachable from an active card, guide, sitemap or language link.
    for page in root.rglob('*.html'):
        text=page.read_text(encoding='utf-8')
        for href in Links(text).links:
            url=urlsplit(href)
            if url.netloc or not url.path.startswith('/'):continue
            if not route_file(root,unquote(url.path)).is_file():raise ValueError(f'Broken internal link {page.relative_to(root)} -> {href}')
    print(f'Publication cleanup: {len(retired)} retired routes absent; retained navigation and sitemap verified')

