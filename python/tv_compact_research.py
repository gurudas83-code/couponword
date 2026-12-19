"""Size-specific India manufacturer evidence for the compact TV collection.

No price or stock is inferred from a manufacturer's product or support page.
"""
CHECKED = "2026-12-06"
HD = "HD Ready (1366×768)"
UHD = "4K UHD (3840×2160)"
SONY = "https://www.sony.co.in/electronics/support/televisions-projectors-lcd-tvs-android-/"
MI = "https://www.mi.com/in/product/"
LG = "https://www.lg.com/in/"


def compact_rows():
    def row(brand, model, code, url, tech, resolution, standout, standout_hi, **extra):
        return dict(brand=brand, model=model, code=code, size=42 if resolution == UHD else 32,
                    technology=tech, resolution=resolution, official=url, status="Verified source",
                    checked=CHECKED, standout=standout, standout_hi=standout_hi, observedPrice=None,
                    catalogue="Compact TV research", **extra)

    result = [
        row("TCL", "S5K 32", "32S5K", "https://www.tcl.com/in/en/tvs/s5k", "QLED", "Full HD (1920×1080)",
            "Full HD on a 32-inch QLED screen", "32 इंच पर Full HD QLED", hdr="HDR10", os="Google TV"),
        row("Xiaomi", "A Pro QLED 32", None, MI + "xiaomi-a-pro-qled-tv-32/specs/", "QLED", HD,
            "QLED colour with Google TV", "QLED रंग और Google TV", refresh="60 Hz", os="Google TV",
            hdmi="2", cabinet="716 × 469 × 198 mm"),
        row("Xiaomi", "A Series 32 (2025)", None, MI + "xiaomi-smart-tv-a-series-2025/specs/", "LED", HD,
            "Google TV and 20 W speakers", "Google TV और 20 W स्पीकर", refresh="60 Hz", os="Google TV",
            speaker_watts=20, audio_formats="Dolby Audio", cabinet="716 × 469 × 198 mm"),
        row("Xiaomi", "F Series 32 (2025)", None, MI + "xiaomi-smart-tv-f-32-2025/specs/", "LED", HD,
            "Fire TV with Alexa and AirPlay 2", "Alexa, AirPlay 2 और Fire TV", refresh="60 Hz", os="Fire TV",
            speaker_watts=20, audio_formats="Dolby Audio", hdmi="2 (ARC)", cabinet="716 × 469 × 198 mm"),
        row("LG", "LB655 32", "32LB655BPLA", LG + "tv-soundbars/smart-tvs/32lb655bpla/", "Direct LED", HD,
            "webOS 26 with Google Cast", "webOS 26 और Google Cast", refresh="60 Hz", os="webOS 26",
            speaker_watts=10, hdmi="2 (eARC)", hdr="HDR10, HLG", cabinet="719 × 456 × 180 mm",
            notes="LG's detailed specification lists 1366×768 (HD), not Full HD."),
        row("Sony", "BRAVIA W835 32", "KD-32W835", SONY + "kd-32w835/specifications", "Direct LED", HD,
            "Three HDMI inputs and AirPlay", "तीन HDMI इनपुट और AirPlay", refresh="50 Hz", os="Google TV",
            hdr="HDR10, HLG", hdmi="3 (ARC)"),
        row("Sony", "BRAVIA W825 32", "KD-32W825", SONY + "kd-32w825/specifications", "Direct LED", HD,
            "HD with Sony X-Reality PRO upscaling", "HD और Sony X-Reality PRO अपस्केलिंग", refresh="50 Hz",
            os="Google TV", hdr="HDR10, HLG"),
        row("Samsung", "H4660F 32", "UA32H4660FUXXL", "https://www.samsung.com/in/tvs/hd-tv/h5000-32-inch-ua32h4660fuxxl/",
            "LED", HD, "Tizen with HDMI eARC for a soundbar", "Tizen और साउंडबार के लिए HDMI eARC",
            os="Tizen", hdr="HDR10+", hdmi="2 (eARC)", speaker_watts=20),
    ]
    for gen, code, url, vrr, os, en, hi in (
        (6, "OLED42C6PLA", LG + "tv-soundbars/oled-evo/oled42c6pla/", 165, "webOS",
         "120 Hz native; up to 165 Hz VRR", "120 Hz नेटिव; VRR 165 Hz तक"),
        (5, "OLED42C54LA", LG + "tv-soundbars/oled-evo/oled42c54la/", 144, "webOS",
         "120 Hz native; up to 144 Hz VRR", "120 Hz नेटिव; VRR 144 Hz तक"),
        (4, "OLED42C44LA", LG + "tv-soundbars/oled/oled42c44la/", 144, "webOS",
         "120 Hz native; up to 144 Hz VRR", "120 Hz नेटिव; VRR 144 Hz तक"),
        (3, "OLED42C3PSA", LG + "small-medium-business/tv-soundbars/oled-evo/oled42c3psa/", None, "webOS 23",
         "120 Hz native; earlier generation (webOS 23)", "120 Hz नेटिव; पुरानी पीढ़ी (webOS 23)"),
    ):
        result.append(row("LG", f"OLED evo C{gen} 42", code, url, "OLED", UHD, en, hi, os=os, refresh="120 Hz",
                          hdr="Dolby Vision, HDR10, HLG", speaker_watts=20, audio_formats="Dolby Atmos",
                          hdmi="4 (4K 120 Hz, eARC)", gaming_mode=(f"4K 120 Hz input; VRR up to {vrr} Hz" if vrr else "4K 120 Hz input; VRR"),
                          cabinet="932 × 577 × 170 mm", notes="Earlier model; check current store stock." if gen in (3, 4) else None))
    return result
