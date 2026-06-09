"""Training loss placeholders for the Neural Lazy-Theta* route."""

from __future__ import annotations

from typing import Dict


def describe_required_losses() -> Dict[str, str]:
    return {
        "path_band_supervision": "Encourage low guide cost and high safety along expert path tubes.",
        "differentiable_segment_consistency": "Align learned heuristic with physical segment costs.",
        "closed_set_supervision": "Match predicted expansion priors to Lazy-Theta* closed sets.",
    }

