"""Words for a TV page, made from data/tv_facts.json in English and Hindi.

A question is asked only when the file holds the fact that answers it, so two TVs get
different answers and nothing is guessed. Sizes, distances and picks are calculated here.
"""
from __future__ import annotations

import json
import math
from functools import lru_cache
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FILE = ROOT / "data/tv_facts.json"
XIAOMI = {"/tvs/xiaomi-a-pro-qled-32/": "XIAOMI-A-PRO-32", "/tvs/xiaomi-a-series-32-2025/": "XIAOMI-A-32", "/tvs/xiaomi-f-series-32-2025/": "XIAOMI-F-32"}
RANK = {"LED": 0, "QLED": 1, "Mini-LED": 2, "QD Mini-LED": 3, "OLED": 4}
RES = {"4K": "4K UHD (3840 × 2160)", "FHD": "Full HD (1920 × 1080)", "HD": "HD Ready (1366 × 768)"}
SHORT = {"4K": "4K", "FHD": "Full HD", "HD": "HD"}
SEAT = {32: (4, 5), 42: (5, 7), 43: (5, 7), 50: (6, 8), 55: (7, 9), 65: (8, 11), 75: (10, 12)}
GROUPS = (32, 43, 50, 55, 65, 75)
HI_WORDS = {"Yes": "हाँ", "Dual band": "डुअल बैंड (2.4/5 GHz)", "Voice remote": "वॉइस रिमोट", "Voice search": "वॉइस सर्च", "Google voice": "Google वॉइस",
            "Phone mirroring, Apple AirPlay": "फ़ोन मिररिंग, Apple AirPlay", "Hands-free voice control": "बिना रिमोट के आवाज़ से चलता है", "LG voice recognition": "LG वॉइस पहचान",
            "LG AI voice search": "LG AI वॉइस सर्च", "Standard remote without voice": "साधारण रिमोट, आवाज़ वाला नहीं", "Voice remote with Alexa": "Alexa वाला वॉइस रिमोट",
            "Bixby (needs a phone or a separate remote)": "Bixby (फ़ोन या अलग रिमोट चाहिए)", "Standard remote; Magic Remote is sold separately": "साधारण रिमोट; Magic Remote अलग से मिलता है",
            "1 cable/antenna, 1 satellite": "1 केबल/एंटीना, 1 सैटेलाइट", "Chromecast built-in, Apple AirPlay, Apple HomeKit": "Chromecast, Apple AirPlay, Apple HomeKit"}


@lru_cache(maxsize=1)
def facts() -> dict:
    return json.loads(FILE.read_text(encoding="utf-8"))["tvs"]


def group(size: int) -> int:
    return 43 if size == 42 else size


def screen(inches: float) -> tuple[float, float]:
    return inches * 2.54 * 16 / math.hypot(16, 9), inches * 2.54 * 9 / math.hypot(16, 9)


def view(inches: float, feet: float) -> float:
    return math.degrees(2 * math.atan(screen(inches)[0] / 2 / (feet * 30.48)))


def num(value) -> str:
    return f"{value:g}"


def dims(box: list, hi: bool) -> str:
    return " × ".join(num(x) for x in box) + (" सेमी" if hi else " cm")


def cost(tv: dict):
    return tv["price"]["price"] if tv.get("price") else None


def kind(f: dict, hi: bool = False) -> str:
    return {"LED": "NanoCell LED" if f.get("nano") else "LED", "QLED": "QLED", "Mini-LED": "Mini LED", "QD Mini-LED": "QLED Mini LED", "OLED": "OLED"}[f["p"]]


def fast(f: dict) -> bool:
    return (f.get("hz") or 0) >= 120


def rate(f: dict, hi: bool) -> str:
    if f.get("hzc"):
        return "दो लिस्टिंग में अलग: 60 Hz और 144 Hz" if hi else "Listings differ: " + f["hzc"]
    if not f.get("hz"):
        return ""
    if f.get("hzn") == "upto":
        return f'{f["hz"]} Hz तक (पैनल का असली रेट नहीं बताया)' if hi else f'Up to {f["hz"]} Hz (native panel rate not stated)'
    if f.get("hzn") == "listing":
        return f'{f["hz"]} Hz (दुकान/स्पेक लिस्टिंग से)' if hi else f'{f["hz"]} Hz (from a store or spec listing)'
    return f'{f["hz"]} Hz' + ((" (DLG 120 Hz असली 120 Hz नहीं)" if hi else " (DLG 120 Hz is not native 120 Hz)") if f.get("dlg") else "")


def line(tv: dict, hi: bool) -> str:
    """One line a shopkeeper would say about a TV."""
    f, bits = tv["f"], []
    bits.append(f'{tv["size"]} इंच {SHORT[f["res"]]} {kind(f)}' if hi else f'{tv["size"]}-inch {SHORT[f["res"]]} {kind(f)}')
    if f.get("hz"):
        bits.append(("up to " if f.get("hzn") == "upto" and not hi else "") + f'{f["hz"]} Hz' + (" तक" if f.get("hzn") == "upto" and hi else ""))
    if f.get("os"):
        bits.append(f["os"])
    if f.get("w"):
        bits.append(f'{f["w"]} W साउंड' if hi else f'{f["w"]} W sound')
    return ", ".join(bits)


def attach(tvs: list[dict]) -> list[dict]:
    known = facts()
    for tv in tvs:
        tv["key"] = tv["code"] or XIAOMI[tv["url"]]
        tv["f"] = known[tv["key"]]
        tv["brand"] = tv["row"].get("brand") or tv["name"].split()[0]
    return tvs


def picks(tv: dict, tvs: list[dict]) -> dict:
    """The TV for each kind of buyer, from recorded facts and dated prices only."""
    f, own, here = tv["f"], cost(tv), GROUPS.index(group(tv["size"]))
    others = [t for t in tvs if t is not tv]
    at = lambda i: [t for t in others if 0 <= i < len(GROUPS) and group(t["size"]) == GROUPS[i]]
    cheap = lambda pool: min(pool, key=lambda t: (cost(t) is None, cost(t) or 0, t["f"]["kind"] != "maker", t["name"]), default=None)
    same, out = at(here), {}
    near = [t for t in same if t["f"]["res"] == f["res"]] or same
    out["match"] = min(near, key=lambda t: (abs(RANK[t["f"]["p"]] - RANK[f["p"]]), cost(t) is None, abs((cost(t) or 0) - (own or cost(t) or 0)), t["name"]), default=None)
    priced = [t for t in same if cost(t) and (own is None or cost(t) < own)]
    out["cheaper"] = cheap(priced)
    step = [t for t in same if RANK[t["f"]["p"]] > RANK[f["p"]]]
    step = [t for t in step if t["f"]["p"] != "OLED"] or step  # OLED only when nothing nearer in price is a step up
    out["better"] = min(step, key=lambda t: (cost(t) is None, cost(t) or 0, -RANK[t["f"]["p"]], t["name"]), default=None)
    out["loud"] = max((t for t in same if (t["f"].get("w") or 0) > (f.get("w") or 0) and (t["f"].get("w") or 0) >= 30), key=lambda t: (t["f"]["w"], cost(t) is not None), default=None)
    os = f.get("os") or ""
    out["google"] = None if "Google" in os or "Android" in os else cheap([t for t in same if "Google" in (t["f"].get("os") or "")])
    out["pointer"] = None if f.get("magic") else cheap([t for t in same if t["f"].get("magic")])
    out["smaller"], out["bigger"] = cheap(at(here - 1)), cheap(at(here + 1))
    out["biggest"] = cheap(at(here + 2))
    out["bigger_rich"] = max(at(here + 1), key=lambda t: (RANK[t["f"]["p"]], cost(t) is not None, cost(t) or 0), default=None)
    games = [t for t in others if fast(t["f"]) and (t["f"].get("h21") or t["f"]["p"] == "OLED")]
    out["game"] = min(games, key=lambda t: (abs(GROUPS.index(group(t["size"])) - here), cost(t) is None, cost(t) or 0), default=None)
    oled = [t for t in others if t["f"]["p"] == "OLED"]
    out["rich"] = min(oled, key=lambda t: (abs(GROUPS.index(group(t["size"])) - here), cost(t) is None, bool(t["price"] and t["price"].get("available_at_check") is False), cost(t) or 0), default=None)
    out["least"] = cheap([t for t in others if t["size"] == 32])
    out["brand_big"] = cheap([t for t in others if t["brand"] == tv["brand"] and t["size"] > tv["size"]])
    out["brand_small"] = min((t for t in others if t["brand"] == tv["brand"] and group(t["size"]) < group(tv["size"])), key=lambda t: (-t["size"], cost(t) is None, cost(t) or 0), default=None)
    return out


