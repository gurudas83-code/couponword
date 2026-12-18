"""Per-question weights for the 30k scoring factors (proposal, not wired to pages).

The ₹30,000 guide scores eight maker-sourced factors out of 1000 points
(hindi_unified_30k.score_components). A battery or gaming question should not
reuse those all-round weights unchanged, so each category re-scales the same
eight factors. The facts and their thresholds stay identical; only the share
of the total changes. Unconfirmed facts still earn 0.
"""
from __future__ import annotations

# Order matches score_components(): processor, display, camera, battery,
# charging, security, RAM, storage. Each row sums to 1000.
WEIGHTS = {
    "all_round": (250, 150, 150, 150, 100, 100, 60, 40),
    "battery":   (150, 100, 100, 300, 150, 100, 60, 40),
    "camera":    (150, 150, 350, 120, 80, 80, 40, 30),
    "gaming":    (350, 200, 40, 120, 100, 50, 100, 40),
    "ram":       (250, 100, 50, 120, 80, 100, 200, 100),
}


def rescore(parts, category: str):
    """Return (total out of 10, re-weighted parts) for one phone's factors."""
    weights = WEIGHTS[category]
    if len(parts) != len(weights):
        raise ValueError("score_components changed shape; update WEIGHTS")
    out = []
    for (label, points, maximum, reason), weight in zip(parts, weights):
        share = points / maximum if maximum else 0
        out.append((label, round(share * weight, 1), weight, reason))
    return round(sum(p for _, p, _, _ in out) / 100, 1), tuple(out)
