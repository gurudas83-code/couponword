"""Plain words on finished pages: Hindi for repeated English spec lines, and no shop-floor jargon.

Only whole lines that match a rule are translated, so a figure is never changed
and a sentence is never left half in one language. Text inside tags, scripts and
links' addresses is not touched.
"""
from __future__ import annotations

import html
import re
from pathlib import Path

N = r"[\d.,]+"
CAM = {"main": "मुख्य", "wide": "वाइड", "wide-angle": "वाइड", "ultra-wide": "अल्ट्रावाइड", "ultrawide": "अल्ट्रावाइड", "Ultra Wide": "अल्ट्रावाइड",
       "macro": "मैक्रो", "telephoto": "टेलीफ़ोटो", "periscope": "पेरिस्कोप", "depth": "डेप्थ", "monochrome": "मोनोक्रोम"}
COUNT = {"two": "2", "three": "3", "four": "4", "five": "5", "six": "6", "seven": "7"}
NUM = "((?i:" + "|".join(COUNT) + "))"


def _n(word: str) -> str:
    return COUNT[word.lower()]


def _cameras(m: re.Match) -> str:
    out = m[1]
    for word in sorted(CAM, key=len, reverse=True):
        out = re.sub(rf"(?<![\w-]){re.escape(word)}(?![\w-])", CAM[word], out)
    return re.sub(r",? and ", " और ", out) + " कैमरे"


def _display(m: re.Match) -> str | None:
    size, unit, panel, rest = m[1], m[2], m[3].strip(), m[4]
    if re.search(r"Hz", panel):
        return None
    for old, new in (("flat", "फ़्लैट"), ("flexible", "फ़्लेक्सिबल"), ("curved", "कर्व्ड")):
        panel = re.sub(rf"\b{old}\b", new, panel)
    rates = [int(x) for x in re.findall(r"(\d+)(?:/\d+)?\s?Hz", rest)] + [int(x) for x in re.findall(r"\d+/(\d+)\s?Hz", rest)]
    res = re.search(r"(?:FHD\+|HD\+)?\s?\d{3,4} × \d{3,4}", rest)
    words = f"{size} {'सेमी' if unit == 'cm' else 'इंच'} {panel} डिस्प्ले".replace("  ", " ")
    if rates:
        words += f", {max(rates)} Hz" + (" तक" if "up to" in rest or len(rates) > 1 else "")
    return words + (f", {res[0].strip()} पिक्सेल" if res else "")


