"""A direct answer near the top of every page we ask Google to index.

Runs on finished pages. A page that already opens with one is left alone. The
sentences come from what the page itself says: its verdict, its recorded figures
and how they measure against the other phones on the site. Nothing new is claimed.
"""
from __future__ import annotations

import html
import json
import re
from pathlib import Path

from python.phone_fact_pages import _summary, standouts

CSS = '<link rel="stylesheet" href="/assets/cw-page-fixes.css?v=20261229">'
VERDICT = re.compile(r"<p><strong>(?:Verdict|फैसला|फ़ैसला):</strong>\s*(.*?)</p>", re.S)

# Pages that are not about one phone: the answer in words, and where it goes.
AFTER_H1 = re.compile(r"</h1>")
WRITTEN = {
    "/": ("Pick your budget first, then the one thing you will not give up: camera, battery, gaming or long updates. "
          "We compare phones, TVs and earbuds sold in India using maker specifications, and every price shows the day we saw it.",
          re.compile(r'</h1>(?=\s*<div class="hero-search")|</h1>')),
    "/hi/": ("पहले बजट चुनें, फिर वह एक चीज़ जो आपको ज़रूर चाहिए: कैमरा, बैटरी, गेमिंग या लंबे अपडेट। "
             "यहाँ भारत में मिलने वाले फ़ोन, टीवी और ईयरबड्स की तुलना कंपनी के स्पेक्स से होती है, और हर दाम के साथ देखने की तारीख लिखी है।", AFTER_H1),
    "/phones/": ("Fix your budget, then pick the one thing you will not give up: battery, camera, screen or years of updates. "
                 "That usually leaves two or three phones, and you can compare those side by side in the full list.", AFTER_H1),
    "/hi/phones/under-25000/": ("₹25,000 से कम में ज़्यादातर लोगों के लिए Nothing Phone (3a) ठीक है: OIS, 2× ज़ूम लेंस और लॉन्च से 6 साल के सिक्योरिटी अपडेट। "
                                "गेम ज़्यादा खेलते हैं तो POCO X7 Pro लें, और पैसे बचाने हैं तो realme P3 5G देखें।", AFTER_H1),
    "/hi/seo/camera-megapixels-vs-quality.html": ("नहीं, ज़्यादा MP का मतलब अच्छी फ़ोटो नहीं है। MP सिर्फ़ फ़ोटो के पिक्सल की गिनती है। फ़ोटो अच्छी आएगी या नहीं, यह सेंसर, लेंस, OIS और फ़ोन की प्रोसेसिंग से तय होता है। "
                                                  "इसलिए खरीदने से पहले उसी फ़ोन की असली फ़ोटो देखें।", AFTER_H1),
    "/hi/seo/phones-under-50000.html": ("₹50,000 तक के फ़ोन में पहले तय करें कि आपको कैमरा, गेमिंग या बैटरी में से क्या सबसे ज़्यादा चाहिए। फिर उसी RAM और स्टोरेज वाले दो-तीन फ़ोन मिलाएँ। "
                                         "नीचे के दाम पुरानी तारीख के हैं, इसलिए आज का दाम दुकान पर देखें।", AFTER_H1),
    "/seo/camera-megapixels-vs-quality.html": ("No, more megapixels do not mean better photos. They only count the dots in a picture. For photos indoors or at night, "
                                               "look for OIS on the main camera first, then check real sample photos from that exact phone.", AFTER_H1),
    "/seo/phone-charging-watts-vs-time.html": ("No, a bigger watt number does not tell you how many minutes a full charge takes. Phones slow down as the battery fills, "
                                               "and you get the top speed only with the right charger and cable. Compare tested full-charge times instead.", AFTER_H1),
    "/seo/128gb-vs-256gb-phone-storage.html": ("Take 256 GB if you shoot a lot of video, play large games or plan to keep the phone for years, because most phones cannot add storage later. "
                                               "128 GB is enough if you mostly stream and move photos to a computer or the cloud.", AFTER_H1),
    "/answers/phone-for-office-use-under-20000/": ("For office work under ₹20,000, look at the Samsung Galaxy F16 5G first: it has a sharp AMOLED screen and a six-year security promise from launch. "
                                                   "Choose the vivo T4x 5G instead if you travel and want the larger battery.", AFTER_H1),
    "/hi/answers/phone-under-25000-with-amoled-ois-and-8gb-ram/": ("₹25,000 से कम में AMOLED, OIS और 8 GB असली RAM तीनों चाहिए तो realme P3 Pro 5G, POCO X7 Pro और Nothing Phone (3a) देखें। "
                                                                   "ज़्यादा स्टोरेज के लिए POCO X7 Pro लें, और अलग ज़ूम कैमरे के लिए Nothing Phone (3a)।", AFTER_H1),
}


