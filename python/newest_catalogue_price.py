"""Give every catalogue phone the newest exact price check on file.

The research catalogue was saved on 3 November. Later checks were shown on the
phone pages only, so a budget list could still name a phone whose newer price is
far above that budget. Nothing is estimated: a card takes the amount, memory
version, store and date of one recorded listing, or keeps what it had.
"""
from __future__ import annotations


# The saved catalogue names a colour or leaves out "5G"; the later check is under the phone's plain name.
SAME_PHONE = {
    "oppo|k13 turbo": "oppo|k13 turbo 5g",
    "realme|p4r 5g smartphone": "realme|p4r 5g",
    "realme|narzo 100 lite 5g thunder": "realme|narzo 100 lite 5g frost",
    "samsung|galaxy a06 5g light": "samsung|galaxy a06 5g",
    "samsung|galaxy f06 5g bahama": "samsung|galaxy f06 5g",
    "samsung|galaxy m17 5g mobile moonlight": "samsung|galaxy m17 5g",
    "samsung|galaxy m17 5g mobile sapphire": "samsung|galaxy m17 5g",
}


def refresh(cards: list[dict]) -> int:
    from python.mobile_query_answers import _latest_observation
    from python.phone_public_price_checks import SOLD_OUT
    changed = 0
    for card in cards:
        old = card.get("research_budget_reference")
        if not old:
            continue
        key = SAME_PHONE.get(card["model_key"], card["model_key"])
        new = _latest_observation(dict(card, model_key=key))["research_budget_reference"]
        if key in SOLD_OUT and new == old:
            # Seen sold out after this price: not a phone to suggest for a budget.
            del card["research_budget_reference"]
            changed += 1
            continue
        if new != old:
            card["research_budget_reference"] = new
            changed += 1
    return changed