HINDI = [(re.compile(rule), out) for rule, out in (
    (rf"((?:\d+ ?MP (?:(?:Sony )?(?:IMX\d+|LYT\d+|LYT-\d+|LYTIA \w+) )?(?:OIS )?(?:3x |2x |5x )?(?:main|wide|wide-angle|ultra-wide|ultrawide|macro|telephoto|periscope|depth|monochrome)(?:, | and |, and )?)+)(?: rear)? cameras", _cameras),
    (rf"({N})(?:-inch|(cm)|-inch)((?: [\w.+\-]+)*?) display with (.*(?:Hz|resolution).*)", lambda m: _display(m) if not re.search(r"nits|peak", m[0]) else None),
    (rf"IP68 and IP69 water and dust resistance", "IP68 और IP69: पानी और धूल से बचाव"),
    (r"IP68-rated splash, water and dust resistance", "IP68: छींटे, पानी और धूल से बचाव"),
    (r"IP65 and IP66 splash, water and dust resistance", "IP65 और IP66: छींटे, पानी और धूल से बचाव"),
    (r"(IP69K?), IP68 and IP66 water and dust resistance", r"\1, IP68 और IP66: पानी और धूल से बचाव"),
    (r"Samsung does not list stereo speaker support", "Samsung ने स्टीरियो स्पीकर नहीं बताए"),
    (r"Built-in rechargeable lithium-ion battery; USB-C charging; MagSafe and Qi2 wireless charging supported", "रिचार्जेबल लिथियम-आयन बैटरी; USB-C चार्जिंग; MagSafe और Qi2 वायरलेस चार्जिंग चलती है"),
    (r"Built-in rechargeable lithium-ion battery; USB-C charging with fast-charge support", "रिचार्जेबल लिथियम-आयन बैटरी; USB-C से फ़ास्ट चार्जिंग"),
    (r"Not supported on the vivo India model", "भारत वाले मॉडल में नहीं है"),
    (r"Not supported, as stated by vivo India", "नहीं है (vivo India के मुताबिक)"),
    (r"Memory-card expansion is not supported, as listed by vivo India", "मेमोरी कार्ड नहीं लगता (vivo India के मुताबिक)"),
    (r"Two physical nano-SIM slots, as listed by vivo India", "2 nano-SIM स्लॉट (vivo India के मुताबिक)"),
    (r"Two physical SIMs are listed for the India model", "भारत वाले मॉडल में 2 SIM लगते हैं"),
    (r"Two physical SIMs, one physical SIM plus eSIM, or dual eSIM are listed for the India model", "भारत वाला मॉडल: 2 SIM, या 1 SIM + eSIM, या 2 eSIM"),
    (r"India: nano-SIM plus eSIM, or dual eSIM where carrier-supported", "भारत में: nano-SIM + eSIM, या 2 eSIM (अगर ऑपरेटर दे)"),
    (r"Plastic composite sheet, as listed by vivo India", "प्लास्टिक कंपोज़िट बैक (vivo India के मुताबिक)"),
    (r"Side(?:-mounted)? fingerprint sensor, as listed by vivo India", "साइड में फ़िंगरप्रिंट सेंसर (vivo India के मुताबिक)"),
    (r"In-display optical(?: fingerprint sensor)?, as listed by vivo India", "स्क्रीन के अंदर ऑप्टिकल फ़िंगरप्रिंट सेंसर (vivo India के मुताबिक)"),
    (r"Dual stereo speakers, as listed by vivo India", "2 स्टीरियो स्पीकर (vivo India के मुताबिक)"),
    (r"Dual stereo speakers on the India model", "भारत वाले मॉडल में 2 स्टीरियो स्पीकर"),
    (rf"({N}) W wired charging, as listed by vivo India", r"\1 W वायर्ड चार्जिंग (vivo India के मुताबिक)"),
    (rf"({N}) mAh typical, as listed by vivo India", r"\1 mAh सामान्य क्षमता (vivo India के मुताबिक)"),
    (rf"({N}) mAh rated, as stated by vivo India", r"\1 mAh रेटेड क्षमता (vivo India के मुताबिक)"),
    (rf"({N}) mAh rated in Apple’s product information sheet for model (A\d+)", r"\1 mAh रेटेड क्षमता, मॉडल \2 (Apple की जानकारी शीट)"),
    (r"(2\.4 (?:GHz )?and 5 GHz) Wi-Fi, as listed by vivo India", "2.4 और 5 GHz Wi-Fi (vivo India के मुताबिक)"),
    (r"Bluetooth ([\d.]+), as listed on the India specification page", r"Bluetooth \1 (भारत वाले पेज के मुताबिक)"),
    (rf"Up to ({N}) Hz, as listed by vivo India", r"\1 Hz तक (vivo India के मुताबिक)"),
    (rf"({N}) nits local peak; not sustained full-screen brightness", r"\1 nits, स्क्रीन के छोटे हिस्से पर; पूरी स्क्रीन की चमक इतनी नहीं रहती"),
    (rf"({N}) nits typical / ({N}) HDR peak / ({N}) outdoor peak; 1 nit minimum", r"सामान्य \1 nits, HDR में \2, धूप में \3; सबसे कम 1 nit"),
    (r"(\d+ GB RAM) / (\d+ GB) storage on ([\w-]+); other India variants may exist", r"\1 / \2 स्टोरेज, मॉडल \3; भारत में दूसरे वर्ज़न भी हो सकते हैं"),
    (r"([\d /]+ GB) across listed India options; extended RAM is not physical RAM", r"भारत में \1 RAM; बढ़ाई हुई RAM असली RAM नहीं है"),
    (r"([\d /]+ GB) in vivo India’s listed configuration options\. Virtual memory is excluded", r"भारत में \1 असली RAM (vivo India); वर्चुअल RAM इसमें नहीं गिनी"),
    (r"([\d/ ]+ GB) (?:across|in) the manufacturer-listed India configurations?", r"भारत में \1 (कंपनी के मुताबिक)"),
    (r"(\d+ GB) or (\d+ GB) physical; (?:virtual|extended) RAM is separate", r"\1 या \2 असली RAM; वर्चुअल RAM अलग है"),
    (rf"({N}) ?mAh battery(?: with|;) ({N}) ?W wired(?: charging)? and ({N}) ?W wireless charging", r"\1 mAh बैटरी, \2 W वायर्ड और \3 W वायरलेस चार्जिंग"),
    (rf"No dedicated rear ultrawide; 50 MP main (?:and|with a) 2 MP bokeh cameras?", "अलग अल्ट्रावाइड कैमरा नहीं; 50 MP मुख्य और 2 MP बोकेह कैमरा"),
    (rf"No dedicated rear ultrawide; 50 MP main (?:and|with a) 2 MP depth camera", "अलग अल्ट्रावाइड कैमरा नहीं; 50 MP मुख्य और 2 MP डेप्थ कैमरा"),
    (r"Not equipped — vivo lists a 50 MP main and a 2 MP bokeh camera", "अल्ट्रावाइड नहीं है; vivo ने 50 MP मुख्य और 2 MP बोकेह कैमरा बताया है"),
    (r"Optical stabilization on the main rear camera", "मुख्य कैमरे में OIS"),
    (rf"{NUM} Android upgrades and {NUM} years of security updates", lambda m: f"{_n(m[1])} Android अपग्रेड और {_n(m[2])} साल security update"),
    (rf"{NUM} generations of OS upgrades and {NUM} years of security updates", lambda m: f"{_n(m[1])} Android अपग्रेड और {_n(m[2])} साल security update"),
    (rf"India model: up to ({N}) hours local video or ({N}) hours streamed video, in Apple testing", r"भारत वाला मॉडल: फ़ोन में रखी वीडियो \1 घंटे या ऑनलाइन वीडियो \2 घंटे तक (Apple का टेस्ट)"),
    (rf"Super Retina XDR display with ProMotion; ({N})-inch all-screen OLED display", r"\1 इंच OLED Super Retina XDR डिस्प्ले, ProMotion के साथ"),
    (rf"Super Retina XDR display; ({N})-inch all-screen OLED display", r"\1 इंच OLED Super Retina XDR डिस्प्ले"),
    (r"NFC reader mode and second-generation Ultra Wideband", "NFC रीडर और दूसरी पीढ़ी का Ultra Wideband"),
    (r"Face ID, LiDAR scanner, barometer, gyroscope, accelerometer, proximity sensor and dual ambient light sensors", "Face ID, LiDAR, बैरोमीटर, जायरोस्कोप, एक्सेलेरोमीटर, प्रॉक्सिमिटी और 2 लाइट सेंसर"),
    (r"Face ID, barometer, gyroscope, accelerometer, proximity sensor and dual ambient light sensors", "Face ID, बैरोमीटर, जायरोस्कोप, एक्सेलेरोमीटर, प्रॉक्सिमिटी और 2 लाइट सेंसर"),
    (r"Aluminium unibody with Ceramic Shield 2 on the front and Ceramic Shield on the back", "एल्युमिनियम बॉडी; आगे Ceramic Shield 2, पीछे Ceramic Shield"),
    (r"No built-in microSD card slot\. The nano-SIM tray is not a storage slot", "microSD कार्ड नहीं लगता; nano-SIM ट्रे स्टोरेज के लिए नहीं है"),
    (r"4K 165 Hz is for compatible PC games and graphics cards; it is not a console frame-rate promise", "4K 165 Hz सिर्फ़ मेल खाते PC गेम और ग्राफ़िक्स कार्ड पर; कंसोल पर इसका वादा नहीं है"),
    (r"4K input up to 144 Hz with a compatible source; VRR and ALLM", "मेल खाते डिवाइस से 4K 144 Hz तक; VRR और ALLM"),
    (r"4K up to 144 Hz VRR; confirm the HDMI port on the India unit", "4K 144 Hz तक VRR; भारत वाले TV में कौन सा HDMI पोर्ट है, जाँच लें"),
    (r"4K at up to 120 Hz with a compatible console or PC and game", "मेल खाते कंसोल या PC और गेम पर 4K 120 Hz तक"),
)]
# Shop-floor words in otherwise plain English pages.
ENGLISH = ((r"\b([Ii])ndia(?:n)? SKUs?\b", r"\1ndia model"), (r"\bregional SKU\b", "regional model"), (r"\bexact SKU\b", "exact version"),
           (r"\bRAM/storage SKU\b", "RAM/storage version"), (r"\bSKU listings\b", "listings of the exact model"),
           (r"\bSKU sheet\b", "model sheet"), (r"\bSKUs\b", "versions"), (r"\bSKU\b", "version"))
