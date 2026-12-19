"""One exact Indian SKU. Share templates, evidence, diagrams and math across languages."""
from __future__ import annotations

from html import escape
import json
from math import radians, tan
from pathlib import Path

ROOT = Path(__file__).parent
DATA = json.loads((ROOT.parents[1] / 'data/tv_home_K-55XR35M2.json').read_text(encoding='utf-8'))
SKU = DATA['code']
F = {key: item['value'] for key, item in DATA['facts'].items()}
CARTON = DATA['cartons'][SKU]
A = DATA['assumptions']
DATE = A['checked']
MODEL = '/tvs/sony-k-55xr35m2/'
TOOLS = {
    'distance': ('Viewing distance', 'देखने की दूरी'),
    'delivery': ('Delivery route', 'डिलीवरी का रास्ता'),
    'light': ('Wall colour & light', 'दीवार और रोशनी'),
    'voltage': ('Stabilizer check', 'स्टेबलाइज़र'),
    'gaming': ('Gaming inputs', 'गेमिंग पोर्ट'),
    'pc': ('PC & text', 'कंप्यूटर और टेक्स्ट'),
    'energy': ('Electricity bill', 'बिजली का बिल'),
    'install': ('Installation costs', 'फिटिंग का खर्च'),
}
ASSET = 'assets/tv-home'
REV = '20261219'


def distance_ft(inches):
    """Horizontal angle in 16:9. The 4K value is a minimum, not an ideal seat."""
    width = inches * 0.8716 / 12
    return (width / (2 * tan(radians(20))), width / (2 * tan(radians(15))),
            inches * 0.4903 * 1.5 / 12)


def tool_path(name):
    return '/tvs/tools/' + name + '/'


def dims(numbers):
    return ' × '.join(map(str, numbers)) + ' mm'


def link(url, label, **attrs):
    extra = ''.join(f' {k}="{escape(str(v), quote=True)}"' for k, v in attrs.items())
    return f'<a href="{escape(url, quote=True)}"{extra}>{label}</a>'


def table(headings, rows):
    header = ''.join(f'<th scope="col">{s}</th>' for s in headings)
    body = ''.join('<tr><th scope="row">' + str(row[0]) + '</th>' +
                   ''.join(f'<td>{s}</td>' for s in row[1:]) + '</tr>' for row in rows)
    return f'<div class="scroll" tabindex="0"><table><thead><tr>{header}</tr></thead><tbody>{body}</tbody></table></div>'


class Guide:
    def __init__(self, lang, tool=None):
        self.lang = lang
        self.prefix = '/hi' if lang == 'hi' else ''
        self.tool = tool

    def t(self, en, hi):
        return hi if self.lang == 'hi' else en

    def source(self, key, label=None):
        src = DATA['sources'][key]
        attrs = {}  # One visible checked date across this snapshot.
        if key in ('vj', 'rd', 'fk', 'croma', 'amazon', 'label'):
            attrs['rel'] = 'sponsored nofollow'
        return link(src['url'], label or src['label'], **attrs)

    def refs(self, *keys):
        return '<div class="refs">' + ' · '.join(self.source(k) for k in keys) + '</div>'

    def more(self, tool):
        if self.tool:
            return ''
        return link(self.prefix + tool_path(tool), self.t(*TOOLS[tool]) + ' ↗', **{'class': 'more'})

    def diagram(self, name, alt, height):
        return (f'<img class="diagram {name}" width="560" height="{height}" loading="lazy" '
                f'src="/{ASSET}/{SKU}-{name}-{self.lang}.svg" alt="{escape(alt, quote=True)}">')

    def shell(self, head, switch, body):
        # Relative script/css paths allow the repository's file:// smoke test too.
        path = self.prefix + (tool_path(self.tool) if self.tool else MODEL)
        root = '../' * len(path.strip('/').split('/')) + ASSET
        styles = f'<link rel="stylesheet" href="{root}/home.css?v={REV}">'
        head = head.replace('</head>', styles + '</head>')
        top = (f'<nav class="topbar" aria-label="Coupon World"><a class="word" href="/">Coupon <b>World</b></a>'
               f'<a href="{self.prefix}/tvs/">{self.t("All TVs", "सभी TV")}</a>{switch}</nav>')
        return (head + '<body><main class="tv-home">' + top + body + '</main>'
                f'<script src="{root}/home.js?v={REV}" defer></script></body></html>')


def render(document_head, lang, language_switch, journey, shopping):
    from .sections import guide
    p = Guide(lang)
    return p.shell(document_head, language_switch, guide(p, shopping) + journey)


def publish(destination, rows):
    """No sitemap edits. Emit shared helpers only as part of the reviewed pilot."""
    from python.tv_picker import head, lang_switch, model_route
    from .sections import standalone
    from .diagrams import draw

    selected = [r for r in rows if r.get('code') == SKU and r.get('size') == DATA['size']]
    if len(selected) != 1:
        raise ValueError('Missing or duplicate K-55XR35M2 India catalogue row')
    if selected[0]['official'] != DATA['sources']['sony']['url']:
        raise ValueError('Check changed Sony India evidence before publication')
    if any(item['checked'] != DATE for item in DATA['sources'].values()):
        raise ValueError('Split the visible review date before mixing evidence dates')
    assets = destination / ASSET
    assets.mkdir(exist_ok=True, parents=True)
    (assets / 'home.css').write_text((ROOT / 'pilot.css').read_text(encoding='utf-8'), encoding='utf-8')
    scripts = [(ROOT / name).read_text(encoding='utf-8') for name in ('home.js', 'fit.js', 'cost.js')]
    (assets / 'home.js').write_text('\n'.join(scripts), encoding='utf-8')
    for lang in ('en', 'hi'):
        draw(assets, lang)
        routes = {r['code']: model_route(r, lang) for r in rows if r.get('code')}
        for key, titles in TOOLS.items():
            p = Guide(lang, key)
            route = tool_path(key)
            title = p.t(*titles) + p.t(' · TV planner India', ' · TV खरीदने की तैयारी')
            description = p.t('Plan your TV purchase using measured space and India model specifications.',
                              'अपने घर के माप और भारत वाले मॉडल की जानकारी से खरीदने से पहले जाँचें।')
            path = p.prefix + route
            h = head(title, title + ' · ' + description, path, noindex=True, lang=lang, base_path=route)
            markup = p.shell(h, lang_switch(route, lang), standalone(p, routes))
            target = destination / path.strip('/') / 'index.html'
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(markup, encoding='utf-8')
