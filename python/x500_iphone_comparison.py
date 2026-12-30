"""Publish source-linked vivo X500 Pro and iPhone 18 Pro research pages."""
from __future__ import annotations

import html
import json
from pathlib import Path
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
SITE = "https://coupon-world.in"
CHECKED = "2026-12-04"

VIVO_URL = "https://www.vivo.com/in/products/x500-pro"
VIVO_PARAM = "https://www.vivo.com/in/products/param/x500-pro"
VIVO_STORE = "https://shop.vivo.com/in/product/10383?skuId=19635"
VIVO_NEWS = "https://vivonewsroom.in/press-release/vivo-x500-series-with-advanced-motion-imaging-capabilities-and-originos-7-now-on-sale-with-no-cost-emi-and-exchange-offers/"
APPLE_URL = "https://www.apple.com/in/iphone-18-pro/"
APPLE_SPECS = "https://www.apple.com/in/iphone-18-pro/specs/"
APPLE_STORE = "https://www.apple.com/in/shop/buy-iphone/iphone-18-pro"
APPLE_PRO_256_SILVER = APPLE_STORE + "/6.3%22-display-256gb-silver"
APPLE_PRO_PRICE_LABEL = "₹1,64,900"
APPLE_PRO_PRICE_CHECKED = "10 December 2026"


def e(value: object) -> str:
    return html.escape(str(value), quote=True)


STYLE = """<style>
body{margin:0;background:#f5f8fc;color:#172033;font:16px/1.6 system-ui,-apple-system,"Segoe UI",sans-serif}
.wrap{max-width:1120px;margin:auto;padding:22px}.top{background:#102a43;color:#fff}.top a{color:#fff;text-decoration:none;font-weight:800}
.crumb{color:#667085;margin:12px 0 20px}.hero,section,.verdict{background:#fff;border:1px solid #dce4ee;border-radius:18px;padding:24px;margin:18px 0;box-shadow:0 8px 28px #1d355710}
h1{font-size:clamp(30px,5vw,54px);line-height:1.08;margin:12px 0}h2{color:#102a43;margin-top:0}
.badge{display:inline-block;background:#e9f2ff;color:#174a7e;border-radius:999px;padding:4px 11px;font-weight:800;font-size:13px}
.price{font-size:30px;font-weight:900;color:#0f4c81}.notice{padding:12px 14px;background:#fff7e8;border:1px solid #f5d490;border-radius:12px}
.cta{display:inline-block;padding:11px 16px;background:#f26722;color:#fff;text-decoration:none;border-radius:10px;font-weight:800;margin:4px 6px 4px 0}
.facts{width:100%;border-collapse:collapse}.facts th,.facts td{padding:11px;text-align:left;vertical-align:top;border-top:1px solid #e5e9f0}.facts th{width:26%;color:#475467}
.grid{display:grid;grid-template-columns:1fr 1fr;gap:18px}.good{border-left:5px solid #16803c;background:#effaf2;padding:14px}.caution{border-left:5px solid #d97706;background:#fff8e8;padding:14px}
.compare{overflow-x:auto}.compare table{min-width:780px}.compare th:nth-child(2){background:#f1f8ff}.compare th:nth-child(3){background:#f7f4ff}
small,.fine{color:#667085;font-size:13px}@media(max-width:700px){.wrap{padding:14px}.hero,section,.verdict{padding:18px}.grid{grid-template-columns:1fr}.facts th{width:34%}}
</style>"""


