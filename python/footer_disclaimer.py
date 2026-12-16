"""One site-wide disclaimer in the footer of every public content page (EN + HI).

Pages state caveats once here instead of repeating them in each section.
"""
from pathlib import Path
import re

MARK = "cw-disclaimer"

EN = (
    '<p class="cw-disclaimer-who">Published by Coupon World, an independent guide for buyers in India. Pages are prepared '
    'with AI help from the linked sources. <a href="/seo/phone-research-evidence-method.html">How we check facts</a> · '
    '<a href="/guides/about-coupon-world/">About us and corrections</a></p>'
    '<p class="cw-disclaimer"><strong>Disclaimer:</strong> Specifications come from each maker\'s '
    "official pages, or from the exact model's Amazon, Flipkart or Croma listing where the maker "
    "does not say. We have not hands-on tested these phones. Saved prices are not live prices or "
    "stock, so check the exact model, RAM/storage, warranty and seller before you buy. IP ratings "
    "are lab tests, not a waterproof guarantee. Store links are searches, not verified offers, and "
    "some are affiliate links: we may earn a small commission at no extra cost to you. As an Amazon "
    "Associate I earn from qualifying purchases.</p>"
)

HI = (
    '<p class="cw-disclaimer-who">यह पेज Coupon World का है, जो भारत के ख़रीदारों के लिए एक स्वतंत्र गाइड है। जानकारी दिए गए '
    'सोर्स से AI की मदद से तैयार की जाती है। <a href="/hi/seo/phone-research-evidence-method.html">हम जानकारी कैसे जाँचते हैं</a> · '
    '<a href="/guides/about-coupon-world/">हमारे बारे में और ग़लती बताएँ</a></p>'
    '<p class="cw-disclaimer"><strong>ज़रूरी बात:</strong> फ़ोन की जानकारी कंपनी की अपनी वेबसाइट से ली गई है। '
    "जो बात कंपनी ने नहीं बताई, वह उसी मॉडल की Amazon, Flipkart या Croma लिस्टिंग से ली है। "
    "हमने ये फ़ोन ख़ुद चलाकर नहीं परखे हैं। यहाँ लिखे पुराने दाम आज की कीमत नहीं हैं, इसलिए ख़रीदने से पहले "
    "सही मॉडल, RAM/स्टोरेज, वारंटी और बेचने वाला ज़रूर देख लें। IP रेटिंग लैब की जाँच है, "
    "इसका मतलब यह नहीं कि फ़ोन पानी में ख़राब नहीं होगा। दुकान वाले लिंक सिर्फ़ खोज के लिए हैं, पक्का ऑफ़र नहीं। "
    "कुछ लिंक से ख़रीदारी होने पर हमें थोड़ा कमीशन मिल सकता है, आपको कोई अतिरिक्त पैसा नहीं देना होता। "
    "As an Amazon Associate I earn from qualifying purchases.</p>"
)

_CANONICAL = re.compile(r'<link rel="canonical"', re.I)
_REFRESH = re.compile(r'<meta[^>]+http-equiv=["\']refresh', re.I)
_HINDI = re.compile(r'<html[^>]+lang="hi', re.I)


def text_for(markup: str) -> str:
    return HI if _HINDI.search(markup) else EN


def inject(output: Path) -> int:
    """Add the disclaimer once to each content page that does not have it yet."""
    count = 0
    for page in sorted(output.rglob("*.html")):
        markup = page.read_text(encoding="utf-8")
        if MARK in markup or not _CANONICAL.search(markup) or _REFRESH.search(markup):
            continue
        block = text_for(markup)
        if "</footer>" in markup:
            head, _, tail = markup.rpartition("</footer>")
            markup = head + block + "</footer>" + tail
        elif "</body>" in markup:
            head, _, tail = markup.rpartition("</body>")
            markup = head + '<footer class="cw-disclaimer-footer">' + block + "</footer></body>" + tail
        else:
            continue
        page.write_text(markup, encoding="utf-8")
        count += 1
    return count