class Page:
    """Everything one page says, in one language."""

    def __init__(self, tv: dict, tvs: list[dict], hi: bool, show, checked: str):
        self.tv, self.f, self.tvs, self.hi, self.show, self.checked = tv, tv["f"], tvs, hi, show, checked
        self.p = picks(tv, tvs)
        self.lo, self.up = SEAT[tv["size"]]
        self.code = tv["code"] or ("43C655" if tv["key"] == "TCL-C655" else "")
        if tv["key"] == "TCL-C655":
            self.code = "43C655"
        self.brand, self.size, self.name = tv["brand"], tv["size"], tv["name"]
        self.body = self.f.get("nos") or self.f.get("body")
        self.width = self.body[0] if self.body else (self.f["st"][0] if self.f.get("st") else screen(self.size)[0] + 1.5)

    def T(self, en: str, hi: str) -> str:
        return hi if self.hi else en

    def word(self, value) -> str:
        return HI_WORDS.get(value, value) if self.hi else value

    def tell(self, role: str) -> str:
        tv = self.p.get(role)
        return self.show(tv) if tv else ""

    def see(self, role: str, en: str = " See {}.", hi: str = " {} देखें।") -> str:
        return (hi if self.hi else en).format(self.tell(role)) if self.p.get(role) else ""

    def for_seat(self, feet: int, hi: bool) -> str:
        """The size that suits this distance, with a TV of that size."""
        fit = next((s for s in GROUPS if s > self.size and SEAT[s][0] <= feet <= SEAT[s][1]), None)
        pool = [t for t in self.tvs if fit and group(t["size"]) == fit]
        if not pool:
            return ""
        tv = min(pool, key=lambda t: (cost(t) is None, cost(t) or 0, t["f"]["kind"] != "maker", t["name"]))
        return f" {fit} इंच लें: {self.show(tv)}।" if hi else f" Take {fit} inches: {self.show(tv)}."

    @property
    def source(self) -> list:
        f = self.f
        if f["kind"] == "record":
            return []
        name = self.T("{} India", "{} India का पेज").format(self.brand) if f["kind"] == "maker" else self.T("Store or spec listing", "दुकान या स्पेक लिस्टिंग")
        if f.get("snote"):
            name = self.T("LG Singapore, same model code", "LG Singapore, यही मॉडल कोड")
        out = [[name, f["src"]]]
        if f.get("src2"):
            out.append([self.T("Store or spec listing", "दुकान या स्पेक लिस्टिंग"), f["src2"]])
        return out

    # -- top of the page -------------------------------------------------
    def job(self) -> str:
        f, T = self.f, self.T
        place = {32: ("a small bedroom, kitchen or child’s room", "छोटे बेडरूम, रसोई या बच्चों के कमरे"), 43: ("a bedroom or small living room", "बेडरूम या छोटे हॉल"),
                 50: ("a mid-size living room", "मँझोले हॉल"), 55: ("a living room", "हॉल"), 65: ("a large living room", "बड़े हॉल"), 75: ("a big hall or home cinema", "बड़े हॉल या होम सिनेमा")}[group(self.size)]
        game_en = "It suits 120 fps gaming with the right console and cable." if fast(f) and f.get("h21") else f'It runs at {f["hz"]} Hz, so it is not made for 120 fps gaming.' if f.get("hz") and not fast(f) else "Check the refresh rate before you buy it for gaming."
        game_hi = "सही कंसोल और केबल के साथ 120 fps गेमिंग के लायक है।" if fast(f) and f.get("h21") else f'यह {f["hz"]} Hz पर चलता है, इसलिए 120 fps गेमिंग के लिए नहीं है।' if f.get("hz") and not fast(f) else "गेमिंग के लिए लेने से पहले रिफ़्रेश रेट जाँचें।"
        art = "an" if kind(f)[0] in "OL" and kind(f) != "LED" else "a"
        return T(f"The {self.name} is a {self.size}-inch {SHORT[f['res']]} {kind(f)} TV for {place[0]}. Sit about {self.lo} to {self.up} feet away. {game_en}",
                 f"{self.name} एक {self.size} इंच का {SHORT[f['res']]} {kind(f)} TV है, जो {place[1]} के लिए ठीक है। इसे करीब {self.lo} से {self.up} फ़ुट दूर से देखें। {game_hi}")

    def line(self) -> str:
        return " · ".join(x for x in (self.T(f"{self.size}-inch", f"{self.size} इंच"), f'{SHORT[self.f["res"]]} {kind(self.f)}', self.f.get("os"), f'{self.f["hz"]} Hz' if self.f.get("hz") else "") if x)

    def tiles(self) -> list:
        f, T, out = self.f, self.T, []
        not_what = {"LED": ("LED, not QLED", "LED, QLED नहीं"), "QLED": ("QLED", "QLED"), "Mini-LED": ("Mini LED", "Mini LED"), "QD Mini-LED": ("QLED Mini LED", "QLED Mini LED"), "OLED": ("OLED", "OLED")}[f["p"]]
        out.append(["Screen", T("Screen", "स्क्रीन"), f'{self.size}″ {SHORT[f["res"]]}', T(*not_what)])
        out.append(["Distance", T("Distance", "दूरी"), f"{self.lo}–{self.up} " + T("ft", "फ़ुट"), T("Best seat", "सही सीट")])
        if f.get("w"):
            out.append(["Sound", T("Sound", "आवाज़"), f'{f["w"]} W', (f'{f["ch"]} ' + T("channel", "चैनल")) if f.get("ch") else T("Speakers", "स्पीकर")])
        if f.get("hz"):
            out.append(["Gaming", T("Gaming", "गेमिंग"), f'{f["hz"]} Hz', T("For 120 fps", "120 fps लायक") if fast(f) else T("Not for 120 fps", "120 fps नहीं")])
        out.append(["Space", T("Space", "जगह"), f"{math.ceil(self.width)} " + T("cm", "सेमी"), T("Body width", "TV की चौड़ाई") if self.body or f.get("st") else T("About", "लगभग")])
        if f.get("os"):
            out.append(["Smart", T("Smart", "स्मार्ट"), f["os"], T("Pointer remote", "पॉइंटर रिमोट") if f.get("magic") else T("Apps built in", "ऐप अंदर ही")])
        if f.get("hdmi"):
            out.append(["Ports", T("Ports", "पोर्ट"), f'{f["hdmi"]} HDMI', f'{f["usb"]} USB' if f.get("usb") else T("For box, console", "बॉक्स, कंसोल")])
        weight = f.get("kgs") or f.get("kg")
        if weight:
            out.append(["Weight", T("Weight", "वज़न"), f"{num(weight)} " + T("kg", "किलो"), T("With stand", "स्टैंड सहित") if f.get("kgs") else T("Without stand", "बिना स्टैंड")])
        return out[:-1] if len(out) % 4 == 1 and len(out) > 4 else out

    def short(self) -> dict:
        f, T, own = self.f, self.T, cost(self.tv)
        plus_en = {"LED": f"a simple {SHORT[f['res']]} TV", "QLED": "richer colour than a plain LED TV", "Mini-LED": "a better backlight than a plain LED TV", "QD Mini-LED": "QLED colour with a Mini LED backlight", "OLED": "the deepest blacks and wide viewing angles"}[f["p"]]
        plus_hi = {"LED": f"सीधा-सादा {SHORT[f['res']]} TV", "QLED": "साधारण LED से गहरे रंग", "Mini-LED": "साधारण LED से बेहतर बैकलाइट", "QD Mini-LED": "Mini LED बैकलाइट के साथ QLED रंग", "OLED": "सबसे गहरा काला और हर कोने से साफ़ तस्वीर"}[f["p"]]
        no_en, no_hi = [f"sit {self.up + 1} ft or farther"], [f"{self.up + 1} फ़ुट या ज़्यादा दूर बैठते हैं"]
        if not fast(f):
            no_en.append("want 120 fps gaming"); no_hi.append("120 fps गेमिंग चाहते हैं")
        if f["p"] in {"LED", "QLED"}:
            no_en.append("watch dark films at night"); no_hi.append("रात में अँधेरे सीन वाली फ़िल्में देखते हैं")
        elif f["p"] == "OLED":
            no_en.append("keep one news channel on all day"); no_hi.append("दिन भर एक ही न्यूज़ चैनल चलाते हैं")
        if f["res"] != "4K" and self.size >= 40:
            no_en.append("want 4K"); no_hi.append("4K चाहते हैं")
        join_en, join_hi = ", ".join(no_en[:-1]) + (" or " if len(no_en) > 1 else "") + no_en[-1], ", ".join(no_hi[:-1]) + (" या " if len(no_hi) > 1 else "") + no_hi[-1]
        rival = next((role for role in ("match", "cheaper") if self.p[role] and cost(self.p[role]) and abs(RANK[self.p[role]["f"]["p"]] - RANK[f["p"]]) <= 1 and self.p[role]["f"]["res"] == f["res"]), None)
        if own:
            price = T(f"Last price we saw: {self.show(self.tv, True)}.", f"हमने आख़िरी बार देखा दाम: {self.show(self.tv, True)}।")
        else:
            price = T("We have no recent confirmed price for it.", "इसका हाल का पक्का दाम हमारे पास नहीं है।") + (T(" Compare any offer with ", " कोई भी ऑफ़र मिले तो पहले इससे मिलाएँ: ") + self.tell(rival) + T(".", "।") if rival else "")
        return {"yes": T(f"Buy it if you sit {self.lo} to {self.up} ft away and want {plus_en}.", f"लें, अगर आप {self.lo} से {self.up} फ़ुट दूर बैठते हैं और {plus_hi} चाहिए।"),
                "no": T(f"Skip it if you {join_en}.", f"न लें, अगर आप {join_hi}।"), "price": price}

    # -- boxes -----------------------------------------------------------
    def specs(self) -> list:
        f, T, w, row = self.f, self.T, self.word, self.tv["row"]
        yes = T("Yes", "हाँ")
        hdmi = str(f["hdmi"]) if f.get("hdmi") else ""
        if f.get("earc"):
            hdmi += ("; " if hdmi else "") + ("eARC" + (f' ({f["earc"]})' if isinstance(f["earc"], str) else ""))
        elif f.get("arc"):
            hdmi += ("; " if hdmi else "") + "ARC"
        older = str(row.get("hdmi") or "")
        if len(older) > 14 and not self.hi:
            hdmi = older
        sound = " · ".join(x for x in (f'{f["w"]} W' if f.get("w") else "", f'{f["ch"]} ' + T("channel", "चैनल") if f.get("ch") else "", "Dolby Atmos" if f.get("atmos") else "") if x)
        groups = [
            (T("Picture", "तस्वीर"), [(T("Model code", "मॉडल कोड"), self.code), (T("Screen size", "स्क्रीन साइज़"), T(f"{self.size} inch", f"{self.size} इंच") + f" ({self.size * 2.54:.0f} {T('cm', 'सेमी')})"),
                                      (T("Panel", "पैनल"), kind(f) + (T(f"; {f['zones']} dimming zones", f"; {f['zones']} डिमिंग ज़ोन") if f.get("zones") else "") + (T("; no local dimming", "; लोकल डिमिंग नहीं") if f.get("nodim") else "")),
                                      (T("Resolution", "रेज़ोल्यूशन"), RES[f["res"]]), (T("Refresh rate", "रिफ़्रेश रेट"), rate(f, self.hi)), ("HDR", f.get("hdr")), (T("Processor", "प्रोसेसर"), f.get("cpu"))]),
            (T("Sound", "आवाज़"), [(T("Speakers", "स्पीकर"), sound)]),
            (T("Smart TV", "स्मार्ट TV"), [(T("System", "सिस्टम"), f.get("os") or (T(f.get("osc") or "", "पुराने रिकॉर्ड में Google TV, नई लिस्टिंग में VIDAA") if f.get("osc") else "")),
                                      (T("Software upgrades", "सॉफ़्टवेयर अपग्रेड"), T(f"Up to {f['up']} years, says {self.brand}", f"{self.brand} के मुताबिक {f['up']} साल तक") if f.get("up") else ""),
                                      (T("Remote", "रिमोट"), w(f.get("remote"))), (T("Voice", "आवाज़ से कंट्रोल"), w(f.get("voice"))), (T("Phone sharing", "फ़ोन से चलाना"), w(f.get("cast"))), (T("Memory (RAM / storage)", "मेमोरी (RAM / स्टोरेज)"), f.get("mem"))]),
            (T("Gaming", "गेमिंग"), [("VRR", yes if f.get("vrr") else ""), (T("Auto game mode (ALLM)", "ऑटो गेम मोड (ALLM)"), yes if f.get("allm") else ""), (T("4K 120 Hz input", "4K 120 Hz इनपुट"), yes if f.get("h21") else ""), (T("Gaming input", "गेमिंग इनपुट"), "" if self.hi else row.get("gaming_mode"))]),
            (T("Ports and wireless", "पोर्ट और वायरलेस"), [("HDMI", hdmi), ("USB", str(f["usb"]) if f.get("usb") else ""), (T("Optical audio out", "ऑप्टिकल ऑडियो"), str(f["opt"]) if f.get("opt") else ""), (T("Headphone jack", "हेडफ़ोन जैक"), str(f["hp"]) if f.get("hp") else ""),
                                      (T("Ethernet", "ईथरनेट"), str(f["eth"]) if f.get("eth") else ""), ("Wi-Fi", w(f.get("wifi"))), ("Bluetooth", w(f.get("bt"))), (T("Tuners", "ट्यूनर"), w(f.get("tuner")))]),
            (T("Size and fitting", "माप और फ़िटिंग"), [(T("Without stand (W × H × D)", "बिना स्टैंड (चौ × ऊँ × ग)"), dims(f["nos"], self.hi) if f.get("nos") else ""), (T("With stand (W × H × D)", "स्टैंड सहित (चौ × ऊँ × ग)"), dims(f["st"], self.hi) if f.get("st") else ""),
                                      (T("Size; listing does not say if the stand is included", "माप; स्टैंड शामिल है या नहीं, लिस्टिंग में नहीं लिखा"), dims(f["body"], self.hi) if f.get("body") else ""),
                                      (T("Stand width", "स्टैंड की चौड़ाई"), f'{num(f["feet"])} {T("cm", "सेमी")}' if f.get("feet") else ""), (T("Weight without stand", "वज़न, बिना स्टैंड"), f'{num(f["kg"])} {T("kg", "किलो")}' if f.get("kg") else ""),
                                      (T("Weight with stand", "वज़न, स्टैंड सहित"), f'{num(f["kgs"])} {T("kg", "किलो")}' if f.get("kgs") else ""), (T("Wall mount", "वॉल माउंट"), f'VESA {f["vesa"]} mm' if f.get("vesa") else "")]),
            (T("Warranty", "वारंटी"), [(T("Stated term", "बताई गई अवधि"), self.warranty() if f.get("war") else "")])]
        return [(title, [(a, str(b)) for a, b in rows if b]) for title, rows in groups if any(b for _, b in rows)]

    def warranty(self) -> str:
        f = self.f
        if f.get("warn"):
            return self.T("1 year, plus 1 more year on the panel only", "1 साल, और सिर्फ़ पैनल पर 1 साल और")
        return self.T(f'{num(f["war"])} year{"" if f["war"] == 1 else "s"}', f'{num(f["war"])} साल')

    def good(self) -> list:
        f, T, out = self.f, self.T, []
        out.append(T(f"You sit {self.lo} to {self.up} ft from the screen.", f"आप स्क्रीन से {self.lo} से {self.up} फ़ुट दूर बैठते हैं।"))
        out.append({"LED": T("You mostly watch DTH, cricket, serials and YouTube.", "आप ज़्यादातर DTH, क्रिकेट, सीरियल और YouTube देखते हैं।"), "QLED": T("You like bright, rich colour for cricket and films.", "क्रिकेट और फ़िल्मों में चटक, गहरे रंग पसंद हैं।"),
                    "Mini-LED": T("Your room is bright, or you watch many films.", "कमरे में रोशनी ज़्यादा है, या आप फ़िल्में ज़्यादा देखते हैं।"), "QD Mini-LED": T("You want strong colour and good dark scenes without OLED money.", "OLED जितना पैसा दिए बिना गहरे रंग और अच्छे डार्क सीन चाहिए।"),
                    "OLED": T("You watch films in the evening and picture comes first.", "शाम को फ़िल्में देखते हैं और तस्वीर सबसे ज़रूरी है।")}[f["p"]])
        if (f.get("w") or 0) >= 40:
            out.append(T(f'You want fuller sound without a soundbar: it has {f["w"]} W.', f'साउंडबार के बिना दमदार आवाज़ चाहिए: इसमें {f["w"]} W है।'))
        if fast(f) and f.get("h21"):
            out.append(T("You play on PS5, Xbox or a gaming PC.", "आप PS5, Xbox या गेमिंग PC पर खेलते हैं।"))
        if f.get("magic"):
            out.append(T("You want a remote that points like a mouse.", "माउस की तरह चलने वाला रिमोट चाहिए।"))
        if (f.get("hdmi") or 0) >= 4:
            out.append(T("You will connect many devices: it has four HDMI ports.", "कई डिवाइस जोड़ने हैं: इसमें चार HDMI पोर्ट हैं।"))
        elif f.get("hdmi") == 3:
            out.append(T("You will connect a set-top box, a soundbar and a console.", "सेट-टॉप बॉक्स, साउंडबार और कंसोल तीनों जोड़ने हैं।"))
        return out

    def bad(self) -> list:
        f, T, out = self.f, self.T, []
        far = T(f"You sit {self.up + 1} ft or farther.", f"आप {self.up + 1} फ़ुट या उससे दूर बैठते हैं।")
        out.append(far + self.see("bigger"))
        if not fast(f):
            out.append(T("You want 120 fps on PS5 or Xbox.", "PS5 या Xbox पर 120 fps चाहिए।") + self.see("game"))
        if f["p"] != "OLED":
            out.append(T("You want the deepest blacks for films.", "फ़िल्मों में सबसे गहरा काला चाहिए।") + self.see("rich"))
        else:
            out.append(T("A window faces the screen all day, or one channel’s logo stays on for hours.", "स्क्रीन के सामने दिन भर खिड़की खुली रहती है, या घंटों एक ही चैनल का लोगो रहता है।"))
        if self.p["google"]:
            out.append(T("You need apps from Google Play.", "Google Play वाले ऐप चाहिए।") + self.see("google"))
        if f.get("hdmi") == 2:
            out.append(T("You have more than two devices: it has two HDMI ports.", "दो से ज़्यादा डिवाइस हैं: इसमें सिर्फ़ दो HDMI पोर्ट हैं।"))
        if f["res"] != "4K" and self.size >= 40:
            out.append(T("You want 4K detail.", "4K की बारीकी चाहिए।") + self.see("match"))
        if self.p["cheaper"]:
            out.append(T("Price matters most.", "दाम सबसे ज़रूरी है।") + self.see("cheaper"))
        return out

    def needs(self) -> list:
        """Buyer by buyer, as a shopkeeper answers. Each line opens another TV."""
        T, p, out, used = self.T, self.p, [], []

        def add(role, en, hi, why_en="", why_hi=""):
            tv = p.get(role)
            if tv and (role, tv["url"]) not in used:
                used.append((role, tv["url"]))
                out.append([T(en, hi), self.tell(role), line(tv, self.hi) + T(". ", "। ") + T(why_en, why_hi)])
        more = lambda a, b: round((b / a) ** 2 * 100 - 100)
        add("match", "I like this TV. What is closest to it?", "यह पसंद है। इसके जैसा दूसरा कौन सा है?", "Compare both prices on the same day.", "एक ही दिन दोनों के दाम मिला लें।")
        add("cheaper", f"I want about this size for less money", "साइज़ यही, पर पैसे कम हैं", "The lowest price we have on file near this size.", "इस साइज़ के आसपास हमारे रिकॉर्ड का सबसे कम दाम।")
        add("better", "Same size, but a better picture", "साइज़ यही, पर तस्वीर इससे अच्छी चाहिए", "A stronger type of screen than this TV.", "स्क्रीन की किस्म इससे बेहतर है।")
        add("loud", "I want louder sound without a soundbar", "साउंडबार के बिना ज़्यादा आवाज़ चाहिए", "More speaker power than this TV.", "स्पीकर की ताकत इससे ज़्यादा है।")
        add("google", "I need Google Play apps", "मुझे Google Play वाले ऐप चाहिए", "It has Google TV built in.", "इसमें Google TV है।")
        add("pointer", "I want a remote that points like a mouse", "माउस जैसा चलने वाला रिमोट चाहिए", "LG lists a Magic Remote for it.", "LG इसके साथ Magic Remote बताता है।")
        add("smaller", "My room is small, or I sit closer", "कमरा छोटा है, या मैं पास बैठता हूँ", "One size smaller.", "एक साइज़ छोटा।")
        if p["least"] and p["least"] is not p["smaller"]:
            add("least", "Little space and little money", "जगह भी कम है और पैसे भी", "The lowest price among our 32-inch TVs.", "हमारे 32 इंच वाले TV में सबसे कम दाम।")
        if p["bigger"]:
            grow = more(self.size, p["bigger"]["size"])
            thrifty = cost(p["bigger"]) is not None
            add("bigger", "I want a bigger TV without spending much" if thrifty else "I want a bigger TV", "बड़ा TV चाहिए, पर ज़्यादा खर्च नहीं" if thrifty else "इससे बड़ा TV चाहिए", f"The picture is about {grow}% larger.", f"तस्वीर करीब {grow}% बड़ी।")
        if p["bigger_rich"] is not p["bigger"]:
            add("bigger_rich", "I want bigger and better", "बड़ा भी चाहिए और अच्छा भी", "The best screen type we list one size up.", "एक साइज़ ऊपर हमारी सूची की सबसे अच्छी स्क्रीन किस्म।")
        if p["biggest"]:
            add("biggest", "I have a hall and want a really big screen", "हॉल है, बहुत बड़ी स्क्रीन चाहिए", f"Sit about {SEAT[p['biggest']['size']][0]} to {SEAT[p['biggest']['size']][1]} ft away.", f"करीब {SEAT[p['biggest']['size']][0]} से {SEAT[p['biggest']['size']][1]} फ़ुट दूर बैठें।")
        add("game", "I play on PS5, Xbox or PC", "मैं PS5, Xbox या PC पर खेलता हूँ", "Check the console’s cable and port on the TV.", "कंसोल का केबल और TV का पोर्ट जाँच लें।")
        add("rich", "Money is no problem", "पैसे की कोई दिक्कत नहीं है", "OLED: every dot makes its own light, so black looks black.", "OLED: हर बिंदु अपनी रोशनी देता है, इसलिए काला सच में काला दिखता है।")
        add("brand_big", f"I trust {self.brand}, but want it bigger", f"{self.brand} पर भरोसा है, पर बड़ा चाहिए", "Same brand, larger screen.", "वही ब्रांड, बड़ी स्क्रीन।")
        add("brand_small", f"I trust {self.brand}, but want it smaller", f"{self.brand} पर भरोसा है, पर छोटा चाहिए", "Same brand, smaller screen.", "वही ब्रांड, छोटी स्क्रीन।")
        return out

    def quick(self) -> list:
        T, seen, out = self.T, set(), []
        for role, en, hi in (("cheaper", "Cheaper", "सस्ता"), ("match", "Same size", "यही साइज़"), ("bigger", "Bigger", "बड़ा"), ("smaller", "Smaller", "छोटा"), ("better", "Better picture", "बेहतर तस्वीर"), ("game", "For gaming", "गेमिंग के लिए"), ("rich", "Best picture", "सबसे अच्छी तस्वीर"), ("biggest", "Much bigger", "बहुत बड़ा"), ("brand_big", f"More {self.brand}", f"{self.brand} के और"), ("brand_small", f"Smaller {self.brand}", f"छोटा {self.brand}"), ("least", "Lowest price", "सबसे कम दाम")):
            tv = self.p.get(role)
            if tv and tv["url"] not in seen and len(out) < 6:
                seen.add(tv["url"]); out.append((T(en, hi), tv))
        return out[:len(out) // 2 * 2]

    def seat_notes(self) -> list:
        T, rows = self.T, []
        for feet in range(max(3, self.lo - 1), self.up + 3):
            angle = view(self.size, feet)
            note = (T("Close. Fine for 4K films, large for daily TV", "पास है। 4K फ़िल्म ठीक, रोज़ के लिए बड़ा लगेगा") if angle >= 38 else T("Best for films and games", "फ़िल्म और गेम के लिए सबसे अच्छा") if angle >= 31 else T("Best for everyday TV", "रोज़ के TV के लिए सबसे अच्छा") if angle >= 27.5
                    else T("Good for DTH and news", "DTH और न्यूज़ के लिए ठीक") if angle >= 23.5 else T("Small from here. Go one size up", "यहाँ से छोटा लगेगा। एक साइज़ बड़ा लें"))
            rows.append((feet, angle, note, self.lo <= feet <= self.up))
        return rows

    def why_missing(self) -> str:
        f, T = self.f, self.T
        names = [(not f.get("hz"), "refresh rate", "रिफ़्रेश रेट"), (not f.get("w"), "speaker watts", "स्पीकर के वॉट"), (not f.get("hdmi"), "number of HDMI ports", "HDMI पोर्ट की गिनती"), (not f.get("st"), "size with stand", "स्टैंड सहित माप"),
                 (not f.get("feet"), "gap between the feet", "पैरों की दूरी"), (not (f.get("kg") or f.get("kgs")), "weight", "वज़न"), (not f.get("mem"), "RAM and storage", "RAM और स्टोरेज"), (not f.get("war"), "warranty term", "वारंटी की अवधि"), (True, "brightness and input lag", "ब्राइटनेस और इनपुट लैग")]
        return ", ".join(T(en, hi) for gone, en, hi in names if gone)

    # -- questions -------------------------------------------------------
    def questions(self) -> list:
        f, T, w, s, n, b, own = self.f, self.T, self.word, self.size, self.name, self.brand, cost(self.tv)
        lo, up, res, kd, hz = self.lo, self.up, SHORT[f["res"]], kind(f), f.get("hz")
        code = self.code or n
        groups, box = [], None

        def g(en, hi, source=True):
            nonlocal box
            box = []
            groups.append({"title": T(en, hi), "source": self.source if source else [], "items": box})

        def q(qe, ae, qh, ah):
            box.append([T(qe, qh), T(ae, ah)])

        # 1. buy or not
        g("Buy it or not", "लें या नहीं")
        sh = self.short()
        q(f"Is the {n} worth buying?", f'{sh["yes"]} {sh["no"]}', f"{n} लेना चाहिए या नहीं?", f'{sh["yes"]} {sh["no"]}')
        g1, b1 = self.good(), self.bad()
        q(f"Who should buy the {n}?", " ".join(g1[:3]), f"{n} किसे लेना चाहिए?", " ".join(g1[:3]))
        q("Who should not buy it?", " ".join(b1[:2]), "किसे नहीं लेना चाहिए?", " ".join(b1[:2]))
        plus, minus = [], []
        plus.append(T(f"{res} {kd} screen", f"{res} {kd} स्क्रीन"))
        (plus if (f.get("w") or 0) >= 30 else minus).append(T(f'{f["w"]} W sound', f'{f["w"]} W आवाज़')) if f.get("w") else None
        if hz:
            (plus if fast(f) else minus).append(f"{hz} Hz")
        if f.get("hdmi"):
            (plus if f["hdmi"] >= 3 else minus).append(T(f'{f["hdmi"]} HDMI ports', f'{f["hdmi"]} HDMI पोर्ट'))
        if "Dolby Vision" in (f.get("hdr") or ""):
            plus.append("Dolby Vision")
        elif f.get("hdr"):
            minus.append(T("no Dolby Vision listed", "Dolby Vision नहीं लिखा"))
        if f.get("up"):
            plus.append(T(f'up to {f["up"]} years of software upgrades', f'{f["up"]} साल तक सॉफ़्टवेयर अपग्रेड'))
        if f.get("magic"):
            plus.append(T("pointer remote", "पॉइंटर रिमोट"))
        q("What are its best points?", ", ".join(plus) + ".", "इसकी सबसे अच्छी बातें क्या हैं?", ", ".join(plus) + "।")
        if minus:
            q("What are its weak points?", ", ".join(minus) + ".", "इसकी कमियाँ क्या हैं?", ", ".join(minus) + "।")
        near = group(s)
        q("Is it good for a bedroom?", {32: "Yes. A 32-inch TV is made for small bedrooms.", 43: "Yes, if the bed is 5 to 7 ft from the wall.", 50: "Yes in a large bedroom, 6 to 8 ft from the wall.", 55: "Only in a large bedroom, with 7 ft or more to the wall.", 65: "Usually too big. Take 43 or 50 inches for most bedrooms.", 75: "No. It needs a big hall."}[near],
          "क्या यह बेडरूम के लिए ठीक है?", {32: "हाँ। 32 इंच छोटे बेडरूम के लिए ही होता है।", 43: "हाँ, अगर बिस्तर दीवार से 5 से 7 फ़ुट दूर है।", 50: "बड़े बेडरूम में हाँ, दूरी 6 से 8 फ़ुट हो।", 55: "सिर्फ़ बड़े बेडरूम में, जहाँ दूरी 7 फ़ुट या ज़्यादा हो।", 65: "आम तौर पर बहुत बड़ा पड़ेगा। ज़्यादातर बेडरूम के लिए 43 या 50 इंच लें।", 75: "नहीं। इसके लिए बड़ा हॉल चाहिए।"}[near])
        q("Is it good for a living room?", (f"Yes, if the sofa is {lo} to {up} ft from the screen." if near > 32 else "Only a very small one. In most living rooms a 32-inch picture looks tiny.") + self.see("bigger", " For a longer distance see {}."),
          "क्या यह हॉल के लिए ठीक है?", (f"हाँ, अगर सोफ़ा स्क्रीन से {lo} से {up} फ़ुट दूर है।" if near > 32 else "सिर्फ़ बहुत छोटे हॉल में। ज़्यादातर हॉल में 32 इंच छोटा दिखता है।") + self.see("bigger", hi=" दूरी ज़्यादा हो तो {} देखें।"))
        q("Is it easy for parents or elderly people?", ("The pointer remote and voice search help. " if f.get("magic") else "Voice search helps. " if f.get("voice") else "") + "Set it up once with them: join the Wi-Fi, sign in to the apps and show the set-top box input.",
          "क्या माता-पिता या बुज़ुर्ग इसे आसानी से चला लेंगे?", ("पॉइंटर रिमोट और आवाज़ से खोज मदद करते हैं। " if f.get("magic") else "आवाज़ से खोज मदद करती है। " if f.get("voice") else "") + "पहली बार साथ बैठकर सेट कर दें: Wi-Fi जोड़ें, ऐप में लॉगिन करें और सेट-टॉप बॉक्स वाला इनपुट दिखा दें।")
        q("Should I buy it now or wait for a sale?", "Wait only if your old TV still works. TV offers are common around Republic Day, Independence Day and Diwali.", "अभी लूँ या सेल का इंतज़ार करूँ?", "पुराना TV चल रहा हो तभी रुकें। गणतंत्र दिवस, स्वतंत्रता दिवस और दिवाली के आसपास TV पर ऑफ़र आम हैं।")

        # 2. price
        g("Price and offers", "दाम और ऑफ़र", False)
        if own:
            q(f"What is the price of the {n} in India?", f"The last price we saw was {self.show(self.tv, True)}. Open the store link for today’s price.", f"भारत में {n} का दाम कितना है?", f"हमने आख़िरी बार यह दाम देखा: {self.show(self.tv, True)}। आज का दाम दुकान के लिंक पर देखें।")
        else:
            q(f"What is the price of the {n} in India?", "We have no recent price we could confirm. Open the store links on this page for today’s price.", f"भारत में {n} का दाम कितना है?", "हाल का पक्का दाम हमें नहीं मिला। आज का दाम इस पेज के दुकान वाले लिंक पर देखें।")
        cheap = self.p["cheaper"]
        if cheap:
            q("Is there a cheaper TV of about this size?", f"Yes: {self.tell('cheaper')}. {line(cheap, False)}.", "इसी साइज़ में सस्ता कौन सा है?", f"{self.tell('cheaper')}। {line(cheap, True)}।")
        elif own:
            q("Is there a cheaper TV of about this size?", "Not among the TVs we could price. This one has the lowest price we have on file near this size.", "इसी साइज़ में सस्ता कौन सा है?", "जिन TV का दाम हमें मिला, उनमें इस साइज़ के आसपास यही सबसे सस्ता है।")
        match = self.p["match"]
        if match and match is not cheap:
            q("What else should I compare before paying?", f"{self.tell('match')}. {line(match, False)}.", "पैसे देने से पहले किससे मिलाऊँ?", f"{self.tell('match')}। {line(match, True)}।")
        q("Is there a coupon code for this TV?", "We have no working code on file. Look for “Bank offers” on the store page.", "क्या इस TV का कोई कूपन कोड है?", "अभी कोई चालू कोड हमारे पास नहीं है। दुकान के पेज पर “Bank offers” देखें।")
        q("Can I buy it on EMI?", "Stores usually offer EMI on TVs. Check the total amount and the processing fee.", "क्या EMI पर मिल जाएगा?", "TV पर दुकानें आम तौर पर EMI देती हैं। कुल रकम और प्रोसेसिंग फ़ीस देख लें।")
        q("Is exchanging my old TV worth it?", "Compare two totals: the price with exchange, and the price without it plus what a local buyer pays for your old TV.", "पुराना TV एक्सचेंज करना ठीक है?", "दो हिसाब मिलाएँ: एक्सचेंज के साथ दाम, और बिना एक्सचेंज का दाम जिसमें पुराना TV बाहर बेचने का पैसा भी जोड़ें।")
        q("What extra costs should I plan for?", "Wall bracket, fitting, a longer HDMI cable and a surge protector. Ask for each price first.", "और कौन से खर्च लगेंगे?", "वॉल ब्रैकेट, फ़िटिंग, लंबा HDMI केबल और सर्ज प्रोटेक्टर। हर चीज़ का दाम पहले पूछ लें।")

        # 3. picture
        g("Screen and picture", "स्क्रीन और तस्वीर")
        q(f"Is the {n} QLED, LED or OLED?", {"LED": f"It is {'a NanoCell LED TV, which filters colour on an LED screen' if f.get('nano') else 'a plain LED TV'}. It is not QLED or OLED.", "QLED": "It is QLED: an LED screen with a quantum-dot colour layer. It is not OLED.", "Mini-LED": "It is Mini LED: an LED screen with many small lights behind it. It is not OLED.", "QD Mini-LED": "It is a Mini LED TV with a quantum-dot (QLED) colour layer. It is not OLED.", "OLED": "It is OLED. Each dot makes its own light, so there is no backlight."}[f["p"]],
          f"{n} QLED है, LED है या OLED?", {"LED": f"यह {'NanoCell LED TV है, यानी LED स्क्रीन पर रंग छानने वाली परत' if f.get('nano') else 'साधारण LED TV है'}। QLED या OLED नहीं है।", "QLED": "यह QLED है: LED स्क्रीन पर क्वांटम-डॉट रंगों की परत। OLED नहीं है।", "Mini-LED": "यह Mini LED है: LED स्क्रीन के पीछे बहुत सी छोटी लाइटें। OLED नहीं है।", "QD Mini-LED": "यह Mini LED TV है, साथ में क्वांटम-डॉट (QLED) रंगों की परत। OLED नहीं है।", "OLED": "यह OLED है। हर बिंदु अपनी रोशनी देता है, इसलिए पीछे कोई बैकलाइट नहीं होती।"}[f["p"]])
        q("Is it 4K, Full HD or HD?", f"{RES[f['res']]}." + {"4K": " That is four times the dots of Full HD.", "FHD": " It is not 4K.", "HD": " It is not Full HD or 4K."}[f["res"]], "यह 4K है, Full HD है या HD?", f"{RES[f['res']]}।" + {"4K": " यानी Full HD से चार गुना बिंदु।", "FHD": " यह 4K नहीं है।", "HD": " यह Full HD या 4K नहीं है।"}[f["res"]])
        sharp = screen(s)[0] / {"4K": 3840, "FHD": 1920, "HD": 1366}[f["res"]] / math.tan(math.radians(1 / 60)) / 30.48
        q("Will I see the dots on the screen?", f"Not from about {sharp:.0f} ft or farther with normal eyesight. This comes from the screen size and its {res} dots.", "क्या स्क्रीन के बिंदु दिखेंगे?", f"सामान्य नज़र से करीब {sharp:.0f} फ़ुट या उससे दूर से नहीं। यह हिसाब स्क्रीन के साइज़ और {res} बिंदुओं से है।")
        if f["p"] in {"LED", "QLED"}:
            q("Does it have local dimming?", "The page we read does not list it, so assume it does not. Dark scenes may look greyish in a dark room.", "क्या इसमें लोकल डिमिंग है?", "जो पेज हमने पढ़ा, उसमें नहीं लिखा, इसलिए मान लें कि नहीं है। अँधेरे कमरे में काला रंग थोड़ा स्लेटी लग सकता है।")
        elif f.get("zones"):
            q("How many dimming zones does it have?", f"{f['zones']}, says {b} India. More zones let dark and bright parts of a scene differ more.", "इसमें कितने डिमिंग ज़ोन हैं?", f"{b} India के मुताबिक {f['zones']}। ज़्यादा ज़ोन हों तो एक ही सीन में अँधेरा और उजाला बेहतर दिखता है।")
        elif f.get("nodim"):
            q("Does it have local dimming?", f"No. {b}’s page lists Mini LED but says “Local Dimming: No”. Check a dark scene in the shop.", "क्या इसमें लोकल डिमिंग है?", f"नहीं। {b} के पेज पर Mini LED लिखा है, पर “Local Dimming: No” भी लिखा है। दुकान पर एक डार्क सीन ज़रूर देखें।")
        elif f["p"] == "OLED":
            q("Can an OLED screen get burn-in?", "A still logo at high brightness for many hours can leave a mark. Mixed viewing lowers the risk. Do not leave one paused picture on for hours.", "क्या OLED स्क्रीन पर निशान पड़ सकता है?", "घंटों तेज़ ब्राइटनेस पर एक ही लोगो रहे तो निशान पड़ सकता है। अलग-अलग चीज़ें देखने से खतरा कम रहता है। रुकी हुई तस्वीर घंटों न छोड़ें।")
        if f.get("hdr"):
            dv = "Dolby Vision" in f["hdr"]
            q("Which HDR formats does it support?", f"{f['hdr']}.", "यह कौन से HDR चलाता है?", f"{f['hdr']}।")
            if f.get("dvconf"):
                q("Does it have Dolby Vision?", "Sources differ. Our older record says yes; Croma’s listing shows HDR10 only. Ask to see the Dolby Vision sign when a film starts.", "क्या इसमें Dolby Vision है?", "स्रोत अलग बात कहते हैं। हमारे पुराने रिकॉर्ड में हाँ है, Croma की लिस्टिंग में सिर्फ़ HDR10। फ़िल्म शुरू होने पर Dolby Vision का निशान दिखाने को कहें।")
            else:
                other = next((t for t in sorted(self.tvs, key=lambda t: (cost(t) is None, cost(t) or 0)) if group(t["size"]) == group(s) and "Dolby Vision" in (t["f"].get("hdr") or "") and t is not self.tv), None)
                q("Does it have Dolby Vision?", "Yes." if dv else "It is not in the list we read." + (f" For Dolby Vision near this size see {self.show(other)}." if other else ""), "क्या इसमें Dolby Vision है?", "हाँ।" if dv else "जो सूची हमने पढ़ी, उसमें नहीं है।" + (f" इसी साइज़ में Dolby Vision के लिए {self.show(other)} देखें।" if other else ""))
            q("Does HDR mean a very bright picture?", "No. HDR support means it can read the signal. We found no measured brightness for this India model.", "क्या HDR का मतलब बहुत चमकीली तस्वीर है?", "नहीं। HDR का मतलब है कि TV वह सिग्नल पढ़ सकता है। इस भारतीय मॉडल की नापी हुई ब्राइटनेस हमें नहीं मिली।")
        if rate(f, self.hi):
            q("What is the refresh rate?", rate(f, False) + ".", "रिफ़्रेश रेट कितना है?", rate(f, True) + "।")
        if f.get("dlg"):
            q("It says 120 Hz in ads. Is that true?", f"{b} lists a DLG 120 Hz mode. The panel itself is 60 Hz, so it is not a real 4K 120 Hz screen.", "विज्ञापन में 120 Hz लिखा है। क्या यह सच है?", f"{b} DLG 120 Hz मोड बताता है। असली पैनल 60 Hz का है, इसलिए यह सच्ची 4K 120 Hz स्क्रीन नहीं है।")
        q("Is it good for cricket?", ("Yes. The fast screen helps moving shots, if the channel is sharp. " if fast(f) else "Yes for normal viewing. ") + "In the shop, play a live match and watch the ball as the camera moves.", "क्या क्रिकेट के लिए अच्छा है?", ("हाँ। तेज़ स्क्रीन घूमते शॉट में मदद करती है, बशर्ते चैनल साफ़ हो। " if fast(f) else "रोज़ देखने के लिए हाँ। ") + "दुकान पर लाइव मैच चलवाएँ और कैमरा घूमते समय गेंद देखें।")
        q("Will normal DTH channels look good on it?", "HD channels will look fine." + (" SD channels look softer on a big 4K screen, because a small picture is stretched." if s >= 50 else " SD channels look a little soft."), "क्या आम DTH चैनल इस पर अच्छे दिखेंगे?", "HD चैनल अच्छे दिखेंगे।" + (" बड़ी 4K स्क्रीन पर SD चैनल धुँधले लगते हैं, क्योंकि छोटी तस्वीर खिंचती है।" if s >= 50 else " SD चैनल थोड़े धुँधले लगेंगे।"))
        q("Is it good in a bright room?", {"LED": "Do not place it opposite a window. A plain LED TV struggles most with sunlight.", "QLED": "Better colour than plain LED, but a window opposite the screen will still show. Use a curtain.", "Mini-LED": "Mini LED is the safer type for bright rooms. Still check reflections from your seat.", "QD Mini-LED": "Yes, this type suits bright rooms. Still check reflections from your seat.", "OLED": "Best in a dim or evening room. If a window faces it, use a curtain."}[f["p"]],
          "रोशनी वाले कमरे में कैसा रहेगा?", {"LED": "इसे खिड़की के सामने न लगाएँ। धूप में साधारण LED सबसे कमज़ोर पड़ता है।", "QLED": "रंग साधारण LED से अच्छे हैं, पर सामने की खिड़की फिर भी चमकेगी। परदा लगाएँ।", "Mini-LED": "रोशनी वाले कमरे के लिए Mini LED बेहतर किस्म है। फिर भी अपनी सीट से चमक जाँचें।", "QD Mini-LED": "हाँ, यह किस्म रोशनी वाले कमरे के लिए ठीक है। फिर भी अपनी सीट से चमक जाँचें।", "OLED": "कम रोशनी या शाम के लिए सबसे अच्छा। सामने खिड़की हो तो परदा लगाएँ।"}[f["p"]])
        if self.p["better"]:
            q("Which TV near this size has a better screen?", f"{self.tell('better')}. {line(self.p['better'], False)}.", "इसी साइज़ के आसपास बेहतर स्क्रीन किसकी है?", f"{self.tell('better')}। {line(self.p['better'], True)}।")
        q("Which picture mode should I use?", "Cinema or Filmmaker for films, Sports for matches, Game for a console. Keep Vivid for strong daylight.", "कौन सा पिक्चर मोड लगाऊँ?", "फ़िल्म के लिए Cinema या Filmmaker, मैच के लिए Sports, कंसोल के लिए Game। Vivid सिर्फ़ तेज़ धूप में।")

        # 4. distance and space
        g("Size, distance and space", "साइज़, दूरी और जगह")
        pw, ph = screen(s)
        q(f"How far should I sit from a {s}-inch TV?", f"About {lo} to {up} ft. There the screen fills {view(s, up):.0f}° to {view(s, lo):.0f}° of your view.", f"{s} इंच TV कितनी दूर से देखें?", f"करीब {lo} से {up} फ़ुट। इतनी दूरी से स्क्रीन आपकी नज़र का {view(s, up):.0f}° से {view(s, lo):.0f}° हिस्सा भरती है।")
        for feet in ((6, 8) if near == 32 else (4, 8, 10) if near == 43 else (5, 10) if near == 50 else (6, 10, 12) if near == 55 else (7, 12) if near == 65 else (8, 14)):
            angle = view(s, feet)
            ok = lo <= feet <= up
            q(f"Is {s} inches right for {feet} feet?", "Yes. That is a good seat for it." if ok else (f"It will feel large: the screen fills {angle:.0f}° of your view." if feet < lo else f"It will look small: the screen fills only {angle:.0f}° of your view." + self.for_seat(feet, False)),
              f"{feet} फ़ुट दूरी के लिए {s} इंच ठीक है?", "हाँ। इसके लिए यह अच्छी सीट है।" if ok else (f"बड़ा लगेगा: स्क्रीन नज़र का {angle:.0f}° भर देगी।" if feet < lo else f"छोटा दिखेगा: स्क्रीन नज़र का सिर्फ़ {angle:.0f}° भरेगी।" + self.for_seat(feet, True)))
        q(f"How wide is a {s}-inch TV in feet and cm?", f"The picture is about {pw:.0f} × {ph:.0f} cm, or {pw / 30.48:.1f} × {ph / 30.48:.1f} ft." + (f" This TV’s body is {num(self.width)} cm wide." if self.body or f.get("st") else ""), f"{s} इंच TV फ़ुट और सेमी में कितना चौड़ा है?", f"तस्वीर करीब {pw:.0f} × {ph:.0f} सेमी, यानी {pw / 30.48:.1f} × {ph / 30.48:.1f} फ़ुट।" + (f" इस TV की बॉडी {num(self.width)} सेमी चौड़ी है।" if self.body or f.get("st") else ""))
        if f.get("nos") or f.get("st"):
            q("What are its exact dimensions?", " ".join(x for x in (f"Without stand: {dims(f['nos'], False)}." if f.get("nos") else "", f"With stand: {dims(f['st'], False)}." if f.get("st") else "") if x) + " Width, height, depth.", "इसका सही माप क्या है?", " ".join(x for x in (f"बिना स्टैंड: {dims(f['nos'], True)}।" if f.get("nos") else "", f"स्टैंड सहित: {dims(f['st'], True)}।" if f.get("st") else "") if x) + " चौड़ाई, ऊँचाई, गहराई।")
        if f.get("feet"):
            wide = f["feet"] > 60
            q("How wide should the table be?", f"The stand is {num(f['feet'])} cm wide" + (", so the top must be wider than that." if wide else ", so a narrow table can hold it.") + f" The TV itself is {num(self.width)} cm wide.", "टेबल कितनी चौड़ी होनी चाहिए?", f"स्टैंड {num(f['feet'])} सेमी चौड़ा है" + (", इसलिए टेबल उससे चौड़ी हो।" if wide else ", इसलिए छोटी टेबल भी चलेगी।") + f" TV खुद {num(self.width)} सेमी चौड़ा है।")
        else:
            q("How wide should the table be?", f"Take a table as wide as the TV, about {math.ceil(self.width)} cm. We found no figure for the gap between its feet, so ask the shop.", "टेबल कितनी चौड़ी होनी चाहिए?", f"TV जितनी चौड़ी टेबल लें, करीब {math.ceil(self.width)} सेमी। पैरों के बीच की दूरी हमें नहीं मिली, दुकान से पूछ लें।")
        if f.get("st"):
            q("How deep should the table be?", f"The stand is {num(f['st'][2])} cm deep. Keep at least {math.ceil(f['st'][2] / 5) * 5 + 5} cm.", "टेबल कितनी गहरी होनी चाहिए?", f"स्टैंड {num(f['st'][2])} सेमी गहरा है। कम से कम {math.ceil(f['st'][2] / 5) * 5 + 5} सेमी रखें।")
            q("Will it fit in my cabinet?", f"Keep an opening of about {math.ceil(f['st'][0] + 10)} × {math.ceil(f['st'][1] + 5)} cm, so air can pass around it.", "क्या यह मेरे कैबिनेट में आएगा?", f"करीब {math.ceil(f['st'][0] + 10)} × {math.ceil(f['st'][1] + 5)} सेमी की खुली जगह रखें, ताकि हवा निकलती रहे।")
        mount = 105
        if self.body:
            q("How high should I mount it?", f"Put the centre of the screen near your seated eye level, about 100 to 110 cm from the floor. The lower edge is then about {max(0, mount - self.body[1] / 2):.0f} cm up.", "इसे दीवार पर कितना ऊँचा लगाऊँ?", f"स्क्रीन का बीच बैठे हुए आँख की सीध में रखें, ज़मीन से करीब 100 से 110 सेमी। तब नीचे का किनारा करीब {max(0, mount - self.body[1] / 2):.0f} सेमी पर होगा।")
        if f.get("kg") or f.get("kgs"):
            q("How heavy is it?", " ".join(x for x in (f"{num(f['kg'])} kg without the stand." if f.get("kg") else "", f"{num(f['kgs'])} kg with it." if f.get("kgs") and f.get("kg") else f"{num(f['kgs'])} kg with the stand." if f.get("kgs") else "") if x) + (" Two people should lift it." if s >= 50 else ""), "इसका वज़न कितना है?", " ".join(x for x in (f"बिना स्टैंड {num(f['kg'])} किलो।" if f.get("kg") else "", f"स्टैंड सहित {num(f['kgs'])} किलो।" if f.get("kgs") else "") if x) + (" इसे दो लोग मिलकर उठाएँ।" if s >= 50 else ""))
        if f.get("vesa"):
            q("Which wall bracket fits?", f"One with VESA {f['vesa']} mm, rated well above the TV’s weight.", "कौन सा वॉल ब्रैकेट लगेगा?", f"VESA {f['vesa']} mm वाला, जो TV के वज़न से काफ़ी ज़्यादा भार उठाए।")
        if f.get("nos"):
            q("How thick is it?", f"{num(f['nos'][2])} cm at its deepest, without the stand. Add the bracket’s depth on a wall.", "यह कितना मोटा है?", f"बिना स्टैंड सबसे मोटी जगह पर {num(f['nos'][2])} सेमी। दीवार पर ब्रैकेट की गहराई और जोड़ें।")
        for other, role in ((p, r) for p, r in ((self.p["smaller"], "smaller"), (self.p["bigger"], "bigger")) if p):
            o = other["size"]
            grow = round((max(o, s) / min(o, s)) ** 2 * 100 - 100)
            q(f"Should I buy {min(o, s)} or {max(o, s)} inches?", f"A {max(o, s)}-inch picture is about {grow}% larger. " + (f"Take {o} if you sit {SEAT[o][0]} to {SEAT[o][1]} ft away: {self.tell(role)}."), f"{min(o, s)} इंच लूँ या {max(o, s)} इंच?", f"{max(o, s)} इंच की तस्वीर करीब {grow}% बड़ी होती है। " + (f"{SEAT[o][0]} से {SEAT[o][1]} फ़ुट दूर बैठते हैं तो {o} इंच लें: {self.tell(role)}।"))
        if s >= 55:
            q("Will the box fit in the lift?", "Ask the shop for the carton’s size. It is larger than the TV. Measure the lift, the stairs and your door before delivery day.", "क्या डिब्बा लिफ्ट में आएगा?", "दुकान से डिब्बे का माप लें। वह TV से बड़ा होता है। डिलीवरी से पहले लिफ्ट, सीढ़ी और दरवाज़ा नाप लें।")

        # 5. sound
        g("Sound", "आवाज़")
        if f.get("w"):
            q("How many watts is the sound?", f"{f['w']} W" + (f", {f['ch']} channel." if f.get("ch") else "."), "आवाज़ कितने वॉट की है?", f"{f['w']} W" + (f", {f['ch']} चैनल।" if f.get("ch") else "।"))
            q(f"Is {f['w']} W enough?", "Enough for a small room at low volume." if f["w"] <= 16 else "Usually enough for a bedroom. A hall with a fan running may need a soundbar." if f["w"] <= 24 else "Usually enough for a normal living room." if f["w"] < 40 else "Yes for most living rooms. A soundbar becomes a choice, not a need.", f"क्या {f['w']} W काफ़ी है?", "छोटे कमरे में कम आवाज़ पर काफ़ी है।" if f["w"] <= 16 else "बेडरूम के लिए आम तौर पर काफ़ी है। पंखे वाले हॉल में साउंडबार लग सकता है।" if f["w"] <= 24 else "आम हॉल के लिए काफ़ी है।" if f["w"] < 40 else "ज़्यादातर हॉल के लिए हाँ। साउंडबार ज़रूरी नहीं, शौक की बात है।")
        q("Does it have Dolby Atmos?", "Yes, it is listed. Built-in speakers cannot give real overhead sound, though." if f.get("atmos") else "It is not listed on the page we read.", "क्या इसमें Dolby Atmos है?", "हाँ, लिखा है। पर TV के अपने स्पीकर छत से आती असली आवाज़ नहीं दे सकते।" if f.get("atmos") else "जो पेज हमने पढ़ा, उसमें नहीं लिखा।")
        if f.get("ch") and f["ch"] in {"2.1", "2.2", "4.2", "4.2.2"}:
            q("Does it have a woofer?", f"Yes. In {f['ch']}, the number after the first dot is for bass speakers.", "क्या इसमें वूफ़र है?", f"हाँ। {f['ch']} में पहले बिंदु के बाद वाला अंक बेस स्पीकर का है।")
        if f.get("earc") or f.get("arc"):
            port = f" Use {f['earc']}." if isinstance(f.get("earc"), str) else " Use the HDMI port marked eARC or ARC."
            port_hi = f" {f['earc']} में लगाएँ।" if isinstance(f.get("earc"), str) else " eARC या ARC लिखे HDMI पोर्ट में लगाएँ।"
            q("Which port is for a soundbar?", ("It supports eARC." if f.get("earc") else "It supports ARC.") + port, "साउंडबार किस पोर्ट में लगेगा?", ("इसमें eARC है।" if f.get("earc") else "इसमें ARC है।") + port_hi)
        if f.get("bt"):
            q("Can I use Bluetooth earphones or speakers?", "Yes, it has Bluetooth. Sound can come slightly late, so use a cable for films if you notice it.", "क्या ब्लूटूथ ईयरफ़ोन या स्पीकर चलेगा?", "हाँ, इसमें ब्लूटूथ है। आवाज़ ज़रा देर से आ सकती है; फ़िल्म में ऐसा लगे तो तार वाला लगाएँ।")
        if f.get("opt"):
            q("Can I connect an old home theatre?", "Yes, through the optical audio port.", "क्या पुराना होम थिएटर जुड़ेगा?", "हाँ, ऑप्टिकल ऑडियो पोर्ट से।")
        if f.get("hp"):
            q("Does it have a headphone jack?", f"Yes, {b} lists one.", "क्या इसमें हेडफ़ोन जैक है?", f"हाँ, {b} एक जैक बताता है।")
        if self.p["loud"]:
            q("Which TV near this size is louder?", f"{self.tell('loud')}. {line(self.p['loud'], False)}.", "इसी साइज़ में ज़्यादा आवाज़ वाला कौन सा है?", f"{self.tell('loud')}। {line(self.p['loud'], True)}।")
        q("How can I make voices clearer?", "Choose the news or clear-voice sound mode, and keep the TV out of a deep cabinet.", "डायलॉग साफ़ कैसे सुनाई दें?", "न्यूज़ या क्लियर वॉइस मोड लगाएँ, और TV को गहरे कैबिनेट में न रखें।")

        # 6. gaming
        g("Gaming and PC", "गेमिंग और PC")
        if fast(f) and f.get("h21"):
            q("Is it good for PS5?", "Yes. It takes 4K at 120 Hz. Turn on 120 Hz output in the PS5 settings and use the cable that came with it.", "क्या PS5 के लिए अच्छा है?", "हाँ। यह 4K 120 Hz लेता है। PS5 की सेटिंग में 120 Hz चालू करें और उसी के साथ मिला केबल लगाएँ।")
        elif hz:
            q("Is it good for PS5?", ("It is listed at 120 Hz or more, but confirm that an HDMI port takes 4K at 120 Hz." if fast(f) else f"Yes for normal play. The panel is {hz} Hz, so games will not show their 120 fps modes." + self.see("game", " For that see {}.")), "क्या PS5 के लिए अच्छा है?", ("इसमें 120 Hz या ज़्यादा लिखा है, पर पक्का करें कि HDMI पोर्ट 4K 120 Hz लेता है।" if fast(f) else f"साधारण खेल के लिए हाँ। पैनल {hz} Hz का है, इसलिए 120 fps वाला मोड नहीं दिखेगा।" + self.see("game", hi=" उसके लिए {} देखें।")))
        q("Is it good for Xbox?", "Yes, at 4K 120 Hz." if fast(f) and f.get("h21") else "Yes for normal play." + ("" if f["res"] == "4K" else f" The picture will be {res}, not 4K."), "क्या Xbox के लिए अच्छा है?", "हाँ, 4K 120 Hz पर।" if fast(f) and f.get("h21") else "साधारण खेल के लिए हाँ।" + ("" if f["res"] == "4K" else f" तस्वीर {res} होगी, 4K नहीं।"))
        q("Does it have VRR?", "Yes, it is listed. VRR smooths games when the frame rate changes." if f.get("vrr") else "It is not on the page we read.", "क्या इसमें VRR है?", "हाँ, लिखा है। गेम के फ़्रेम ऊपर-नीचे हों तो VRR तस्वीर को सहज रखता है।" if f.get("vrr") else "जो पेज हमने पढ़ा, उसमें नहीं है।")
        if f.get("allm"):
            q("What does ALLM do?", "It turns on Game mode by itself when a console starts. It does not raise the refresh rate.", "ALLM क्या करता है?", "कंसोल चालू होते ही गेम मोड अपने आप लग जाता है। इससे रिफ़्रेश रेट नहीं बढ़ता।")
        if s <= 55:
            ppi = math.hypot(*{"4K": (3840, 2160), "FHD": (1920, 1080), "HD": (1366, 768)}[f["res"]]) / s
            q("Can I use it as a computer monitor?", f"It has about {ppi:.0f} dots per inch. " + ("Text stays readable." if ppi >= 75 else "Text will look rough up close, so use it for video, not office work."), "क्या इसे कंप्यूटर मॉनिटर बना सकते हैं?", f"इसमें एक इंच में करीब {ppi:.0f} बिंदु हैं। " + ("लिखा हुआ ठीक पढ़ा जाएगा।" if ppi >= 75 else "पास से लिखावट खुरदरी लगेगी, इसलिए वीडियो के लिए लें, दफ़्तर के काम के लिए नहीं।"))
        q("What is its input lag?", "We found no figure for this India model. Use Game mode for the quickest response.", "इनपुट लैग कितना है?", "इस भारतीय मॉडल का आँकड़ा हमें नहीं मिला। सबसे तेज़ जवाब के लिए गेम मोड लगाएँ।")

        # 7. smart
        g("Smart features, apps and remote", "स्मार्ट फ़ीचर, ऐप और रिमोट")
        os = f.get("os") or ""
        if os:
            google = "Google" in os or "Android" in os
            q("Is it a Google TV?", (f"Yes, it runs {os}." if google else f"No. It runs {os}."), "क्या यह Google TV है?", (f"हाँ, इसमें {os} है।" if google else f"नहीं। इसमें {os} है।"))
            q("Can I install apps from Google Play?", "Yes, apps made for TV." if google else f"No. {os} has its own app store. Look for your three main apps in the shop." + self.see("google", " For Google TV see {}."), "क्या Google Play से ऐप डाल सकते हैं?", "हाँ, TV के लिए बने ऐप।" if google else f"नहीं। {os} का अपना ऐप स्टोर है। दुकान पर अपने तीन ज़रूरी ऐप खोजकर देखें।" + self.see("google", hi=" Google TV के लिए {} देखें।"))
        elif f.get("osc"):
            q("Which smart system does it have?", f"Sources differ: {f['osc']}. Ask the shop to turn it on before you pay.", "इसमें कौन सा सिस्टम है?", "स्रोत अलग बात कहते हैं: पुराने रिकॉर्ड में Google TV, नई लिस्टिंग में VIDAA। पैसे देने से पहले दुकान पर चलवाकर देखें।")
        q("Will Netflix, Prime Video, JioHotstar and SonyLIV work?", "Do not go by a logo on the box. Ask the shop to open each app you pay for on this TV.", "क्या Netflix, Prime Video, JioHotstar और SonyLIV चलेंगे?", "डिब्बे पर बने लोगो पर न जाएँ। जिन ऐप का पैसा देते हैं, वे इसी TV पर खुलवाकर देखें।")
        q("What if an app is missing?", "A streaming stick in an HDMI port adds it. It uses one port and a second remote.", "कोई ऐप न मिले तो?", "HDMI पोर्ट में स्ट्रीमिंग स्टिक लगा लें। इसमें एक पोर्ट और दूसरा रिमोट लगता है।")
        if f.get("remote"):
            q("Which remote comes with it?", f"{f['remote']}." + (" LG’s page also has a note that it is sold separately, so check the box list." if f.get("rnote") else ""), "इसके साथ कौन सा रिमोट मिलता है?", f"{w(f['remote'])}।" + (" LG के पेज पर एक नोट इसे अलग से बिकने वाला भी बताता है, इसलिए बॉक्स की सूची जाँच लें।" if f.get("rnote") else ""))
        elif f.get("rnote"):
            q("Does the Magic Remote come in the box?", "LG’s page lists the AI Magic Remote, but a note says it is sold separately. Ask the shop before you pay.", "क्या Magic Remote डिब्बे में मिलता है?", "LG के पेज पर AI Magic Remote लिखा है, पर एक नोट उसे अलग से बिकने वाला बताता है। पैसे देने से पहले दुकान से पूछें।")
        if f.get("voice"):
            q("Does it have voice control?", f"Yes: {f['voice']}.", "क्या आवाज़ से चलता है?", f"हाँ: {w(f['voice'])}।")
        if f.get("cast"):
            q("Can I show my phone on it?", f"Yes. Listed: {f['cast']}.", "क्या फ़ोन की स्क्रीन इस पर दिखेगी?", f"हाँ। इसमें यह लिखा है: {w(f['cast'])}।")
        if f.get("up"):
            q("For how long will it get updates?", f"{b} says up to {f['up']} years of system upgrades. Read the terms for your model.", "अपडेट कितने साल मिलेंगे?", f"{b} के मुताबिक {f['up']} साल तक सिस्टम अपग्रेड। अपने मॉडल की शर्तें पढ़ लें।")
        if f.get("mem"):
            low = f["mem"].startswith("1")
            q("How much RAM and storage does it have?", f"{f['mem']}." + (" That is small: keep only the apps you use." if low else ""), "RAM और स्टोरेज कितनी है?", f"{f['mem']}।" + (" यह कम है: सिर्फ़ काम के ऐप रखें।" if low else ""))
        q("Does it work without the internet?", "Yes. DTH, cable, USB and HDMI devices work. Apps and updates need the internet.", "क्या बिना इंटरनेट चलेगा?", "हाँ। DTH, केबल, USB और HDMI वाले डिवाइस चलेंगे। ऐप और अपडेट के लिए इंटरनेट चाहिए।")
        if f["res"] == "4K":
            q("What internet speed do I need for 4K?", 'Netflix <a href="https://help.netflix.com/en/node/306" rel="nofollow noopener">advises</a> 15 Mbps or more.', "4K के लिए कितनी इंटरनेट स्पीड चाहिए?", 'Netflix 15 Mbps या ज़्यादा की <a href="https://help.netflix.com/en/node/306" rel="nofollow noopener">सलाह देता है</a>।')

        # 8. ports
        g("DTH, ports and connections", "DTH, पोर्ट और कनेक्शन")
        if f.get("hdmi"):
            q("How many HDMI ports does it have?", f"{f['hdmi']}." + (" A set-top box and a soundbar fill both." if f["hdmi"] == 2 else " A set-top box, a soundbar and a console can stay connected."), "इसमें कितने HDMI पोर्ट हैं?", f"{f['hdmi']}।" + (" सेट-टॉप बॉक्स और साउंडबार में दोनों भर जाएँगे।" if f["hdmi"] == 2 else " सेट-टॉप बॉक्स, साउंडबार और कंसोल एक साथ लगे रह सकते हैं।"))
        if f.get("usb"):
            q("How many USB ports does it have?", f"{f['usb']}. Use {'it' if f['usb'] == 1 else 'them'} for a pen drive. Test one of your own files in the shop.", "इसमें कितने USB पोर्ट हैं?", f"{f['usb']}। पेन ड्राइव के लिए काम आता है। दुकान पर अपनी एक फ़ाइल चलाकर देखें।")
        q("Will my Tata Play, Airtel or Dish TV box work?", "Yes, through HDMI. If your old box has only the three-colour cable, check for an AV input first.", "क्या मेरा Tata Play, Airtel या Dish TV बॉक्स चलेगा?", "हाँ, HDMI से। पुराने बॉक्स में सिर्फ़ तीन रंग वाली तार हो तो पहले AV इनपुट देख लें।")
        if f.get("tuner"):
            q("Can I watch channels without a set-top box?", f"It has built-in tuners ({f['tuner']}), so it can receive open channels. Paid packs still need the operator’s box.", "क्या बिना सेट-टॉप बॉक्स चैनल दिखेंगे?", f"इसमें अपना ट्यूनर है ({w(f['tuner'])}), इसलिए खुले चैनल आ सकते हैं। पैसे वाले पैक के लिए कंपनी का बॉक्स चाहिए।")
        if f.get("wifi"):
            q("Which Wi-Fi does it support?", (f"{f['wifi']}." if f["wifi"] != "Yes" else "It has Wi-Fi. The page we read does not name the version.") + (" An Ethernet port is there too." if f.get("eth") else ""), "इसमें कौन सा Wi-Fi है?", (f"{w(f['wifi'])}।" if f["wifi"] != "Yes" else "Wi-Fi है। कौन सा वर्ज़न, यह पेज पर नहीं लिखा।") + (" ईथरनेट पोर्ट भी है।" if f.get("eth") else ""))
        q("Can I connect a laptop?", "Yes, with an HDMI cable. A laptop with only USB-C needs an adapter.", "क्या लैपटॉप जुड़ेगा?", "हाँ, HDMI केबल से। सिर्फ़ USB-C वाले लैपटॉप के लिए अडैप्टर चाहिए।")
        q("Which HDMI cable do I need?", ('For 4K at 120 Hz use an Ultra High Speed cable.' if f.get("h21") else 'For 4K at 60 Hz use a <a href="https://www.hdmi.org/spec/premiumcable" rel="nofollow noopener">Premium High Speed</a> cable.' if f["res"] == "4K" else "Any good High Speed HDMI cable is enough."), "कौन सा HDMI केबल लूँ?", ("4K 120 Hz के लिए Ultra High Speed केबल लें।" if f.get("h21") else '4K 60 Hz के लिए <a href="https://www.hdmi.org/spec/premiumcable" rel="nofollow noopener">Premium High Speed</a> केबल लें।' if f["res"] == "4K" else "कोई भी अच्छा High Speed HDMI केबल काफ़ी है।"))

        # 9. comparisons, made from the two TVs' facts
        g("Compared with other TVs", "दूसरे TV से तुलना", False)
        rivals = [t for t in sorted(self.tvs, key=lambda t: (t["size"] != s, abs(RANK[t["f"]["p"]] - RANK[f["p"]]), cost(t) is None, abs((cost(t) or 0) - (own or cost(t) or 0)), t["name"])) if t is not self.tv and group(t["size"]) == group(s)][:7]
        for t in rivals:
            q(f"{n} or {t['name']}?", self.versus(t, False), f"{n} या {t['name']}?", self.versus(t, True))
        q("LED, QLED, Mini LED or OLED: what is the difference?", "LED is the basic type. QLED adds richer colour. Mini LED controls light better. OLED has the deepest blacks and costs the most.", "LED, QLED, Mini LED और OLED में क्या फ़र्क है?", "LED सबसे साधारण है। QLED में रंग गहरे होते हैं। Mini LED रोशनी बेहतर सँभालता है। OLED का काला सबसे गहरा होता है और दाम सबसे ज़्यादा।")
        q("Which TVs are people in India buying now?", 'QLED was about 30% of smart-TV shipments in January to March 2026, up from 14% a year earlier, <a href="https://www.editorji.com/amp/tech-news/india-s-tv-market-is-shrinking-but-demand-for-bigger-better-tvs-is-growing-1791192661075" rel="nofollow noopener">Editorji reported</a>. Plain LED was still the largest group at 63%.', "भारत में लोग अभी कौन से TV खरीद रहे हैं?", '<a href="https://www.editorji.com/amp/tech-news/india-s-tv-market-is-shrinking-but-demand-for-bigger-better-tvs-is-growing-1791192661075" rel="nofollow noopener">Editorji के मुताबिक</a> जनवरी से मार्च 2026 में बिकने भेजे गए स्मार्ट TV में QLED करीब 30% था, एक साल पहले 14% था। साधारण LED फिर भी 63% के साथ सबसे आगे था।')

        # 10. delivery and care
        g("Delivery, fitting, warranty and care", "डिलीवरी, फ़िटिंग, वारंटी और देखभाल")
        if f.get("war"):
            q("What is the warranty?", self_war(self, False), "वारंटी कितनी है?", self_war(self, True))
        else:
            q("What is the warranty?", "The page we read does not state it. Get the term for this exact model written on the bill.", "वारंटी कितनी है?", "जो पेज हमने पढ़ा, उसमें नहीं लिखी। इसी मॉडल की अवधि बिल पर लिखवा लें।")
        q("Does the warranty cover a cracked screen?", "Do not count on it. Open the box in front of the delivery person.", "टूटी स्क्रीन पर वारंटी मिलती है?", "इसके भरोसे न रहें। डिलीवरी वाले के सामने ही डिब्बा खोलें।")
        q("Is installation free?", "It depends on the store. Ask who will fit it, on which day, and what the wall bracket costs.", "क्या इंस्टॉलेशन मुफ़्त है?", "यह दुकान पर निर्भर है। पूछें कि कौन लगाएगा, किस दिन, और ब्रैकेट कितने का है।")
        q("What should I check at delivery?", f"Match {code} on the box and the bill. Look for cracks, turn it on, look for lines or dead dots, and count the ports.", "डिलीवरी पर क्या जाँचूँ?", f"डिब्बे और बिल पर {code} मिलाएँ। दरार देखें, TV चालू करें, लकीर या मरे हुए बिंदु देखें और पोर्ट गिनें।")
        q("How much electricity does it use?", "We found no running figure on the page. Read the energy label on the TV in the shop.", "बिजली कितनी खाता है?", "पेज पर चलने का आँकड़ा नहीं मिला। दुकान पर TV का एनर्जी लेबल पढ़ें।")
        q("Do I need a stabiliser?", "If your area has sharp voltage jumps, use a surge protector or stabiliser.", "क्या स्टेबलाइज़र चाहिए?", "आपके यहाँ वोल्टेज बहुत ऊपर-नीचे होता है तो सर्ज प्रोटेक्टर या स्टेबलाइज़र लगाएँ।")
        q("How do I clean the screen?", "Switch it off and wipe lightly with a dry, soft cloth. Do not spray liquid on it.", "स्क्रीन कैसे साफ़ करूँ?", "TV बंद करके सूखे, मुलायम कपड़े से हल्के हाथ से पोंछें। सीधे कोई लिक्विड न छिड़कें।")
        q("Can I return it if I do not like it?", "Many stores only replace a faulty TV. Read the return line before you pay.", "पसंद न आए तो वापस हो जाएगा?", "कई दुकानें सिर्फ़ खराब TV बदलती हैं। पैसे देने से पहले वापसी की शर्त पढ़ें।")
        return groups

    def versus(self, other: dict, hi: bool) -> str:
        a, b, out = self.f, other["f"], []
        me, you = self.name, self.show(other)
        if a["p"] != b["p"]:
            top, low = (me, you) if RANK[a["p"]] > RANK[b["p"]] else (you, me)
            tk, lk = (kind(a), kind(b)) if RANK[a["p"]] > RANK[b["p"]] else (kind(b), kind(a))
            out.append(f"स्क्रीन में {top} आगे: {tk}, दूसरा {lk}।" if hi else f"Screen type favours {top}: {tk} against {lk}.")
        if a["res"] != b["res"]:
            out.append(f"{me} {SHORT[a['res']]} है, {other['name']} {SHORT[b['res']]}।" if hi else f"{me} is {SHORT[a['res']]}; {other['name']} is {SHORT[b['res']]}.")
        if a.get("hz") and b.get("hz") and a["hz"] != b["hz"]:
            out.append(f"रिफ़्रेश रेट {a['hz']} Hz और {b['hz']} Hz।" if hi else f"Refresh rate is {a['hz']} Hz against {b['hz']} Hz.")
        if a.get("w") and b.get("w") and a["w"] != b["w"]:
            out.append(f"आवाज़ {a['w']} W और {b['w']} W।" if hi else f"Sound is {a['w']} W against {b['w']} W.")
        if a.get("os") and b.get("os") and a["os"].split()[0] != b["os"].split()[0]:
            out.append(f"सिस्टम {a['os']} और {b['os']}।" if hi else f"One runs {a['os']}, the other {b['os']}.")
        if a.get("hdmi") and b.get("hdmi") and a["hdmi"] != b["hdmi"]:
            out.append(f"HDMI पोर्ट {a['hdmi']} और {b['hdmi']}।" if hi else f"HDMI ports: {a['hdmi']} against {b['hdmi']}.")
        if len(out) == 0:
            out.append("कागज़ पर दोनों लगभग बराबर हैं। दाम, वारंटी और सर्विस देखकर चुनें।" if hi else "They are close on paper. Decide by price, warranty and service.")
        if you not in " ".join(out):
            out.append(f"{you} देखें।" if hi else f"See {you}.")
        return " ".join(out)


def self_war(page: Page, hi: bool) -> str:
    f = page.f
    if f["kind"] == "maker":
        return (f"{page.brand} India के मुताबिक: {page.warranty()}। बिल पर भी लिखवा लें।" if hi else f"{page.brand} India states: {page.warranty()}. Get it on the bill too.")
    return (f"लिस्टिंग में {page.warranty()} लिखी है। कंपनी से या बिल पर पक्का करें।" if hi else f"The listing says {page.warranty()}. Confirm it on the bill.")
