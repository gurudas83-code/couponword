"""Reviewed India student buying answer; isolated to the existing ₹18k route."""
from html import escape as esc
import re
from urllib.parse import urlsplit

QUERY = "phone for student under 18000"
REVIEWED = "2026-12-10"
NARZO = "https://www.realme.com/in/realme-narzo-100-lite-5g/specs"
F70E = "https://news.samsung.com/in/samsung-india-unveils-galaxy-f70e-5g-with-showstopper-camera-ultra-smooth-display-premium-leather-finish"
F16 = "https://news.samsung.com/in/samsung-launches-galaxy-f16-5g-with-segment-leading-features-in-india"
F05 = "https://news.samsung.com/in/samsung-launches-galaxy-f05-with-stylish-leather-pattern-design-and-high-resolution-50-mp-dual-camera-in-india"
LAVA = "https://www.fonearena.com/blog/488189/lava-virat-v1-5g-price-specifications-virat-v1.html"
LAVA_BOLD = "https://www.lavamobiles.com/smartphones/bold-n2"
P3 = "https://www.realme.com/in/realme-p3-5g/specs"
A06 = "https://www.samsung.com/in/smartphones/galaxy-a/galaxy-a06-5g-light-gray-64gb-sm-a066bzadins/"
F06 = "https://www.samsung.com/in/smartphones/galaxy-f/galaxy-f06-bahama-blue-64gb-sm-e066bzbdins/"
CMF = "https://in.nothing.tech/products/cmf-phone-1"

# Exact displayed identity + model-shared documented fields. RAM/storage and
# historical price come separately from the row's matched India SKU.
ROWS = {
    "realme|p3": ("realme P3 5G", "5G", "6.67″ FHD+ AMOLED · 2400 × 1080", 6000, 45, 4, P3),
    "samsung|galaxy f16 5g": ("Samsung Galaxy F16 5G", "5G", "6.7″ FHD+ Super AMOLED · 2340 × 1080", 5000, 25, 6, F16),
    "samsung|galaxy f70e 5g": ("Samsung Galaxy F70e 5G", "5G", "6.7″ HD+ PLS LCD · 1600 × 720", 6000, 25, 6, "https://www.samsung.com/in/smartphones/galaxy-f/galaxy-f70e-5g-spotlight-blue-128gb-sm-e076bdbains/"),
    "realme|narzo 100 lite 5g frost": ("realme narzo 100 Lite 5G", "5G", "6.81″ HD+ LCD · 1570 × 720", 7000, 15, None, NARZO),
    "oneplus|n6 lite": ("OnePlus N6 Lite", "4G LTE", "6.75″ HD+ LCD · 1570 × 720", 7000, 15, None, "https://www.oneplus.in/n6-lite/specs"),
    "cmf|phone 1": ("CMF Phone 1", "5G", "6.67″ FHD+ Super AMOLED · 2400 × 1080", 5000, 33, 3, CMF),
    "samsung|galaxy a06 5g light": ("Samsung Galaxy A06 5G", "5G", "6.7″ HD+ PLS LCD · 1600 × 720", 5000, 25, 4, A06),
    "samsung|galaxy f06 5g bahama": ("Samsung Galaxy F06 5G", "5G", "6.7″ HD+ PLS LCD · 1600 × 720", 5000, 25, 4, F06),
    "samsung|galaxy f05": ("Samsung Galaxy F05", "4G LTE", "6.7″ HD+ PLS LCD · 1600 × 720", 5000, 25, 4, "https://www.samsung.com/in/smartphones/galaxy-f/galaxy-f05-blue-64gb-sm-e055fdbdins/"),
    "lava|virat v1 5g": ("Lava Virat V1 5G", "5G", "6.75″ HD+ LCD · 1600 × 720", 6000, None, 2, LAVA),
    "lava|virat v1": ("Lava Virat V1 (4G)", "4G LTE", "6.75″ HD+ · 1600 × 720", 5000, 10, None, LAVA),
    "lava|bold n2": ("Lava Bold N2 (4G)", "4G LTE", "6.75″ HD+ LCD · 1600 × 720", 5000, 10, None, LAVA_BOLD),
}
SHORTLIST = ("realme|p3", "samsung|galaxy f16 5g", "samsung|galaxy f70e 5g", "cmf|phone 1")
CMF_STORE = "https://www.flipkart.com/cmf-nothing-phone-1-5g-blue-128-gb/p/itm56c65493e8ef9"
BOX_SOURCES = {
    "samsung|galaxy f16 5g": "https://www.flipkart.com/samsung-galaxy-f16-5g-blazing-blue-128-gb/p/itm21ffc210450ff",
    "samsung|galaxy f70e 5g": "https://www.flipkart.com/samsung-galaxy-f70e-5g-spotlight-blue-128-gb/p/itmfe8b93b7695f6",
    "cmf|phone 1": CMF,
}
ALIASES = {
    "samsung|galaxy a06 5g": "samsung|galaxy a06 5g light",
    "realme|narzo 100 lite 5g thunder": "realme|narzo 100 lite 5g frost",
}
SUPPORT = {
    "realme|p3": "https://www.fonearena.com/blog/461755/realme-p4-series-realme-p3-series-android-updates-extended.html/amp",
    "samsung|galaxy f70e 5g": F70E, "samsung|galaxy f05": F05,
    "lava|virat v1 5g": "https://www.91mobiles.com/reviews/lava-virat-v1-5g-review/",
}
PRICE = {
    "realme|p3": (16999, REVIEWED, "Flipkart", "https://www.flipkart.com/realme-p3-5g-space-silver-128-gb/p/itm69060f73d27e8", 8, 128, "Space Silver"),
    "samsung|galaxy f16 5g": (12499, REVIEWED, "Reliance Digital", "https://www.reliancedigital.in/product/samsung-galaxy-f16-5g-128-gb-4-gb-ram-vibing-blue-mobile-phone-mdmvux-9303184", 4, 128, "Vibing Blue"),
}
COLOURS = {
    "realme|narzo 100 lite 5g frost": "Frost Silver",
    "oneplus|n6 lite": "Neo Green",
    "samsung|galaxy f70e 5g": "Spotlight Blue",
    "samsung|galaxy a06 5g light": "Light Gray",
    "samsung|galaxy f06 5g bahama": "Bahama Blue",
    "samsung|galaxy f05": "Twilight Blue",
    "cmf|phone 1": "Blue",
    "lava|virat v1 5g": "Arya Blue",
}
# Two saved colours did not match their linked listing. Keep the model specs,
# quarantine the stale quote, and route only to the explicitly labelled SKU.
QUARANTINE = {
    "lava|bold n2": ("Siachen White", "Flipkart", "https://www.flipkart.com/lava-bold-n2-siachen-white-64-gb/p/itm525af7ffb8e2c"),
    "lava|virat v1": ("Himalayan Silver", "Flipkart", "https://www.flipkart.com/lava-virat-v1-himalayan-silver-64-gb/p/itmed225fe6c3db4"),
}


