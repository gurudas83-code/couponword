"""Draw the picture on each TV size page: width, height, diagonal and seat distance.

Every TV is drawn to one scale beside a 165 cm adult, so the sizes can be compared
across pages. Figures are the ones the page itself states. Run by hand after a
change; the pictures are committed. Needs playwright and Pillow.
    python scripts/draw_tv_sizes.py
"""
import io
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from python.box_pages import SEAT, TV_SIZES, screen  # noqa: E402

SCALE, FLOOR, ADULT, INK, LINE = 3.9, 700, 165, "#16233a", "#1b62d1"


def svg(inch: int, hi: bool) -> str:
    wide, tall = screen(inch)
    w, h = wide * SCALE, tall * SCALE
    person = ADULT * SCALE
    x = 90 + (760 - w) / 2
    y = FLOOR - 58 * SCALE - h if h < 250 else FLOOR - 48 * SCALE - h
    cm, feet = ("सेमी", "फ़ुट") if hi else ("cm", "ft")
    title = f"{inch} इंच TV कितना बड़ा होता है" if hi else f"How big is a {inch}-inch TV?"
    seat = f"सोफ़े से दूरी: {SEAT[inch]} {feet}" if hi else f"Sit about {SEAT[inch]} {feet} away"
    note = "नाप सिर्फ़ स्क्रीन की है, फ़्रेम अलग" if hi else "Picture only; the frame adds a little"
    adult = f"{ADULT} {cm}"
    px, head = 1010, 38
    top = FLOOR - person
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="900" viewBox="0 0 1200 900" font-family="Inter,'Noto Sans Devanagari',sans-serif" fill="{INK}">
<defs><marker id="a" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0 10 5 0 10z" fill="{LINE}"/></marker></defs>
<rect width="1200" height="900" fill="#f5f8fd"/><rect y="{FLOOR}" width="1200" height="200" fill="#e3e9f3"/>
<text x="60" y="88" font-size="58" font-weight="800">{title}</text>
<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="#0d1626"/>
<line x1="{x+14}" y1="{y+h-14}" x2="{x+w-14}" y2="{y+14}" stroke="#7fb0ff" stroke-width="4" stroke-dasharray="14 10"/>
<rect x="{x+w/2-72}" y="{y+h/2-40}" width="144" height="80" rx="12" fill="#0d1626"/><text x="{x+w/2}" y="{y+h/2+21}" font-size="60" font-weight="800" fill="#fff" text-anchor="middle">{inch}″</text>
<line x1="{x}" y1="{y+h+34}" x2="{x+w}" y2="{y+h+34}" stroke="{LINE}" stroke-width="5" marker-start="url(#a)" marker-end="url(#a)"/>
<text x="{x+w/2}" y="{y+h+96}" font-size="52" font-weight="800" text-anchor="middle">{wide} {cm}</text>
<line x1="{x-30}" y1="{y}" x2="{x-30}" y2="{y+h}" stroke="{LINE}" stroke-width="5" marker-start="url(#a)" marker-end="url(#a)"/>
<text transform="translate({x-50} {y+h/2}) rotate(-90)" font-size="52" font-weight="800" text-anchor="middle">{tall} {cm}</text>
<g fill="#93a5c1"><circle cx="{px}" cy="{top+head}" r="{head}"/><path d="M{px-62} {top+270}V{top+140}a52 52 0 0 1 52-52h20a52 52 0 0 1 52 52v130a16 16 0 0 1-30 0V{top+160}h-4V{FLOOR-14}a18 18 0 0 1-26 10v-230h-4v230a18 18 0 0 1-26-10V{top+160}h-4v110a16 16 0 0 1-30 0z"/></g>
<text x="{px}" y="{FLOOR+52}" font-size="40" font-weight="600" text-anchor="middle">{adult}</text>
<text x="60" y="{FLOOR+104}" font-size="54" font-weight="800" fill="{LINE}">{seat}</text>
<text x="60" y="{FLOOR+164}" font-size="40">{note}</text>
<text x="1140" y="{FLOOR+164}" font-size="36" font-weight="600" text-anchor="end" fill="#50617c">coupon-world.in</text></svg>'''


def main() -> None:
    from PIL import Image
    from playwright.sync_api import sync_playwright
    out = ROOT / "assets/tv-size"
    out.mkdir(exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 1200, "height": 900})
        for inch in TV_SIZES:
            for hi in (False, True):
                page.set_content(f'<body style="margin:0">{svg(inch, hi)}')
                shot = Image.open(io.BytesIO(page.screenshot())).convert("RGB")
                shot.save(out / f"{inch}-inch-tv-size-in-cm{'-hindi' if hi else ''}.webp", quality=84, method=6)
        browser.close()


if __name__ == "__main__":
    main()