def page(title: str, description: str, canonical: str, body: str, schema: dict, *, hi: bool = False, twin: tuple[str, str] | None = None) -> str:
    """One flagship page. twin is its (English, Hindi) address pair when both exist."""
    home = SITE + ("/hi" if hi else "")
    alternates = "" if not twin else "".join(
        f'<link rel="alternate" hreflang="{lang}" href="{SITE + route}">' for lang, route in (("en-IN", twin[0]), ("hi-IN", twin[1]), ("x-default", twin[0])))
    menu, note = (("फ़ोन", "तुलना"), "स्पेक्स के साथ उनका स्रोत जुड़ा है; दाम और स्टॉक बदल सकते हैं।") if hi else (("Phones", "Compare"), "Source-linked research; prices and availability can change.")
    phones = f"{home}/phones/all/" if hi else f"{SITE}/phones/"
    return f"""<!doctype html><html lang="{"hi-IN" if hi else "en-IN"}"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title><meta name="description" content="{e(description)}">
<meta name="robots" content="index,follow"><link rel="canonical" href="{e(canonical)}">{alternates}
<link rel="stylesheet" href="/assets/cw-spec-sheet.css?v=20261228">
<script type="application/ld+json">{json.dumps(schema, ensure_ascii=False, separators=(",", ":"))}</script>{STYLE}</head>
<body><header class="top"><div class="wrap"><a href="{home}/">Coupon World</a> · <a href="{phones}">{menu[0]}</a> · <a href="{home}/compare/">{menu[1]}</a></div></header>
<main class="wrap">{body}</main><footer class="wrap"><p><a href="{home}/">Coupon World</a> · {note}</p></footer></body></html>"""