def words(fragment: str) -> int:
    return len(html.unescape(re.sub(r"<[^>]+>", " ", fragment)).split())


def answered(markup: str) -> bool:
    """The same test as scripts/page_seo_ai_audit.py: 25 words in one of the first four paragraphs."""
    body = markup[markup.lower().find("</head>"):]
    at = re.search(r"</h1>", body, re.I)
    after = body[at.end(): at.end() + 6000] if at else body[:6000]
    return any(words(p) >= 25 for p in re.findall(r"(?is)<p\b[^>]*>(.*?)</p>", after)[:4])


def _finish(text: str) -> str:
    text = text.strip()
    return text if text[-1:] in ".।?!" else text + "."


def phone_answer(markup: str, row: dict, phones: list[dict], route: str) -> tuple[str, str]:
    """(answer, the plain figures sentence it already contains)."""
    from python.iqoo_buyer_pages import short_answer

    hi = route.startswith("/hi/")
    figures = _summary(row, hi)
    if reviewed := short_answer(route):
        return html.escape(reviewed), figures
    parts = []
    if verdict := VERDICT.search(markup):
        parts.append(_finish(re.sub(r"<[^>]+>", "", verdict.group(1))))
        parts.append(html.escape(figures))
    else:
        parts.append(html.escape(figures))
        notes = standouts(row, phones)
        parts += [html.escape(notes[kind][0][3 if hi else 2]) for kind in ("good", "weak") if notes[kind]]
    return " ".join(p for p in parts if p), figures


def place(markup: str, answer: str, hi: bool) -> str:
    block = f'<p class="cw-answer"><strong>{"सीधा जवाब:" if hi else "Short answer:"}</strong> {answer}</p>'
    for spot in (r'(?=<dl class="pc-facts)', r'(?=<nav class="pc-nav)', r"(?<=</h1>)"):
        fresh, count = re.subn(spot, lambda _: block, markup, count=1)
        if count:
            return fresh
    raise RuntimeError("No place for the short answer")


# The two iQOO pages answer in the first screen in Hindi too, not only inside a panel.
ALWAYS = tuple(p + r for p in ("", "/hi") for r in ("/phones/iqoo-15/", "/phones/iqoo-neo-9-pro/"))


def publish(root: Path) -> dict:
    phones = json.loads((root / "data/assistant_knowledge.json").read_text("utf-8"))["phones"]
    rows = {p["u"]: p for p in phones if "#" not in p["u"]}
    from python.compact_phone_pages import SAME_PHONE
    for route, (name, known) in SAME_PHONE.items():
        if known in rows:
            rows.setdefault(route, rows[known] | {"n": name, "u": route})
    done, short = {"phones": 0, "other": 0}, []
    for path in sorted(root.rglob("*.html")):
        markup = path.read_text("utf-8")
        robots = re.search(r'<meta\b[^>]*name="robots"[^>]*>', markup)
        if 'http-equiv="refresh"' in markup or (robots and "noindex" in robots.group(0)) or path.name.startswith("google"):
            continue
        route = "/" + path.relative_to(root).as_posix().removesuffix("index.html")
        if route not in WRITTEN and route not in ALWAYS and answered(markup):
            continue
        hi = route.startswith("/hi/")
        if route in WRITTEN:
            text, spot = WRITTEN[route]
            block = f'<p class="cw-answer">{html.escape(text)}</p>'
            fresh, count = spot.subn(lambda m: m.group(0) + block, markup, count=1)
            done["other"] += count
        else:
            row = rows.get(route.removeprefix("/hi") if hi else route)
            if not row or not row.get("s"):
                short.append(route)
                continue
            answer, figures = phone_answer(markup, row, phones, route)
            # The figures sentence is said once, here.
            fresh = re.sub(r'<p class="pf-sum">' + re.escape(html.escape(figures)) + r"</p>", "", markup)
            fresh = re.sub(r'<div class="pf-box">\s*</div>', "", fresh)
            fresh = place(fresh, answer, hi)
            done["phones"] += 1
        if not answered(fresh):
            short.append(route)
        path.write_text(fresh.replace("</head>", CSS + "</head>", 1) if CSS not in fresh else fresh, "utf-8")
    if short:
        # A warning, so that a daily data update never stops a release; test_page_fixes.py fails on it.
        print(f"WARNING: indexable pages still without a direct answer: {short}")
    return done
