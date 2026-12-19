"""Production renderer for the approved K-55XR35M2 bilingual pilot."""
from pathlib import Path

_ROOT = Path(__file__).parent


def render(document_head, lang, language_switch, journey, shopping):
    """Keep the standard metadata, navigation and retailer links intact."""
    lang = 'hi' if lang == 'hi' else 'en'
    title = 'सभी TV' if lang == 'hi' else 'All TVs'
    hub = '/hi/tvs/' if lang == 'hi' else '/tvs/'
    css = (_ROOT / 'pilot.css').read_text(encoding='utf-8')
    article = (_ROOT / f'page-{lang}.inc').read_text(encoding='utf-8')
    cost = (_ROOT / f'cost-{lang}.inc').read_text(encoding='utf-8')
    retailer_anchor = f'<section class="panel" id="{lang}-compare">'
    article = article.replace('</section>' + retailer_anchor, cost + '</section>' + retailer_anchor, 1)
    script = '\n'.join((_ROOT / name).read_text(encoding='utf-8') for name in ('fit.js', 'cost.js'))
    styled_head = document_head.replace('</head>', f'<style>{css}</style></head>', 1)
    return (
        styled_head + '<body><main><nav class="site-pilot-nav" aria-label="Coupon World">'
        f'<a href="/">Coupon World</a> · <a href="{hub}">{title}</a> · {language_switch}</nav>'
        + article + journey + shopping + f'</main><script>{script}</script></body></html>'
    )