def vivo_page(destination: Path) -> str:
    route = "/phones/vivo-x500-pro/"
    facts = [
        ("India variant and price", "12GB RAM + 256GB storage; ₹1,49,999 on vivo India e-store"),
        ("Display", "6.36-inch LTPO ZEISS Master Color display; 1216×2660; up to 144Hz adaptive refresh; 459 ppi"),
        ("Peak brightness", "6,000 nits local peak; 2,000 nits global peak (vivo lab claims)"),
        ("Processor", "MediaTek Dimensity 9600 Pro; 2nm process"),
        ("GPU", "Arm G2-Ultra NX, as listed by MediaTek for the Dimensity 9600 Pro"),
        ("Memory / storage", "12GB LPDDR5X Ultra + 256GB UFS 4.1"),
        ("Rear cameras", "50MP ZEISS TrueDynamic main, 64MP ZEISS APO telephoto with AF/OIS, 50MP ZEISS ultra-wide with AF"),
        ("Video", "Native 4K 240fps cinematic slow motion; 4K 120fps telephoto tracking video"),
        ("Front camera", "50 MP autofocus, f/2.0 (vivo India)"),
        ("Battery / charging", "6,510mAh typical; 90W wired FlashCharge + 40W wireless FlashCharge"),
        ("Software", "OriginOS 7 based on Android 17; vivo announces 5 OS upgrades and 7 years of security updates"),
        ("Durability", "IP68 and IP69 under controlled laboratory conditions; liquid damage is not covered by warranty"),
        ("Dimensions / weight", "151.78 × 71.92 × 7.95 mm, 192 g (Eternal Black); 151.78 × 71.92 × 8.12 mm, 197 g (Apex Orange). Weights exclude protective display film."),
        ('Rated battery capacity', '6,305 mAh minimum rated (6,510 mAh typical); vivo India lists both figures.'),
        ('Storage expansion', 'A memory card slot is not supported.'),
        ('Build and fingerprint', 'Glass fibre back on Eternal Black; glass back on Apex Orange. 3D ultrasonic single-point fingerprint reader.'),
        ('SIM and cellular slots', 'Two physical nano-SIMs (SIM 1 + SIM 2).'),
        ('Wireless and positioning', '2.4, 5 and 6 GHz Wi-Fi hardware; 6 GHz use depends on local rules. Bluetooth 6.0; NFC; dual-frequency GPS (L1 + L5).'),
        ('USB and accessories', 'USB-C with USB 3.2 data (generation not specified by vivo India); USB OTG supported.'),
        ("Colours", "Eternal Black and Apex Orange"),
        ("Telephoto extender", "200mm-equivalent vivo ZEISS Telephoto Extender Gen 2 supported; accessory sold separately"),
        ("Availability", "India sale from 3 December 2026 through vivo e-store, Flipkart, Amazon and retail partners"),
    ]
    from python.spec_sheet import render as render_spec_sheet
    spec_entries = [{"key": "", "label": k, "value": v} for k, v in facts]
    spec_entries.append({"key": "positioning", "label": "Other navigation systems",
                         "value": "BeiDou, GLONASS, Galileo, QZSS and NavIC; A-GPS, cellular and Wi-Fi positioning.",
                         "source": VIVO_PARAM, "source_label": "vivo India specifications"})
    sheet = render_spec_sheet(spec_entries)
    body = f"""<p class="crumb"><a href="{SITE}/">Home</a> › Phones › vivo X500 Pro</p>
<article class="hero"><span class="badge">Official India model · Research checked {CHECKED}</span>
<h1>vivo X500 Pro Price in India and Full Specifications</h1>
<p><strong>12GB + 256GB · Eternal Black / Apex Orange</strong></p><div class="price">₹1,49,999</div>
<p class="notice">Official vivo India e-store price for the listed India variant. This is not a live retailer deal or a guaranteed final payable price.</p>
<a class="cta" href="{VIVO_STORE}" target="_blank" rel="nofollow sponsored noopener">View on vivo India e-Store ↗</a>
<a class="cta" href="{VIVO_URL}" target="_blank" rel="nofollow noopener">Manufacturer page ↗</a></article>
<section id="buyer-verdict" class="verdict"><h2>Who should buy the vivo X500 Pro?</h2>
<p><strong>Consider it if you want a dedicated 64 MP stabilized telephoto in a more compact phone.</strong> The 6.36-inch display and 192 g Eternal Black finish are the clearest trade-offs against the larger X200 Pro. vivo lists 197 g for Apex Orange; both weights exclude protective film.</p>
<h3>Which India variant?</h3><p>vivo India lists 12 GB + 256 GB, with no microSD expansion. Check that 256 GB suits your video use before choosing between the two finishes.</p>
<h3 id="buyer-comparison">vivo X500 Pro vs X200 Pro and X500 Pro Max</h3>
<p>The <a href="/phones/vivo-x200-pro/">X200 Pro</a> lists a 6.78-inch screen, a 200 MP stabilized telephoto with 3.7× optical zoom and a 16 GB + 512 GB India configuration. The <a href="/phones/new-india-mobiles/vivo-x500-pro-max/">X500 Pro Max</a> also lists a separate 200 MP telephoto. The compact X500 Pro's built-in telephoto is 64 MP, not 200 MP. Megapixels alone don't establish photo quality.</p>
<details><summary>Does the India box include the telephoto extender?</summary><p>No. The compatible 200mm-equivalent extender is sold separately. It does not change the resolution of the built-in telephoto sensor.</p></details>
<p><a href="{VIVO_PARAM}">vivo India X500 Pro specifications</a> · <a href="https://www.vivo.com/in/products/param/x200-pro">vivo India X200 Pro specifications</a> · <a href="https://www.vivo.com/in/products/param/x500-pro-max">vivo India X500 Pro Max specifications</a></p></section>
<section><h2>vivo X500 Pro technical specifications</h2>{sheet}</section>
<section><h2>Official vivo sources</h2><ul><li><a href="{VIVO_PARAM}" target="_blank" rel="nofollow noopener">vivo India parameter/specification page ↗</a></li><li><a href="https://www.mediatek.com/products/smartphones/mediatek-dimensity-9600-pro" target="_blank" rel="nofollow noopener">MediaTek Dimensity 9600 Pro GPU specifications ↗</a></li><li><a href="{VIVO_URL}" target="_blank" rel="nofollow noopener">vivo India X500 Pro product page ↗</a></li><li><a href="{VIVO_STORE}" target="_blank" rel="nofollow sponsored noopener">vivo India e-Store listing ↗</a></li><li><a href="{VIVO_NEWS}" target="_blank" rel="nofollow noopener">vivo India sale announcement ↗</a></li></ul></section>
<p><a href="{SITE}/compare/vivo-x500-pro-vs-iphone-18-pro/">Compare vivo X500 Pro vs iPhone 18 Pro ↗</a></p>"""
    # Editorial model guide: no verified Offer, Review or AggregateRating.
    schema = {"@context": "https://schema.org", "@type": "WebPage", "name": "vivo X500 Pro",
              "description": "India specifications and dated store price for the vivo X500 Pro.",
              "url": SITE + route}
    return page("vivo X500 Pro Price in India & Full Specifications | Coupon World", "vivo X500 Pro India price ₹1,49,999, camera, ZEISS telephoto, display, battery, charging, OriginOS 7 and official manufacturer sources.", SITE + route, body, schema)


