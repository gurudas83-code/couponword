"""Reviewed buyer copy for the December 13 route audit."""
from html import escape

A36 = "https://www.samsung.com/in/smartphones/galaxy-a/galaxy-a36-5g-awesome-black-128gb-sm-a366ezkjins/"
A56 = "https://www.samsung.com/in/smartphones/galaxy-a/galaxy-a56-5g-awesome-lightgray-128gb-sm-a566ezazins/"
SAMSUNG_LAUNCH = "https://news.samsung.com/in/samsung-india-launches-galaxy-a56-5g-galaxy-a36-5g-featuring-awesome-intelligence-all-new-design-and-enhanced-durability"


def questions(items, heading=None):
    content = "".join(f"<details><summary>{escape(q)}</summary><p>{escape(a)}</p></details>" for q, a in items)
    return f"<section><h2>{escape(heading)}</h2>{content}</section>" if heading else content


def fiveg_faq(hi):
    return questions((
        ("क्या चार्जर बॉक्स में मिलता है?", "हर फोन में नहीं। उसी RAM, स्टोरेज और विक्रेता की लिस्टिंग में ‘In the box’ देखें। अधिकतम चार्जिंग वॉट से अडैप्टर मिलने की पुष्टि नहीं होती।"),
        ("छह साल के अपडेट का क्या मतलब है?", "Android/OS अपग्रेड और सुरक्षा अपडेट अलग हैं। निर्माता की भारतीय मॉडल पॉलिसी और समर्थन शुरू होने की तारीख देखें; खरीद की तारीख से छह साल मानकर न चलें।"),
    ) if hi else (
        ("Is a charger included in the box?", "It depends on the model and seller pack. Read the exact listing’s In the box section; the phone’s maximum charging wattage does not confirm which adapter, if any, is included."),
        ("What does six years of updates mean?", "OS upgrades and security updates are separate promises. Check the India model’s policy and when support starts; do not count six years from your purchase date."),
    ))


def samsung_content(hi):
    rows = (
        ("एक जैसा भारतीय वेरिएंट", "8 GB / 128 GB", "8 GB / 128 GB", A36, A56),
        ("प्रोसेसर", "Snapdragon 6 Gen 3", "Exynos 1580", A36, A56),
        ("स्क्रीन", "6.7″ Super AMOLED, 120 Hz", "6.7″ Super AMOLED, 120 Hz", A36, A56),
        ("मुख्य कैमरा", "50 MP, OIS", "50 MP, OIS", A36, A56),
        ("अल्ट्रावाइड कैमरा", "8 MP", "12 MP", SAMSUNG_LAUNCH, SAMSUNG_LAUNCH),
        ("बैटरी (सामान्य क्षमता)", "5,000 mAh", "5,000 mAh", A36, A56),
        ("अधिकतम वायर्ड चार्जिंग", "45 W", "45 W", SAMSUNG_LAUNCH, SAMSUNG_LAUNCH),
        ("Android और सुरक्षा", "6 OS पीढ़ियाँ और 6 साल सुरक्षा", "6 OS पीढ़ियाँ और 6 साल सुरक्षा", SAMSUNG_LAUNCH, SAMSUNG_LAUNCH),
        ("फ्रेम", "इस स्रोत में सामग्री स्पष्ट नहीं", "मेटल फ्रेम", A36, A56),
    ) if hi else (
        ("Matched India configuration", "8 GB / 128 GB", "8 GB / 128 GB", A36, A56),
        ("Processor", "Snapdragon 6 Gen 3", "Exynos 1580", A36, A56),
        ("Display", "6.7-inch Super AMOLED, 120 Hz", "6.7-inch Super AMOLED, 120 Hz", A36, A56),
        ("Main rear camera", "50 MP with OIS", "50 MP with OIS", A36, A56),
        ("Ultrawide camera", "8 MP", "12 MP", SAMSUNG_LAUNCH, SAMSUNG_LAUNCH),
        ("Typical battery", "5,000 mAh", "5,000 mAh", A36, A56),
        ("Maximum wired charging", "45 W", "45 W", SAMSUNG_LAUNCH, SAMSUNG_LAUNCH),
        ("Android and security support", "6 OS generations and 6 years of security updates", "6 OS generations and 6 years of security updates", SAMSUNG_LAUNCH, SAMSUNG_LAUNCH),
        ("Frame", "Material not clear in cited source", "Metal frame", A36, A56),
    )
    cite = "सैमसंग इंडिया" if hi else "Samsung India"
    matrix = "".join(f'<tr><th scope="row">{escape(label)}</th><td>{escape(a)} · <a href="{au}">{cite}</a></td><td>{escape(b)} · <a href="{bu}">{cite}</a></td></tr>'
                     for label,a,b,au,bu in rows)
    note = ("एक जैसे 8/128 GB वेरिएंट के दाम मिलाएँ। Samsung India के इन स्रोतों में UFS संस्करण की पुष्टि नहीं मिली। ये स्पेक्स हैं, कैमरा या बैटरी टेस्ट नहीं।" if hi else
            "Compare prices for the same 8/128 GB configuration. The cited Samsung India records do not confirm a UFS generation. These are specifications, not camera or battery tests.")
    return (f'<section id="answer-compare"><h2>{("एक जैसी मेमोरी पर तुलना" if hi else "Side-by-side India specifications")}</h2><p>{note}</p>'
            '<div class="table-wrap"><table><thead><tr><th scope="col">'
            + ("विशेषता" if hi else "Feature") + '</th><th scope="col">Galaxy A36 5G</th><th scope="col">Galaxy A56 5G</th>'
            f'</tr></thead><tbody>{matrix}</tbody></table></div></section>')


