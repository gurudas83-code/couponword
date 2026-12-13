"""Exact India maker evidence for one operator compatibility example."""
from html import escape

JIO = "https://www.jio.com/help/faq/mobile/jio-true-5g/about-5g/what-are-the-bands-on-which-jio-5g-is-available.html"
SOURCES = (
    ("Samsung Galaxy M17e 5G", "n28, n78",
     "/hi/phones/samsung-galaxy-m17e-5g/", "/phones/samsung-galaxy-m17e-5g/",
     "https://www.samsung.com/in/smartphones/galaxy-m/galaxy-m17e-5g-blitz-blue-128gb-sm-m076blbbins/"),
    ("vivo T4x 5G", "n28B, n78",
     "/hi/phones/vivo-t4x-5g/", "/phones/vivo-t4x-5g/",
     "https://www.vivo.com/in/products/param/t4x-5g"),
    ("realme NARZO 100x 5G", "n28B, n78",
     "/hi/phones/model-specs/realme-narzo-100x-5g-midnight/",
     "/hi/phones/model-specs/realme-narzo-100x-5g-midnight/",
     "https://www.realme.com/in/realme-narzo-100x-5g/specs"),
)

DIRECT = (
    "Start with your operator and the exact India model, not the 5G badge. The examples below show how to compare a phone’s listed bands with Jio’s published list before checking a dated price.",
    "सिर्फ़ 5G लिखा देखकर न चुनें। पहले अपना ऑपरेटर और फ़ोन का भारतीय मॉडल मिलाएँ। नीचे Jio के उदाहरण से देखें कि कंपनी की स्पेक शीट में कौन-से बैंड देखने हैं।",
)


def band_check(hi):
    title = "फ़ोन और नेटवर्क के 5G बैंड कैसे मिलाएँ?" if hi else "How to match a phone’s 5G bands to your network"
    intro = ('Jio अपनी सूची में n28, n78 और n258 बताता है। नीचे फ़ोन की भारतीय स्पेक शीट में n28 या n28B और n78 जैसे लिखे हैं, वैसे ही दिखाए हैं।'
             if hi else 'Jio lists n28, n78 and n258. The rows retain the exact n28 or n28B and n78 notation used in each phone’s India specifications.')
    caveat = ('बैंड मिलने से आपके घर पर कवरेज या स्पीड की गारंटी नहीं मिलती। खरीदने से पहले उसी मॉडल, SIM और अपने इलाके को ऑपरेटर से जाँचें।'
              if hi else 'A listed band match does not guarantee coverage or speed at your address. Confirm the exact model, SIM and local service with your operator.')
    rows = ''.join(
        f'<tr><th scope="row"><a href="{href_hi if hi else href_en}">{escape(name)}</a></th>'
        f'<td>{bands} · <a href="{maker}">{"कंपनी का स्रोत" if hi else "Manufacturer source"}</a></td></tr>'
        for name, bands, href_hi, href_en, maker in SOURCES
    )
    return (
        f'<section id="operator-band-check"><h2>{title}</h2><p>{intro} '
        f'<a href="{JIO}">{"Jio की बैंड सूची" if hi else "Jio’s band list"}</a></p>'
        '<div class="table-wrap"><table><thead><tr>'
        f'<th scope="col">{"भारतीय मॉडल" if hi else "India model"}</th>'
        f'<th scope="col">{"स्पेक शीट में दर्ज बैंड" if hi else "Bands listed by the maker"}</th></tr></thead>'
        f'<tbody>{rows}</tbody></table></div><p>{caveat}</p></section>'
    )