SKIP = re.compile(r"(<(script|style|svg|template|textarea)\b.*?</\2>|<[^>]+>)", re.S)


def hindi_line(text: str) -> str | None:
    """The Hindi for one whole English line, or None when no rule covers all of it."""
    line = re.sub(r"\s+", " ", text).strip()
    core = re.sub(r"[.\s·]+$", "", line)
    for rule, out in HINDI:
        if match := rule.fullmatch(core):
            made = out(match) if callable(out) else match.expand(out)
            if made:
                return made + (" ·" if line.endswith("·") else "")
    return None


def convert(page: str, hindi: bool) -> str:
    def text_of(part: str) -> str:
        plain = html.unescape(part)
        if hindi:
            if re.search(r"[a-z]{3}", plain) and not re.search(r"[ऀ-ॿ]", plain) and (made := hindi_line(plain)):
                lead, tail = re.match(r"\s*", part)[0], re.search(r"\s*$", part)[0]
                return lead + html.escape(made, quote=False) + tail
            return part
        for old, new in ENGLISH:
            part = re.sub(old, new, part)
        return part
    out, at = [], 0
    for tag in SKIP.finditer(page):
        out += [text_of(page[at:tag.start()]) if tag.start() > at else "", tag[0]]
        at = tag.end()
    return "".join(out) + page[at:]


def publish(root: Path) -> int:
    changed = 0
    for path in Path(root).rglob("*.html"):
        page = path.read_text(encoding="utf-8")
        new = convert(page, path.relative_to(root).parts[0] == "hi")
        if new != page:
            path.write_text(new, encoding="utf-8")
            changed += 1
    return changed