def samsung_faq(hi):
    return questions((
        ("Galaxy A36 और A56 में मुख्य फर्क क्या है?", "A36 में Snapdragon 6 Gen 3 और 8 MP अल्ट्रावाइड है। A56 में Exynos 1580 और 12 MP अल्ट्रावाइड है। केवल मेगापिक्सल से फोटो क्वालिटी तय नहीं होती।"),
        ("क्या दोनों 45 W चार्जिंग और OIS सपोर्ट करते हैं?", "हाँ। दोनों में मुख्य कैमरे पर OIS और अधिकतम 45 W वायर्ड चार्जिंग है। उपयुक्त अडैप्टर और केबल अलग से जाँचें।"),
        ("किसे ज़्यादा अपडेट मिलते हैं?", "Samsung ने दोनों के लिए छह OS पीढ़ियों और छह साल के सुरक्षा अपडेट का वादा किया है। बाकी बचा समय जानने के लिए अपडेट पॉलिसी देखें।"),
    ) if hi else (
        ("What is the main difference between the Galaxy A36 and A56?", "The A36 uses a Snapdragon 6 Gen 3 and an 8 MP ultrawide. The A56 uses an Exynos 1580 and a 12 MP ultrawide. Megapixels alone do not determine photo quality."),
        ("Do both support 45 W charging and OIS?", "Yes. Both have OIS on the main camera and support up to 45 W wired charging. Check the compatible adapter and cable separately."),
        ("Which model gets longer software support?", "Samsung promised six OS generations and six years of security updates for both. Check Samsung’s update policy to see how much coverage is left."),
    ), "आम खरीद सवाल" if hi else "Buyer questions")


def add_hub_links(root):
    for hi in (False, True):
        prefix = "/hi" if hi else ""
        pair = prefix + "/answers/galaxy-a36-vs-galaxy-a56/"
        page = root / (prefix.lstrip("/") + "/compare/index.html").lstrip("/")
        if (root / pair.lstrip("/") / "index.html").is_file():
            s = page.read_text(encoding="utf-8")
            label = "Galaxy A36 5G बनाम A56 5G की पूरी तुलना" if hi else "Read the full Galaxy A36 5G vs A56 5G comparison"
            page.write_text(s.replace("</main>", f'<p><a href="{pair}">{label}</a></p></main>', 1), encoding="utf-8")
    page = root / "guides/index.html"
    s = page.read_text(encoding="utf-8")
    block = """<h2>Choose a phone guide by what matters to you</h2>
<ul>
<li><strong>Battery:</strong> <a href="/seo/battery-mah-vs-real-runtime.html">Battery size versus real runtime</a> <small>· updated 13 December 2026</small></li>
<li><strong>Camera:</strong> <a href="/seo/camera-phone-buying-guide.html">Camera phone buying guide</a> <small>· updated 4 November 2026</small></li>
<li><strong>Gaming:</strong> <a href="/answers/gaming-phone-under-30000/">Gaming phones under ₹30,000</a> <small>· updated 10 December 2026</small></li>
<li><strong>5G:</strong> <a href="/answers/5g-mobile-under-30000/">5G phones under ₹30,000</a> <small>· updated 13 December 2026</small></li>
<li><strong>Budget:</strong> <a href="/phones/under-15000/">Phones under ₹15,000</a> · <a href="/guides/phone-budget-guides/">All phone budget guides</a></li>
</ul>
"""
    token = "<h2>More guides on Coupon World</h2>"
    page.write_text(s.replace(token, block + token, 1), encoding="utf-8")