def iphone_page(destination: Path) -> str:
    route = "/phones/iphone-18-pro/"
    facts = [
        ("India price", f"{APPLE_PRO_PRICE_LABEL} for 256GB Silver on Apple India; 512GB, 1TB and 2TB also listed"),
        ("Display", "6.3-inch Super Retina XDR OLED; 2622×1206 at 460 ppi; ProMotion up to 120Hz"),
        ("Brightness", "1,000 nits typical; 1,600 nits HDR peak; 3,000 nits outdoor peak; 1 nit minimum"),
        ("Processor", "Apple A20 Pro; 6-core CPU, 7-core GPU with Neural Accelerators, dual 16-core Neural Engine"),
        ("Rear cameras", "48MP Fusion main with variable aperture, 48MP Fusion ultra-wide, 48MP Fusion telephoto with 4x/8x optical-quality views"),
        ("Video", "Fusion Main: up to 4K Dolby Vision at 120 fps; external ProRes up to 4K/120; slow motion up to 1080p/240; Apple Log 2"),
        ("Front camera", "18MP Center Stage camera with autofocus; 4K Dolby Vision video"),
        ("Battery", "Up to 34 hours local video / 31 hours streamed in Apple testing"),
        ("Charging", "Up to 50% in about 15 min via USB-C with a 60 W or higher adapter that supports Adjustable Voltage Supply (Apple test; not the phone’s maximum input); MagSafe up to 50% in 30 min with a 35 W or higher adapter"),
        ("Wireless charging maximum", "Up to 25 W with compatible MagSafe or Qi2 equipment. This is the listed wireless input ceiling, not the adapter rating used in Apple’s charge-time test."),
        ("Software", "iOS 27 with Apple Intelligence and Siri AI features"),
        ("Durability", "IP68; up to 6m for 30 minutes under IEC 60529 controlled testing"),
        ("Dimensions / weight", "150.0 × 71.9 × 8.75mm; 211g"),
        ("Connectivity", "5G, Wi‑Fi 7 (2×2 MIMO), Bluetooth 6; NFC reader mode and second-generation Ultra Wideband"),
        ("Rated battery capacity", "4,056 mAh rated for model A3714 in Apple’s product information sheet. This is distinct from rated video runtime."),
        ("Satellite positioning", "Dual-frequency GPS with GPS, GLONASS, Galileo, QZSS, BeiDou and NavIC."),
        ("Biometrics and sensors", "Face ID, LiDAR scanner, barometer, gyroscope, accelerometer, proximity sensor and dual ambient light sensors."),
        ("Audio playback", "Spatial Audio playback; listed formats include Dolby Atmos."),
        ("SIM / eSIM", "India: nano-SIM plus eSIM, or dual eSIM; carrier support required"),
        ("USB / connector", "USB-C charging, DisplayPort and USB 3 data up to 10 Gb/s"),
        ("Enclosure", "Aluminium unibody; Ceramic Shield 2 front and Ceramic Shield back"),
        ("Colours", "Burgundy, Glacier, Silver and Black"),
        ("Availability", "Apple India says available from 18 September 2026"),
    ]
    from python.spec_sheet import render as render_spec_sheet
    exact_sources = {
        "Rated battery capacity": "https://regulatoryinfo.apple.com/cwt/api/ext/file?fileId=energyLabels%2FA3714_V1%2FA3714%2FA3714_PIS_LotX_EU_English.pdf",
        "Satellite positioning": APPLE_SPECS,
        "Biometrics and sensors": APPLE_SPECS,
        "Audio playback": APPLE_SPECS,
        "Wireless charging maximum": APPLE_SPECS,
    }
    # A charge-time reference is not the handset's maximum wired input wattage.
    sheet = render_spec_sheet([
        {"key": "charging_description" if k == "Charging" else "",
         "label": k, "value": v, "source": APPLE_SPECS if k == "Charging" else exact_sources.get(k)}
        for k, v in facts
    ])
    body = f"""<p class="crumb"><a href="{SITE}/">Home</a> › Phones › iPhone 18 Pro</p>
<article class="hero"><span class="badge">Official Apple India model · Research checked {CHECKED}</span>
<h1>iPhone 18 Pro Price in India and Full Specifications</h1>
<p><strong>256GB / 512GB / 1TB / 2TB · Burgundy, Glacier, Silver, Black</strong></p><div class="price">{APPLE_PRO_PRICE_LABEL}</div>
<p class="notice">Apple India listed price for iPhone 18 Pro, 256 GB, Silver (checked {APPLE_PRO_PRICE_CHECKED}). Delivery and final checkout price can vary.</p>
<a class="cta" href="{APPLE_PRO_256_SILVER}" target="_blank" rel="nofollow noopener">View this variant on Apple India Store ↗</a>
<a class="cta" href="{APPLE_URL}" target="_blank" rel="nofollow noopener">Manufacturer page ↗</a></article>
<section id="buyer-comparison"><h2>Compare before buying</h2><ul>
<li><strong>iPhone 18 Pro:</strong> Choose it if you specifically want a 48 MP main camera with four aperture settings. Its separate telephoto is 4×; 8× is an optical-quality mode from that camera. <a href="{APPLE_SPECS}">Apple India specifications</a>.</li>
<li><strong><a href="/phones/apple-iphone-17-pro/">iPhone 17 Pro</a>:</strong> Compare if you already have it or find it at a lower exact-variant price. It has a 6.3-inch ProMotion display and a separate 4× camera too, but Apple does not list variable aperture on its main camera. <a href="https://support.apple.com/en-in/125090">Apple specifications</a>.</li>
</ul></section>
<section id="buyer-variants"><h2>Choose a storage size</h2><ul><li><strong>256 GB or 512 GB:</strong> Choose based on the space your current photos, apps and downloads use.</li><li><strong>1 TB or 2 TB:</strong> Consider these if you want to keep large video projects or an offline library on the phone. Apple lists these capacities, not guaranteed stock.</li></ul>
<p><a href="{APPLE_SPECS}">Check Apple’s India specification sheet</a>.</p></section>
<section><h2>iPhone 18 Pro technical specifications</h2>{sheet}</section>
<section id="buyer-faq"><h2>Buyer FAQ</h2>
<details><summary>What does variable aperture change?</summary><p>The main camera can change the size of its opening. Apple lists four settings from ƒ/1.48 to ƒ/4.0. This is a camera specification, not a comparison of image quality. <a href="{APPLE_SPECS}">Apple India specifications</a>.</p></details>
<details><summary>Is 8× a separate physical camera?</summary><p>No. Apple lists a 4× dedicated telephoto and 8× optical-quality framing from that camera. <a href="{APPLE_SPECS}">Apple India specifications</a>.</p></details>
</section>
<section><h2>Who should choose the iPhone 18 Pro?</h2><div class="grid"><div class="good"><h3>Choose iPhone if you want</h3><ul><li>Consistent pro video, ProRes and Apple ecosystem integration</li><li>Long-term iOS support and Apple Intelligence features</li><li>Compact 6.3-inch flagship with strong camera versatility</li><li>Apple Store service, resale ecosystem and accessories</li></ul></div><div class="caution"><h3>Check before buying</h3><ul><li>Apple’s consumer specification page reports runtime; the model A3714 regulatory sheet separately declares the rated battery capacity.</li><li>Charging adapter is sold separately.</li><li>Confirm storage and colour before comparing prices.</li></ul></div></div></section>
<section><h2>Official Apple sources</h2><ul><li><a href="{APPLE_SPECS}" target="_blank" rel="nofollow noopener">Apple India technical specifications ↗</a></li><li><a href="{APPLE_URL}" target="_blank" rel="nofollow noopener">Apple India iPhone 18 Pro page ↗</a></li><li><a href="{APPLE_STORE}" target="_blank" rel="nofollow sponsored noopener">Apple India Store pricing ↗</a></li></ul></section>
<p><a href="{SITE}/compare/vivo-x500-pro-vs-iphone-18-pro/">Compare vivo X500 Pro vs iPhone 18 Pro ↗</a></p>"""
    # This is a source-linked buying guide, not a checkout or a rated review.
    # Keep the dated third-party price in visible text rather than live offer markup.
    schema = {
        "@context": "https://schema.org", "@type": "WebPage",
        "name": "iPhone 18 Pro India price and specifications", "url": SITE + route,
    }
    return page("iPhone 18 Pro Price in India & Full Specifications | Coupon World", f"iPhone 18 Pro India price {APPLE_PRO_PRICE_LABEL} for 256GB Silver, plus camera, A20 Pro, display, battery, video, iOS 27 and official Apple sources.", SITE + route, body, schema)


