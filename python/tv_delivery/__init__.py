"""Purpose-built delivery notes for two kinds of TV purchase, never generic claims."""
from pathlib import Path

_FILES = Path(__file__).parent


def route_check(row, lang):
    if row.get('code') == 'KD-32W835' and int(row.get('size', 0)) == 32:
        lang = 'hi' if lang == 'hi' else 'en'
        return (_FILES / f'car-{lang}.inc').read_text(encoding='utf-8')
    if row.get('code') == 'L75MC-IN' and int(row.get('size', 0)) == 75:
        lang = 'hi' if lang == 'hi' else 'en'
        return (_FILES / f'slot-{lang}.inc').read_text(encoding='utf-8')
    if row.get('route') == '/tvs/india-20/tv22/' and row.get('brand') == 'Acerpure' and int(row.get('size', 0)) == 100 and lang == 'en':
        return (_FILES / 'large-en.inc').read_text(encoding='utf-8')
    return ''
