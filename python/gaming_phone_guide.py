"""Evidence-first editorial comparison for the existing India ₹30k gaming route."""
from html import escape as esc
import re
from urllib.parse import urlsplit

QUERY="gaming phone under 30000"
REVIEWED="2026-12-10"
K13="https://www.oppo.com/in/smartphones/series-k/k13-turbo/specs/"
P3="https://www.realme.com/in/realme-p3-5g/specs"
POCO="https://www.mi.com/global/product/poco-x7-pro/specs/"
POCO_INDIA_BATTERY="https://www.mi.com/global/support/faq/details/KA-522489/"
LAVA="https://www.lavamobiles.com/smartphones/agni-4"
T4X="https://www.vivo.com/in/products/param/t4x-5g"
P4X="https://www.realme.com/in/realme-p4x-5g/specs"
OPPO_STORE="https://www.reliancedigital.in/product/oppo-k13-turbo-128-gb-8-gb-ram-midnight-maverick-mobile-phone-mecddz-9342567"
P3_STORE="https://www.flipkart.com/realme-p3-5g-space-silver-128-gb/p/itm69060f73d27e8"

# Curated hardware tiers for one buying guide, not a numerical benchmark or a
# site-wide performance formula. Within a tier the row with a fresh exact
# listing is shown first, followed by more recent dated evidence.
PICKS={
 "oppo|k13 turbo":(0,"OPPO K13 Turbo","Dimensity 8450","Arm Mali-G720 MC7","120 Hz AMOLED",7000,80,K13,"Midnight Maverick","mecddz-9342567"),
 "poco|x7 pro":(0,"POCO X7 Pro 5G","Dimensity 8400-Ultra","Arm Mali-G720","120 Hz AMOLED",6550,90,POCO,"Obsidian Black","itm83a82908d7dbb"),
 "lava|agni 4":(1,"Lava Agni 4","Dimensity 8350","Arm Mali-G615 MC6","120 Hz AMOLED",5000,66,LAVA,"Lunar Mist","itm7260ce75eee29"),
 "realme|p3":(2,"realme P3 5G","Snapdragon 6 Gen 4","Qualcomm Adreno","120 Hz AMOLED",6000,45,P3,"Space Silver","itm69060f73d27e8"),
 "vivo|t4x 5g":(2,"vivo T4x 5G","Dimensity 7300","Arm Mali-G615 MC2","120 Hz LCD",6500,44,T4X,"Pronto Purple","itm017656bdd097b"),
}
LIVE_CHECKS={
 "oppo|k13 turbo":(8,128,27999,REVIEWED,"Reliance Digital",OPPO_STORE),
 "poco|x7 pro":(8,256,23999,"2026-12-20","Flipkart","https://www.flipkart.com/poco-x7-pro-5g-obsidian-black-256-gb/p/itm83a82908d7dbb?pid=MOBH7YZ9PPS9ZCNF"),
 "lava|agni 4":(8,256,29999,"2026-12-11","Flipkart","https://www.flipkart.com/lava-agni-4-5g-lunar-mist-256-gb/p/itm7260ce75eee29"),
 "realme|p3":(8,128,16999,REVIEWED,"Flipkart",P3_STORE),
 "vivo|t4x 5g":(8,128,18999,REVIEWED,"Flipkart","https://www.flipkart.com/b/p/itm017656bdd097b"),
}
HI_SPEC_LINKS={
 "oppo|k13 turbo":"/hi/phones/model-specs/oppo-k13-turbo/",
 "lava|agni 4":"/phones/all/#lava-agni-4",
 "realme|p3":"/hi/phones/model-specs/realme-p3/",
}
ALIASES={"poco|x7 pro 5g":"poco|x7 pro", "vivo|t4x":"vivo|t4x 5g"}
REVIEWS={
 "oppo|k13 turbo":("https://www.91mobiles.com/reviews/oppo-k13-turbo-5g-review/",
    "The reviewer reported an average of about 115 FPS over an hour of BGMI on the build they tested. It’s a useful long-session datapoint, not a guaranteed setting today.",
    "BGMI · 60 मिनट। रिव्यूअर का औसत लगभग 115 FPS था; ग्राफ़िक्स प्रीसेट नहीं बताया गया। आज के गेम वर्ज़न में वही विकल्प मिले, यह तय नहीं है।"),
 "poco|x7 pro":("https://www.91mobiles.com/reviews/poco-x7-pro-review/",
    "The review used the 12 GB / 256 GB unit, not the 8 GB variant listed above. It reported a 71 FPS peak in BGMI at Ultra HDR with Wild Boost on, but no average. A separate CPU stress test showed reduced sustained performance. Neither result can be compared directly with the OPPO’s one-hour BGMI average.",
    "BGMI, COD Mobile और Real Racing 3 · अलग-अलग 30 मिनट के सेशन। 12 GB / 256 GB वाली टेस्ट यूनिट में BGMI पर Ultra HDR, Ultra फ़्रेम रेट और Wild Boost के साथ 71 FPS तक पहुँचा; औसत नहीं दिया गया। ऊपर दर्ज दाम 8 GB / 256 GB का है। अलग CPU स्ट्रेस टेस्ट में लंबे भारी लोड पर प्रदर्शन घटा।"),
 "lava|agni 4":("https://www.91mobiles.com/reviews/lava-agni-4-review/",
    "The India review reports stable performance and modest temperature rise in its 30-minute BGMI and COD Mobile sessions. The review’s settings and workload differ from the OPPO test.",
    "BGMI और COD Mobile · 30 मिनट के सेशन। रिव्यू में फ़्रेम रेट स्थिर रहा और तापमान कम बढ़ा। इन दो गेम के ग्राफ़िक्स प्रीसेट रिव्यू में नहीं बताए गए।")
}