def comparison_page() -> str:
    route = "/compare/vivo-x500-pro-vs-iphone-18-pro/"
    comparison_rows = [
        ("India price", "₹1,49,999 for 12GB/256GB", f"{APPLE_PRO_PRICE_LABEL} for 256GB Silver"),
        ("Display", "6.36-inch LTPO; 1.5K; up to 144Hz", "6.3-inch OLED; 2622×1206; up to 120Hz"),
        ("Main camera", "50MP ZEISS TrueDynamic", "48MP Fusion with variable aperture"),
        ("Telephoto", "64MP ZEISS APO; 85mm; 200mm extender support", "48MP telephoto; 4x/8x optical-quality views"),
        ("Video focus", "4K 240fps slow motion and telephoto AF tracking", "4K Dolby Vision, ProRes, Apple Log 2"),
        ("Battery / charging", "6,510mAh; 90W wired + 40W wireless", "Up to 34h video playback; up to 50% in ~15 min with compatible adapter"),
        ("Software", "OriginOS 7 / Android 17; 5 OS + 7 security updates announced", "iOS 27; Apple Intelligence and Siri AI"),
        ("Weight", "Official page should be checked for exact colour/batch", "211g"),
        ("Protection", "IP68 + IP69 controlled testing", "IP68 controlled testing"),
    ]
    rows = "".join(f"<tr><th>{e(k)}</th><td>{e(v)}</td><td>{e(a)}</td></tr>" for k, v, a in comparison_rows)
    body = f"""<p class="crumb"><a href="{SITE}/">Home</a> › <a href="{SITE}/compare/">Phone comparisons</a> › vivo X500 Pro vs iPhone 18 Pro</p>
<article class="hero"><span class="badge">Official India-source comparison · Checked {CHECKED}</span>
<h1>Would you choose the vivo X500 Pro over the iPhone 18 Pro?</h1>
<p>This comparison uses the official India product, specification and store pages for both phones. It is a buyer-fit decision, not a laboratory performance ranking.</p></article>
<section class="verdict"><h2>Short answer</h2><p><strong>Yes—choose the vivo X500 Pro over the iPhone 18 Pro if your priorities are photography reach, a larger battery, much faster charging and lower entry price.</strong> Choose the iPhone 18 Pro if your priorities are dependable pro video, iOS/Apple ecosystem integration, Apple Intelligence and long-term resale/service familiarity.</p></section>
<section><h2>vivo X500 Pro vs iPhone 18 Pro: specification comparison</h2><div class="compare"><table class="facts"><thead><tr><th>Field</th><th>vivo X500 Pro</th><th>iPhone 18 Pro</th></tr></thead><tbody>{rows}</tbody></table></div></section>
<section><h2>Camera and video: which is better?</h2><div class="grid"><div><h3>vivo X500 Pro</h3><p>It is the more photography-oriented choice on paper: a ZEISS APO telephoto camera, 20x long-range motion snapshot, 200mm-equivalent extender support and 4K 240fps cinematic slow motion. The extender is optional.</p></div><div><h3>iPhone 18 Pro</h3><p>It is the safer creator choice for Apple workflows: 4K Dolby Vision, ProRes, Apple Log 2, variable-aperture main camera and strong camera-app ecosystem integration.</p></div></div></section>
<section><h2>Battery and charging: clear vivo advantage</h2><p>The vivo lists a 6,510mAh typical battery, 90W wired charging and 40W wireless charging. Apple does not publish iPhone battery mAh, but rates the iPhone 18 Pro for up to 34 hours of video playback and supports fast charging with a compatible adapter. Capacity and charging speed are not directly comparable laboratory measurements.</p></section>
<section><h2>Price and availability in India</h2><p>The vivo X500 Pro is listed at ₹1,49,999 for 12GB/256GB. Apple India lists the iPhone 18 Pro at {APPLE_PRO_PRICE_LABEL} for 256 GB Silver (checked {APPLE_PRO_PRICE_CHECKED}). vivo announced sale from 3 December 2026; Apple says the iPhone 18 Pro became available from 18 September 2026. Check the official stores for today's stock and offers.</p><p><a class="cta" href="{VIVO_STORE}" target="_blank" rel="nofollow sponsored noopener">Check vivo official price ↗</a><a class="cta" href="{APPLE_PRO_256_SILVER}" target="_blank" rel="nofollow noopener">Check Apple official price ↗</a></p></section>
<section><h2>Final buying decision</h2><ul><li><strong>Best for camera reach and battery:</strong> vivo X500 Pro.</li><li><strong>Best for pro video and Apple ecosystem:</strong> iPhone 18 Pro.</li><li><strong>Best value at the listed India price:</strong> vivo X500 Pro, if Android and OriginOS suit you.</li><li><strong>Best long-term Apple experience:</strong> iPhone 18 Pro.</li></ul><p>Neither phone should be chosen from megapixels or peak brightness alone. Confirm the exact storage, colour, warranty, delivery and final price before paying.</p></section>
<section><h2>Manufacturer sources</h2><ul><li><a href="{VIVO_PARAM}" target="_blank" rel="nofollow noopener">vivo X500 Pro official parameters ↗</a></li><li><a href="{VIVO_NEWS}" target="_blank" rel="nofollow noopener">vivo India sale announcement ↗</a></li><li><a href="{APPLE_SPECS}" target="_blank" rel="nofollow noopener">Apple iPhone 18 Pro technical specifications ↗</a></li><li><a href="{APPLE_STORE}" target="_blank" rel="nofollow sponsored noopener">Apple India Store ↗</a></li></ul></section>
<p><a href="{SITE}/phones/vivo-x500-pro/">Read vivo X500 Pro full page ↗</a> · <a href="{SITE}/phones/iphone-18-pro/">Read iPhone 18 Pro full page ↗</a></p>"""
    schema = {"@context": "https://schema.org", "@type": "Article", "headline": "Would you choose the vivo X500 Pro over the iPhone 18 Pro?", "description": "Official India-source comparison of vivo X500 Pro and iPhone 18 Pro price, cameras, video, battery, charging and software.", "url": SITE + route}
    return page("vivo X500 Pro vs iPhone 18 Pro: Which Should You Choose? | Coupon World", "vivo X500 Pro vs iPhone 18 Pro comparison for India: price, camera, video, battery, charging, display, software and buyer verdict.", SITE + route, body, schema)