def choose(rows, cards):
    cards_by_key = {c["model_key"]: c for c in cards}
    admitted = {}
    for row in rows:
        k = row["model_key"]
        target = ALIASES.get(k, k)
        wanted = cards_by_key.get(target) if k in ALIASES else row
        if not wanted:
            continue
        ref = wanted.get("research_budget_reference") or {}
        if (isinstance(ref.get("reference_price_inr"), int) and 0 < ref["reference_price_inr"] < 18000
                and ref.get("ram_gb") and ref.get("storage_gb")):
            admitted[target] = wanted
    # This is a study shortlist, not a dump of all saved budget records.
    return [admitted[k] for k in SHORTLIST if k in admitted
            and admitted[k]["research_budget_reference"]["storage_gb"] >= 128
            and (ROWS[k][1] == "5G" or "FHD+" in ROWS[k][2])]


def _link(url, text, sponsored=False):
    if urlsplit(url).scheme != "https":
        return esc(text)
    rel = "sponsored nofollow noopener noreferrer" if sponsored else "noopener noreferrer"
    return f'<a href="{esc(url, quote=True)}" rel="{rel}">{esc(text)}</a>'


def _ref(card):
    key = card["model_key"]
    r = card.get("research_budget_reference") or {}
    ram,storage = r.get("ram_gb"),r.get("storage_gb")
    if key == "cmf|phone 1" and (ram, storage) == (8, 128):
        # The exact variant exists; older saved and launch prices aren't a buy-now quote.
        return None, "", "Flipkart", CMF_STORE, "Blue"
    if key in PRICE:
        p,d,store,u,rr,ss,col = PRICE[key]
        if (ram,storage)==(rr,ss):
            current_date = re.search(r"\d{4}-\d\d-\d\d", str(r.get("checked_at","")))
            if (not current_date or current_date[0] <= d):
                return p,d,store,u,col
    if key in QUARANTINE:
        colour,store,url = QUARANTINE[key]
        return None,"",store,url,colour
    day = re.search(r"\d{4}-\d\d-\d\d", str(r.get("checked_at","")))
    url,retail = r.get("source_url",""),r.get("retailer","")
    # Only exact listing paths; never send store-search/category links as a SKU.
    p = urlsplit(url)
    exact = ((p.hostname == "www.flipkart.com" and ("/p/itm" in p.path or p.path == "/-/p/-" and p.query.startswith("pid=MOB")))
        or (p.hostname == "www.reliancedigital.in" and p.path.startswith("/product/"))
        or (p.hostname == "www.amazon.in" and re.search(r"/dp/[A-Z0-9]{10}(?:/|$)",p.path))
        or (p.hostname == "www.croma.com" and re.search(r"/p/\d+(?:/|$)",p.path)))
    val = r.get("reference_price_inr")
    val = val if day and exact and isinstance(val,int) and 0<val<18000 else None
    return val,day[0] if day else "",retail,url if exact else "",COLOURS.get(key,r.get("color",""))