def _day(s):
    m=re.search(r"\d{4}-\d{2}-\d{2}",str(s or ""))
    return m[0] if m else ""


def _exact(url, fragment):
    p=urlsplit(str(url or ""))
    return p.scheme=="https" and fragment in p.path and p.hostname in ("www.flipkart.com","www.reliancedigital.in")


def _observation(c):
    k=ALIASES.get(c["model_key"],c["model_key"])
    ref=c.get("research_budget_reference") or {}
    if k not in PICKS:return None
    ram,rom,p=map(ref.get,("ram_gb","storage_gb","reference_price_inr"))
    if not isinstance(ram,int) or not isinstance(rom,int) or ram<8 or rom<128:return None
    if str(ref.get("stock_indication","")).upper() in {"OUT_OF_STOCK","SOLD_OUT","UNAVAILABLE"}:return None
    day=_day(ref.get("checked_at"))
    a=LIVE_CHECKS.get(k)
    if a and a[:2]==(ram,rom) and (not day or day<=a[3]):
        _,_,p,day,store,url=a
    else:
        store,url=ref.get("retailer",""),ref.get("source_url","")
    if not (isinstance(p,int) and 0<p<30000 and day and _exact(url,PICKS[k][-1])):return None
    return k,ram,rom,p,day,store,url


def choose(rows):
    unique={}
    for c in rows:
        obs=_observation(c)
        if not obs:continue
        k,_,_,_,day,_,_=obs
        old=unique.get(k)
        if old is None or day>_observation(old)[4]:
            unique[k]=c
    return [unique[k] for k in sorted(unique,key=lambda k:(PICKS[k][0],-_day_rank(_observation(unique[k])[4]),PICKS[k][1]))]


def _day_rank(day):
    return int(day.replace("-",""))


def _link(url,title, retailer=False):
    rel="sponsored nofollow noopener noreferrer" if retailer else "noopener noreferrer"
    return f'<a href="{esc(url, quote=True)}" rel="{rel}">{esc(title)}</a>'


def _anchor(k):
    return "gaming-"+re.sub(r"[^a-z0-9]+","-",k.lower()).strip("-")


