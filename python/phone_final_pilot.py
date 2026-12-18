"""Apply the shared, source-led pilot to three existing model routes only."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit
import re

from python import phone_final_pilot_oppo as oppo
from python import phone_final_g45 as g45
from python import phone_final_early as early
from python import phone_final_later as later
from python import phone_final_boltt as boltt
from python import phone_final_next as upcoming
from python import phone_final_more as more
from python import phone_final_budget_next as budget_next
from python import phone_final_budget_last as budget_last
from python import phone_final_mirrors as mirrors
from python import phone_final_flagships as flagships
from python import phone_final_midrange as midrange
from python import phone_final_premium as premium
from python import phone_final_more_pairs as more_pairs
from python import phone_final_redmi_samsung as redmi_samsung
from python import phone_final_galaxy_a as galaxy_a
from python import phone_final_galaxy_more as galaxy_more
from python import phone_final_galaxy_ms as galaxy_ms
from python import phone_final_vivo_galaxy as vivo_galaxy
from python import phone_final_last_models as last_models
from python import phone_final_pilot_samsung as samsung

ROUTES = {
    **{route: (lambda html, model=model, hindi=hindi: last_models.transform(html,model,hindi))
       for route,(model,hindi) in last_models.ROUTES.items()},
    **{route: (lambda html, model=model, hindi=hindi: vivo_galaxy.transform(html,model,hindi))
       for route,(model,hindi) in vivo_galaxy.ROUTES.items()},
    **{route: (lambda html, model=model, hindi=hindi: galaxy_ms.transform(html,model,hindi))
       for route,(model,hindi) in galaxy_ms.ROUTES.items()},
    "phones/under-15000/oppo-a6x-5g/": oppo.transform,
    "phones/under-15000/moto-g45-5g/": g45.transform,
    **{f"phones/under-15000/{slug}/": (lambda html, slug=slug: early.finish(html, slug)) for slug in early.DATA},
    "phones/under-15000/boltt-ace-5g/": boltt.finish,
    **{f"phones/under-15000/{slug}/": (lambda html, slug=slug: later.finish(html, slug)) for slug in later.NOW},
    **{f"phones/under-15000/{slug}/": transform for slug, transform in upcoming.TRANSFORMS.items()},
    **{f"phones/under-15000/{slug}/": transform for slug, transform in more.TRANSFORMS.items()},
    **{f"phones/under-15000/{slug}/": transform for slug, transform in budget_next.TRANSFORMS.items()},
    **{f"phones/under-15000/{slug}/": transform for slug, transform in budget_last.TRANSFORMS.items()},
    **{f'{"hi/" if hindi else ""}phones/{slug}/': (lambda html, slug=slug, hindi=hindi: mirrors.transform(html, slug, hindi)) for slug in mirrors.DATA for hindi in (False, True)},
    **{f'{"hi/" if hindi else ""}phones/{slug}/': (lambda html, slug=slug, hindi=hindi: flagships.transform(html, slug, hindi)) for slug in flagships.DATA for hindi in (False, True)},
    **{f'{"hi/" if hindi else ""}phones/{slug}/': (lambda html, slug=slug, hindi=hindi: premium.model(html, slug, hindi)) for slug in premium.DATA for hindi in (False, True) if not (hindi and slug=="oneplus-13r")},
    "phones/new-india-mobiles/motorola-signature-27/": premium.signature27,
    **{f'{"hi/" if hindi else ""}phones/{slug}/': (lambda html, slug=slug, hindi=hindi: more_pairs.regular(html, slug, hindi)) for slug in more_pairs.DATA for hindi in (False, True)},
    **{f'{"hi/" if hindi else ""}phones/{slug}/': (lambda html, slug=slug, hindi=hindi: redmi_samsung.transform(html, slug, hindi))
       for slug in redmi_samsung.DATA for hindi in (False, True)
       if (slug != "redmi-13-5g" or hindi) and (slug != "samsung-galaxy-a27-5g" or not hindi)},
    **{f'{"hi/" if hindi else ""}phones/samsung-galaxy-a{number}-5g/':
        (lambda html, number=number, hindi=hindi: galaxy_a.transform(html, number, hindi))
        for number in galaxy_a.META for hindi in (False, True)
        if (number != "27" or hindi) and (number != "56" or not hindi)},
    **{f'{"hi/" if hindi else ""}phones/samsung-galaxy-{model}/':
       (lambda html, model=model, hindi=hindi: galaxy_more.transform(html, model, hindi))
       for model in galaxy_more.M for hindi in (False, True) if (model!="f70e-5g" or not hindi)},
    "hi/phones/samsung-galaxy-a56-5g/": lambda html: galaxy_more.transform(html, "a56-5g", True),
    "hi/phones/oneplus-13r/": lambda html: more_pairs.regular(html, "oneplus-13r", True),
    "phones/redmi-13-5g/": more_pairs.redmi,
    **{f'{"hi/" if hindi else ""}phones/{slug}/': (lambda html, slug=slug, hindi=hindi: midrange.transform_pair(html, slug, hindi)) for slug in midrange.PAIRS for hindi in (False, True)},
    **{f"phones/india-sales-coverage-2026/{slug}/": (lambda html, slug=slug: midrange.sales(html, slug)) for slug in midrange.SALES},
    "phones/iphone-18-pro/": midrange.iphone18,
    "phones/samsung-galaxy-a06-5g/": lambda html: samsung.transform(html, False),
    "hi/phones/samsung-galaxy-a06-5g/": lambda html: samsung.transform(html, True),
}
CSS = '<link rel="stylesheet" href="/assets/cw-final-phone.css?v=1">'


class Protected(HTMLParser):
    """Capture metadata, genuine images and exact existing store destinations."""
    def __init__(self, markup):
        super().__init__()
        self.meta, self.stores = [], set()
        self.feed(markup)
        self.title = re.findall(r"<title\b[^>]*>.*?</title>", markup, re.I | re.S)
        self.photos = [figure for figure in re.findall(r"<figure\b[^>]*>.*?</figure>", markup, re.I | re.S)
                       if re.search(r"CC BY|model photo|लाइसेंस|source:\s*google", figure, re.I)]

    def handle_starttag(self, tag, pairs):
        data = dict(pairs)
        rel = data.get("rel", "").lower()
        if tag == "link" and rel in {"canonical", "alternate"}:
            self.meta.append((tag, rel, data.get("href"), data.get("hreflang")))
        if tag == "meta" and data.get("name", "").lower() in {"robots", "googlebot"}:
            self.meta.append((tag, data["name"], data.get("content")))
        if tag == "a" and data.get("href"):
            h = data["href"]
            domain = urlsplit(h).netloc.lower()
            if domain in {"amazon.in", "www.amazon.in", "flipkart.com", "www.flipkart.com",
                          "croma.com", "www.croma.com"} or "guru07cc-21" in h:
                self.stores.add(h)


def apply(root: Path):
    for route, transform in ROUTES.items():
        target = root / route / "index.html"
        original = target.read_text(encoding="utf-8")
        revised = transform(original)
        if original == revised:
            raise ValueError(f"Pilot did not update {route}")
        before, after = Protected(original), Protected(revised)
        if (before.title, before.meta, before.photos) != (after.title, after.meta, after.photos):
            raise ValueError(f"Protected title, indexing metadata or licensed photo changed on {route}")
        if not before.stores <= after.stores:
            raise ValueError(f"Existing store link removed from {route}: {before.stores - after.stores}")
        def body_class(m):
            attrs = m[1]
            if 'class="' in attrs:
                attrs = attrs.replace('class="', 'class="cw-final-phone ', 1)
            else:
                attrs += ' class="cw-final-phone"'
            return '<body' + attrs + '>'
        revised, count = re.subn(r'<body([^>]*)>', body_class, revised, count=1)
        if count != 1 or '</head>' not in revised:
            raise ValueError(f"Pilot page missing document structure: {route}")
        target.write_text(revised.replace('</head>', CSS + '</head>', 1), encoding='utf-8')