def _slug(key):
    return "student-" + re.sub(r"[^a-z0-9]+","-",key.lower()).strip("-")


def _fields(card,hi, model_title):
    k = card["model_key"]
    name,network,screen,mAh,watts,years,maker=ROWS.get(k,(model_title(card),None,None,None,None,None,""))
    missing=("सत्यापित नहीं" if hi else "Not verified")
    net=esc(network or missing)
    panel=esc(screen or missing)
    battery=(f"{mAh:,} mAh" if mAh else missing)
    wired=f'{watts} W' if watts else missing
    if k in ("lava|bold n2", "lava|virat v1"):
        wired=("10 W बॉक्स चार्जर" if hi else "10 W in the box")
    if k=="lava|virat v1 5g":
        wired=("10 W बॉक्स चार्जर; अधिकतम इनपुट अपुष्ट" if hi else "10 W in the box; max input unconfirmed")
    elif k=="samsung|galaxy f70e 5g":
        wired=_link(F70E,wired)
    if k in BOX_SOURCES:
        wired += "<br><small>" + _link(BOX_SOURCES[k],
                    "बॉक्स में पावर अडैप्टर नहीं" if hi else "Power adapter not in box") + "</small>"
    term=(f'{years} साल' if hi else f'{years} years') if years else missing
    if k=="lava|virat v1 5g":
        term+=(" · भारत के रिव्यू में बताया" if hi else " · reported in India review")
    if k=="realme|p3":
        term+=(" · संशोधित नीति" if hi else " · revised policy")
    if years and (url:=SUPPORT.get(k,maker)):
        term=_link(url,term)
    return name,net,panel,battery,wired,term,maker


def hindi_storage_check():
    return (
        '<section id="student-storage-check"><h2>128 GB आपके काम के लिए काफ़ी है?</h2>'
        '<ol><li>अपने मौजूदा फ़ोन में <strong>Settings → Storage</strong> खोलें। '
        'ऐप्स, क्लास की रिकॉर्डिंग और डाउनलोड कितना स्टोरेज ले रहे हैं, देखें।</li>'
        '<li>सोचें कि अगली परीक्षा तक कौन-सी रिकॉर्डिंग, PDF और वीडियो फ़ोन में ही रखने हैं। '
        'अगर आप पुराने डाउनलोड हटाते रहते हैं तो 128 GB से शुरू करें। अगर काफ़ी जगह पहले से भर जाती है और '
        'वीडियो हटाने नहीं हैं, तो ज़्यादा स्टोरेज वाला वेरिएंट भी देखें।</li></ol>'
        '<p>128 GB का पूरा हिस्सा फ़ाइलों के लिए खाली नहीं मिलता। '
        '<a href="https://support.google.com/android/answer/7431795/">Android में स्टोरेज देखने की मदद</a>।</p></section>'
    )


def hindi_specs_destination(card, phone_page):
    key = card["model_key"]
    if key == "realme|p3":
        return "/hi/phones/model-specs/realme-p3/"
    if key == "cmf|phone 1":
        return "/phones/under-15000/cmf-phone-1/"
    return phone_page(card, True) or phone_page(card, False) or ROWS[key][-1]