def body(rows,hi,title,phone_page):
    h=int(hi)
    def l(en,hn):return(en,hn)[h]
    present = {obs[0]: obs for row in rows if (obs := _observation(row))}
    if hi:
        quick = (
            '<p>लंबे BGMI या COD Mobile सेशन के लिए पहले चिपसेट, कूलिंग और स्वतंत्र गेमिंग टेस्ट देखें। '
            '144 Hz स्क्रीन का मतलब गेम में 144 FPS नहीं है। कम दाम वाला फ़ोन आपकी गेम सेटिंग संभालता है, '
            'तो ₹20,000 खर्च करना ज़रूरी नहीं।</p>'
        )
    else:
        lead_picks = {
            "oppo|k13 turbo": ("For long BGMI sessions", "a built-in fan and an independent one-hour BGMI test. Check the game’s current FPS menu on the standard Turbo, not the Pro."),
            "poco|x7 pro": ("For more room for games", "256 GB in the listed variant. The linked gaming review tested 12 GB of RAM, not the 8 GB listing below."),
            "realme|p3": ("For lighter gaming on a lower budget", "start here if your game runs at the settings you want. Don’t buy it expecting the same sustained performance as the gaming-first picks."),
        }
        lead = [
            f'<li><strong>{esc(label)}:</strong> {_link("#" + _anchor(k), PICKS[k][1])} '
            f'({present[k][1]}/{present[k][2]} GB) — {esc(reason)}</li>'
            for k, (label, reason) in lead_picks.items() if k in present
        ]
        quick = (
            ('<ul id="gaming-first-picks">' + ''.join(lead) + '</ul>' if lead else '')
            + '<p>Choose for the game and settings you actually use. A 120 or 144 Hz screen does not guarantee '
            'that frame rate in-game. ' + _link("#answer-tests", "See the original game tests and their limits") + '.</p>'
        )
    head=(f'<h1>{esc(title)}</h1><p class="byline">{l("Coupon World editorial research · Reviewed 10 December 2026","Coupon World संपादकीय रिसर्च · 10 दिसंबर 2026")}</p>'
          f'<section class="quick-answer" id="answer-quick"><h2>{l("Short answer","सीधा जवाब")}</h2>{quick}</section>')
    cards=[]
    for k,label,reason in [
        ("oppo|k13 turbo",l("For long sessions","लंबे गेमिंग सेशन के लिए"),l("Built-in fan and Dimensity 8450. Check your game’s current FPS options before buying; this is the standard K13 Turbo, not the Pro.","अंदर लगा कूलिंग फैन और Dimensity 8450। खरीद से पहले अपने गेम की मौजूदा FPS सेटिंग देखें; यह K13 Turbo है, Pro नहीं।")),
        ("poco|x7 pro",l("For 256 GB and fast top-ups","256 GB और तेज़ चार्जिंग के लिए"),l("Dimensity 8400-Ultra and 90 W listed charging. The exact 8/256 GB listing showed ₹23,999; check delivery for your PIN.","Dimensity 8400-Ultra और 90 W चार्जिंग। सटीक 8/256 GB लिस्टिंग में ₹23,999 दिखा; अपने PIN पर डिलीवरी देखें।")),
        ("realme|p3",l("For lighter gaming under ₹20,000","₹20,000 से कम में हल्की गेमिंग के लिए"),l("The 8/128 GB model gives you room for games and a 120 Hz AMOLED screen. It is not an equivalent for long, demanding sessions.","8/128 GB मॉडल में गेम रखने की जगह और 120 Hz AMOLED स्क्रीन है। लंबी, भारी गेमिंग के लिए इसे ऊपर वाले फ़ोनों के बराबर न समझें।")),
    ]:
        if hi and k in present:
            cards.append(f'<article><h3>{esc(label)}</h3><p><a href="#{_anchor(k)}">{esc(PICKS[k][1])}</a></p><p>{esc(reason)}</p></article>')
    labels=[l("Phone / hardware tier","फ़ोन / हार्डवेयर श्रेणी"),l("Chipset and GPU","चिपसेट और GPU"),
            l("Physical RAM / storage","असली RAM / स्टोरेज"),l("Screen","स्क्रीन"),
            l("Battery / wired charging","बैटरी / वायर्ड चार्जिंग"),l("Dated price / exact store","दर्ज दाम / सही स्टोर")]
    tiers=[l("Gaming-first","गेमिंग प्राथमिकता"),l("Performance alternative","परफ़ॉर्मेंस विकल्प"),l("Lower-cost alternatives","कम खर्च वाले विकल्प")]
    trs=[]
    for c in rows:
        k,ram,rom,p,day,store,url=_observation(c)
        tier,name,chip,gpu,screen,batt,watts,oem,colour,_=PICKS[k]
        route=phone_page(c,hi) or phone_page(c,False)
        if hi and not route:
            route=HI_SPEC_LINKS.get(k)
        title_cell=f'<a href="{esc(route)}">{esc(name)}</a>' if route else esc(name)
        maker=_link(oem,l("Maker specs","निर्माता स्पेक्स"))
        if k=="poco|x7 pro":maker+=" · "+_link(POCO_INDIA_BATTERY,l("India battery","भारत की बैटरी"))
        charger_note = ""
        if not hi:
            # Exact India maker pack or the exact variant's retailer box list.
            pack_text, pack_url, is_store = {
                "oppo|k13 turbo": ("Charger included", K13, False),
                "poco|x7 pro": ("90 W charger listed in box", url, True),
                "lava|agni 4": ("Adapter listed in box", url, True),
                "realme|p3": ("45 W adapter included", P3, False),
                "vivo|t4x 5g": ("vivo charger included", T4X, False),
            }[k]
            charger_note = f'<br><small>{_link(pack_url, pack_text, is_store)}</small>'
        cells=(f'{esc(chip)}<br><small>{esc(gpu)}</small>',
               f'{ram} GB / {rom} GB<br><small>{esc(colour)}</small>',esc(screen),
               f'{batt:,} mAh<br>{watts} W{charger_note}',
               f'<strong>₹{p:,}</strong> · {day}<br>{_link(url,store+" ↗",True)}')
        tds="".join(f'<td data-label="{esc(label,quote=True)}">{v}</td>' for label,v in zip(labels[1:],cells))
        trs.append(f'<tr id="{_anchor(k)}"><th scope="row">{title_cell}<br><small>{esc(tiers[tier])}<br>{maker}</small></th>{tds}</tr>')
    caption=l("Hardware tiers and dated exact-variant price observations.","हार्डवेयर श्रेणियाँ और सटीक वेरिएंट के तारीख़ वाले दाम।")
    table=(f'<div class="table-wrap" tabindex="0" role="region" aria-label="{esc(caption)}"><table class="answer-glance student-compare gaming-compare"><caption>{esc(caption)}</caption><thead><tr>'
           +''.join(f'<th scope="col">{esc(x)}</th>' for x in labels)+'</tr></thead><tbody>'+''.join(trs)+'</tbody></table></div>')
    evidence=[]
    for c in rows:
        k=_observation(c)[0]
        if k not in REVIEWS:continue
        source,en,hn=REVIEWS[k]
        evidence.append(f'<li><strong>{esc(PICKS[k][1])}:</strong> {esc((en,hn)[h])} {_link(source,l("Original test","मूल टेस्ट"))}</li>')
    test_check = (
        '<p><strong>दो फ़ोन बराबरी से कैसे मिलाएँ?</strong> अपना गेम और उसका वर्ज़न, '
        'ग्राफ़िक्स सेटिंग और FPS की सीमा एक जैसी रखें। फिर देखें कि 30 मिनट बाद '
        'खेल उतना ही स्मूद है या बीच-बीच में अटकता है। किसी टेस्ट में बस सबसे ऊँचा FPS दिया है, '
        'तो उसे दूसरे फ़ोन के औसत FPS से मत मिलाएँ।</p>'
    ) if hi else (
        '<p id="gaming-comparable-test"><strong>Compare tests you can actually use:</strong> Match the game version, '
        'graphics preset and frame-rate cap. Look for average FPS and frame drops after at least 30 minutes, not '
        'the highest number at the start. If a review reports only peak FPS or tests a different RAM variant, '
        'treat it as context rather than a ranking.</p>'
    )
    methods=l("This editorial shortlist requires a selected gaming-capable platform, at least 8 GB physical RAM, 128 GB internal storage and an exact listing observed below ₹30,000. The 8 GB cutoff is a buying filter, not a game requirement. It puts stronger hardware first; within a tier, fresher dated evidence appears first. No mixed AnTuTu rankings. Prices are not checkout quotes; no stock or delivery PIN is confirmed.",
              "इस शॉर्टलिस्ट के लिए गेमिंग के अनुकूल चुना गया चिपसेट, कम से कम 8 GB असली RAM, 128 GB स्टोरेज और ₹30,000 से कम का तारीख़ वाला सटीक दाम चाहिए। 8 GB हमारी खरीद फ़िल्टर सीमा है, गेम की अनिवार्य शर्त नहीं। पहले मज़बूत हार्डवेयर है; एक श्रेणी में नई कीमत-जाँच पहले है। अलग-अलग AnTuTu टेस्ट मिलाकर रैंक नहीं दिए। आज का दाम, स्टॉक और PIN डिलीवरी सत्यापित नहीं हैं।")
    if not hi:
        by_key = {obs[0]: obs for row in rows if (obs := _observation(row))}
        lava, poco = by_key.get("lava|agni 4"), by_key.get("poco|x7 pro")
        if lava and poco and lava[3] > poco[3]:
            methods += (f" The exact Lava Agni 4 listing was ₹{lava[3]:,} on {lava[4]}, "
                        f"₹{lava[3] - poco[3]:,} more than the dated POCO X7 Pro listing "
                        f"on {poco[4]} for the same 8 GB / 256 GB capacity. "
                        "Compare final prices, including fees, before buying near the budget limit.")
    excluded=l("The realme P4x 5G has a Dimensity 7400 Ultra and a 50 MP main camera, but the matched budget listing here is 6 GB / 128 GB. It misses this guide’s 8 GB cutoff. A 144 Hz panel alone doesn’t make the Dimensity 6300 models gaming-first picks.",
               "realme P4x 5G में Dimensity 7400 Ultra और 50 MP मुख्य कैमरा है, लेकिन यहाँ जाँची गई लिस्टिंग 6 GB / 128 GB की है। इसलिए यह 8 GB वाली शॉर्टलिस्ट में नहीं है। सिर्फ़ 144 Hz स्क्रीन से Dimensity 6300 वाले फ़ोन गेमिंग पिक नहीं बन जाते।")
    p4x_refresh = l("Gadgets 360 found that its P4x review unit stayed at 120 Hz in most uses; check your game’s FPS option instead of assuming 144 FPS.",
                    "Gadgets 360 की टेस्ट यूनिट ज़्यादातर इस्तेमाल में 120 Hz पर रही। 144 FPS मानने के बजाय अपने गेम का FPS विकल्प देखें।")
    p4x_review = "https://www.gadgets360.com/mobiles/reviews/realme-p4x-5g-review-9751238"
    faq=[
      (l("Will 120 Hz give me 120 FPS in BGMI?","क्या 120 Hz से BGMI में 120 FPS मिलेगा?"),
       l("No. Check the FPS option for that exact device and game version. Compare the same graphics preset and a 30-minute run, not a short benchmark.","नहीं। उसी फ़ोन और गेम वर्ज़न में FPS विकल्प देखें। एक ही ग्राफ़िक्स प्रीसेट पर 30 मिनट का टेस्ट मिलाएँ, छोटा बेंचमार्क नहीं।")),
      (l("Do I need 256 GB?","क्या 256 GB ज़रूरी है?"),
       l("128 GB can be enough for one or two titles. Choose 256 GB if you keep several large games, resource packs and screen recordings.","एक-दो गेम के लिए 128 GB काफ़ी हो सकता है। कई बड़े गेम, रिसोर्स पैक और रिकॉर्डिंग रखते हैं तो 256 GB देखें।")),
      (l("Does a cooling fan guarantee more FPS?","क्या कूलिंग फैन से FPS बढ़ना तय है?"),
       l("No. It can help manage heat, but game limits, settings and room temperature matter. Use an independent sustained test before paying extra.","नहीं। फैन गर्मी सँभालने में मदद कर सकता है, लेकिन गेम की सीमा, सेटिंग और कमरे का तापमान मायने रखते हैं। ज़्यादा पैसे देने से पहले स्वतंत्र लंबा टेस्ट देखें।")),
    ]
    choice_cards = (f'<section class="amoled-guide"><h2>गेमिंग की ज़रूरत के हिसाब से चुनें</h2>'
                    f'<div class="amoled-decisions">{"".join(cards)}</div></section>') if hi else ""
    return (head+choice_cards
            +f'<section id="answer-compare" class="answer-numbers"><h2>{l("Compare the gaming shortlist","गेमिंग शॉर्टलिस्ट की तुलना")}</h2><p>{esc(methods)}</p>{table}</section>'
            +f'<section id="answer-tests"><h2>{l("What independent reviewers tested","स्वतंत्र रिव्यू में क्या टेस्ट हुआ")}</h2><ul>{"".join(evidence)}</ul>{test_check}'
            +f'<p>{l("These sessions are not directly comparable. Game builds, presets and temperatures can differ. We did not perform these tests.","ये सेशन सीधे तुलना करने लायक नहीं हैं। गेम बिल्ड, प्रीसेट और तापमान अलग हो सकते हैं। ये टेस्ट हमने नहीं किए।")}</p></section>'
            +f'<section id="answer-checks"><h2>{l("Why some 144 Hz phones aren’t listed","कुछ 144 Hz फ़ोन सूची में क्यों नहीं हैं")}</h2><p>{esc(excluded)} {_link(P4X,l("realme India specs","realme India स्पेक्स"))} {esc(p4x_refresh)} {_link(p4x_review,l("Original display test","मूल डिस्प्ले टेस्ट"))}</p></section>'
            +f'<section class="answer-faq" id="answer-faq"><h2>{l("Gaming FAQs","गेमिंग के सवाल")}</h2>'
            +"".join(f'<details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>' for q,a in faq)
            +'</section>')
