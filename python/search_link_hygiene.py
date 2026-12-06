"""Publish research searches as same-page fragments, not separate crawl URLs."""
from html import escape, unescape
import re
from urllib.parse import parse_qsl, urlencode, urlsplit

SEARCH_HREF = re.compile(r"""(<a\b(?:"[^"]*"|'[^']*'|[^'"<>])*?\s+href\s*=\s*)(["'])(/\?[^"']+)\2""", re.IGNORECASE)
SEARCH_FRAGMENT = "#mobileResearchSearch?"


def rewrite_research_links(markup):
    count = 0

    def rewrite(match):
        nonlocal count
        target = urlsplit(unescape(match[3]))
        query = parse_qsl(target.query, keep_blank_values=True)
        if target.fragment not in ("", "mobileResearchSearch") or len(query) != 1 or query[0][0] != "q":
            return match[0]
        count += 1
        term = query[0][1].strip()
        if not term or term == "{search_term_string}":
            link = "/#mobileResearchSearch"
        else:
            link = "/" + SEARCH_FRAGMENT + urlencode({"q": term})
        return f"{match[1]}{match[2]}{escape(link, quote=True)}{match[2]}"
    return SEARCH_HREF.sub(rewrite, markup), count