def body(rows, hi, title, model_title, phone_page):
    h=int(hi)
    def l(en,hn):return (en,hn)[h]
    header=(
        f'<h1>{esc(title)}</h1><p class="byline">{l("Coupon World editorial research · Reviewed 10 December 2026","Coupon World संपादकीय रिसर्च · 10 दिसंबर 2026")}</p>'
        f'<section id="answer-quick" class="quick-answer"><h2>{l("Short answer","सीधा जवाब")}</h2>'
        f'<p>{l("For college, start with 128 GB for PDFs, recordings and apps. Pick a higher-resolution screen for small text and check the years of security support left before you pay.","कॉलेज के लिए PDF, रिकॉर्डिंग और ऐप्स रखने को 128 GB से शुरुआत करें। छोटे अक्षरों के लिए ज़्यादा रिज़ॉल्यूशन वाली स्क्रीन और खरीद से पहले बचे हुए सिक्योरिटी अपडेट देखें।")}</p></section>')
    lookup={c["model_key"]: c for c in rows}
    picks=[
        ("realme|p3",l("PDFs, storage and faster top-ups","PDF, स्टोरेज और तेज़ चार्जिंग"),
         l("8 GB / 128 GB, FHD+ AMOLED, 45 W wired. A better fit for dense notes and juggling apps; still check the price for 8 GB, not the cheaper 6 GB listing.","8 GB / 128 GB, FHD+ AMOLED और 45 W वायर्ड। छोटे अक्षर और कई ऐप्स के लिए बेहतर विकल्प; स्टोर पर 8 GB का दाम देखें, सस्ते 6 GB का नहीं।")),
        ("samsung|galaxy f16 5g",l("Longer software support","लंबे सॉफ़्टवेयर अपडेट"),
         l("FHD+ Super AMOLED, 128 GB and a six-year security promise at launch. The checked version has 4 GB RAM. The newer Galaxy F70e also has a six-year launch promise and a bigger battery, but its screen is HD+.","FHD+ Super AMOLED, 128 GB और लॉन्च से छह साल के सिक्योरिटी अपडेट का वादा। जाँचे गए वेरिएंट में 4 GB RAM है। नए Galaxy F70e को भी लॉन्च से छह साल का सपोर्ट और बड़ी बैटरी मिली है, लेकिन उसकी स्क्रीन HD+ है।")),
        ("samsung|galaxy f70e 5g",l("Larger battery with 5G","5G के साथ बड़ी बैटरी"),
         l("6,000 mAh and 128 GB. Choose it over the F16 only if the bigger battery matters more than sharper text; recheck the older store price.","6,000 mAh और 128 GB। F16 की जगह तभी देखें जब बड़ी बैटरी ज़्यादा ज़रूरी हो; स्टोर का पुराना दाम दोबारा जाँचें।")),
        ("cmf|phone 1",l("8 GB RAM and a sharper screen","8 GB RAM और शार्प स्क्रीन"),
         l("8 GB / 128 GB, FHD+ Super AMOLED and 33 W charging. A comparison option, not a confirmed buy under ₹18,000: check the current price, add any adapter cost, and compare the remaining security support.","8 GB / 128 GB, FHD+ Super AMOLED और 33 W चार्जिंग। ₹18,000 के अंदर अभी खरीद की पुष्टि नहीं है। मौजूदा दाम, अडैप्टर का खर्च और बचे हुए सिक्योरिटी अपडेट मिलाएँ।")),
    ]
    decision=""
    for k,label,reason in picks:
        if k not in lookup:continue
        destination = hindi_specs_destination(lookup[k], phone_page) if hi else "#" + _slug(k)
        decision+=f'<article><h3>{esc(label)}</h3><p><a href="{esc(destination, quote=True)}">{esc(ROWS[k][0])}</a></p><p>{esc(reason)}</p></article>'
    head=[l("Phone","फ़ोन"),l("Network","नेटवर्क"),l("Physical RAM / storage","असली RAM / स्टोरेज"),l("Display","डिस्प्ले"),
          l("Battery / wired charging","बैटरी / वायर्ड चार्जिंग"),l("Security support at launch","लॉन्च से सिक्योरिटी सपोर्ट"),l("Exact retailer listing","सही स्टोर लिस्टिंग")]
    trs=[]
    for c in rows:
        k=c["model_key"]; n,net,panel,batt,wired,security,maker=_fields(c,h,model_title)
        v=c.get("research_budget_reference") or {}
        mem=f'{v.get("ram_gb")} GB / {v.get("storage_gb")} GB'
        price,day,store,url,col=_ref(c)
        route=phone_page(c,hi) or phone_page(c,False)
        model=f'<a href="{esc(route)}">{esc(n)}</a>' if route else esc(n)
        if not route and k == "cmf|phone 1":
            route = "/phones/under-15000/cmf-phone-1/"
        if route:
            model = f'<a href="{esc(route)}">{esc(n)}</a>'
            sources = f'<br><small><a href="{esc(route)}">{l("Full India specs","भारत के पूरे स्पेक्स")}</a></small>'
        else:
            sources = f'<br><small>{_link(maker,l("Manufacturer specs","कंपनी के स्पेक्स"))}</small>' if maker else ""
        if hi:
            destination = hindi_specs_destination(c, phone_page)
            model = f'<a href="{esc(destination, quote=True)}">{esc(n)}</a>'
            sources = ""
        exact=_link(url,store+" ↗",True) if url else l("No exact listing verified","सटीक लिस्टिंग सत्यापित नहीं")
        ref=f'₹{price:,} · {day}' if price else l("Price not verified for this SKU","इस वेरिएंट का दाम सत्यापित नहीं")
        if price and day < REVIEWED:
            ref += l(" · Older check", " · पुरानी जाँच")
        if k == "cmf|phone 1":
            ref = l("Current under-budget price not verified","अभी बजट के अंदर का दाम सत्यापित नहीं")
        contents = (
            net, esc(mem) + (f'<br><small>{esc(col)}</small>' if col else ''),
            panel, f'{esc(batt)}<br>{wired}', security, f'{exact}<br><small>{esc(ref)}</small>',
        )
        cells = "".join(f'<td data-label="{esc(label, quote=True)}">{content}</td>'
                        for label, content in zip(head[1:], contents))
        trs.append(f'<tr id="{_slug(k)}"><th scope="row">{model}{sources}</th>{cells}</tr>')
    caption=l("India shortlist: 128 GB or more, plus 5G or FHD+. Not a performance ranking.","भारत की शॉर्टलिस्ट: कम से कम 128 GB और 5G या FHD+। यह प्रदर्शन रैंकिंग नहीं है।")
    table=(f'<div class="table-wrap" tabindex="0" role="region" aria-label="{esc(caption)}"><table class="answer-glance student-compare"><caption>{esc(caption)}</caption><thead><tr>'
           +''.join(f'<th scope="col">{esc(x)}</th>' for x in head)+'</tr></thead><tbody>'+''.join(trs)+'</tbody></table></div>')
    legend=l("The prices are dated retailer observations, not checkout quotes. Stock and delivery at your PIN are not confirmed. Ignore bank and exchange savings when comparing the ₹18,000 cap. A listing can switch colour or memory; match the table before paying.",
             "दाम बताई गई तारीख़ की स्टोर लिस्टिंग से हैं, आज की चेकआउट कीमत नहीं। आपके PIN पर स्टॉक और डिलीवरी सत्यापित नहीं हैं। ₹18,000 के बजट में बैंक या एक्सचेंज छूट अलग रखें। पेमेंट से पहले रंग और RAM/स्टोरेज मिलाएँ।")
    detail=l("More storage helps more than virtual RAM for downloads and recordings. FHD+ is typically sharper for small text; 120 Hz describes scrolling, not sharpness. Update years start at the model’s launch, not the date you buy. A higher wattage does not tell you the measured charging time or what is in the box.",
             "डाउनलोड और रिकॉर्डिंग के लिए ज़्यादा स्टोरेज वर्चुअल RAM से ज़्यादा काम का है। छोटे अक्षर FHD+ पर आम तौर पर साफ़ दिखते हैं; 120 Hz स्क्रॉलिंग है, शार्पनेस नहीं। अपडेट की अवधि लॉन्च से गिनें, खरीद से नहीं। वॉटेज से चार्जिंग का असली समय या बॉक्स में मिला चार्जर तय नहीं होता।")
    return (header+(hindi_storage_check() if hi else '')+f'<section class="amoled-guide"><h2>{l("What to check first, by student need","अपनी ज़रूरत के हिसाब से पहले क्या देखें")}</h2>'
            f'<div class="amoled-decisions">{decision}</div></section><section class="answer-numbers" id="answer-compare"><h2>{l("Compare the India variants","भारत के वेरिएंट की तुलना")}</h2>'
            f'<p>{esc(legend)}</p>{table}</section><section id="answer-checks"><h2>{l("Before you pay","पैसे देने से पहले")}</h2><p>{esc(detail)}</p>'
            f'<p>{l("We did not hands-on test these phones. Compare the exact variant and the total with any charger you need.","हमने इन फ़ोन का हाथ से टेस्ट नहीं किया। सही वेरिएंट और ज़रूरत हो तो चार्जर जोड़कर कुल कीमत मिलाएँ।")}</p></section>')
