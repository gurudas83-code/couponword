"""Consolidate the existing GA4 property in the compiled public site."""
from pathlib import Path
import re

STARTER = "/assets/pilot-analytics.js?v=site-20261206"
GA_CONFIG = re.compile(r"""gtag\(\s*['"]config['"]\s*,\s*['"](G-[A-Z0-9]{6,20})['"]""")
SCRIPTS = re.compile(r"<script\b([^>]*)>(.*?)</script\s*>", re.I | re.S)
LEGACY_SRC = re.compile(r"""\bsrc=["'](?:https://www\.googletagmanager\.com/gtag/js\?id=G-[A-Z0-9]+|/assets/(?:pilot|discovery)-analytics\.js(?:\?[^"']*)?)["']""", re.I)
HTML_CONTENT = re.compile(r"<body\b", re.I)
META_REFRESH = re.compile(r"""<meta\b[^>]*\bhttp-equiv\s*=\s*["']?refresh\b""", re.I)
CANONICAL = re.compile(r"""<link\b[^>]*\brel\s*=\s*["']canonical["']""", re.I)
HEAD_END = re.compile(r"</head\s*>", re.I)


def inject(output: Path) -> int:
    """Apply one consent-gated tag to public content, not redirects or site verification."""
    home = (output / "index.html").read_text(encoding="utf-8")
    props = set(GA_CONFIG.findall(home))
    props.update(re.findall(r'data-cw-ga-id="(G-[A-Z0-9]{6,20})"', home))
    if len(props) != 1:
        raise ValueError("Expected one configured homepage GA4 property")
    ga_id = props.pop()

    def strip_old(match: re.Match) -> str:
        attrib, source = match.groups()
        ids = set(GA_CONFIG.findall(source))
        if ids and ids != {ga_id}:
            raise ValueError("Unexpected additional analytics property")
        return "" if LEGACY_SRC.search(attrib) or ids else match.group()

    count = 0
    for page in sorted(output.rglob("*.html")):
        markup = page.read_text(encoding="utf-8")
        transformed = SCRIPTS.sub(strip_old, markup)
        transformed = transformed.replace("<!-- Google tag (gtag.js) -->", "")
        if (HTML_CONTENT.search(markup) and CANONICAL.search(markup)
                and not META_REFRESH.search(markup)):
            if len(HEAD_END.findall(transformed)) != 1:
                raise ValueError(f"Unexpected HTML head in {page.relative_to(output)}")
            tag = f'<script defer src="{STARTER}" data-cw-ga-id="{ga_id}"></script>'
            transformed = HEAD_END.sub(tag + "</head>", transformed, count=1)
            count += 1
        if transformed != markup:
            page.write_text(transformed, encoding="utf-8")
    return count