def publish(destination: Path) -> None:
    routes = {
        "/phones/vivo-x500-pro/": vivo_page(destination),
        "/phones/iphone-18-pro/": iphone_page(destination),
        "/compare/vivo-x500-pro-vs-iphone-18-pro/": comparison_page(),
    }
    for route, markup in routes.items():
        target = destination / route.lstrip("/") / "index.html"
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(markup, encoding="utf-8")
    compare_hub = destination / "compare/index.html"
    for target in (compare_hub,):
        if not target.is_file():
            continue
        markup = target.read_text(encoding="utf-8")
        link = ('<section><h2>Flagship comparison</h2><p><a href="/compare/vivo-x500-pro-vs-iphone-18-pro/">'
                'vivo X500 Pro vs iPhone 18 Pro: documented camera and battery differences ↗</a></p></section>')
        if "vivo-x500-pro-vs-iphone-18-pro" not in markup:
            target.write_text(markup.replace("</main>", link + "</main>", 1), encoding="utf-8")
    sitemap = destination / "sitemap.xml"
    ns = "http://www.sitemaps.org/schemas/sitemap/0.9"
    tree = ET.parse(sitemap)
    root = tree.getroot()
    existing = {x.text for x in root.findall(f"{{{ns}}}url/{{{ns}}}loc")}
    for route in routes:
        url = SITE + route
        if url in existing:
            continue
        node = ET.SubElement(root, f"{{{ns}}}url")
        ET.SubElement(node, f"{{{ns}}}loc").text = url
    tree.write(sitemap, encoding="utf-8", xml_declaration=True)
    print("Flagship comparison release: 2 model pages + 1 comparison page")
