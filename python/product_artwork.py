"""Consistent, honest image fallback. Never add artwork to Product schema."""
from html import escape

GENERIC_CAPTION = "Illustration · not a photo of this model"
AI_CAPTION = "AI-generated illustration · not a photo of this model"
PHOTO_CAPTION = "In-store photo taken by Coupon World · colour shown is one of the India options"
PHONE_ART = "/assets/phone-illustrations/original-generic-phone.svg"
TV_ART = "/assets/tv-illustrations/original-generic-tv.svg"
EARBUD_ART = "/assets/earbuds/original-generic-earbuds.svg"


def artwork_figure(path: str, css_class: str, *, size: int = 68) -> str:
    """Small static thumbnail; the caption carries the disclosure for all readers."""
    return (
        f'<figure class="{escape(css_class)}" style="margin:0">'
        f'<img src="{escape(path)}" alt="" width="{size}" height="{size}" loading="lazy" decoding="async">'
        f'<figcaption style="font-size:.72rem;line-height:1.35">{GENERIC_CAPTION}</figcaption></figure>'
    )
