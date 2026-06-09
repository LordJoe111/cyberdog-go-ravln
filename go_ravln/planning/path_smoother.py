"""Path smoothing helpers."""

from __future__ import annotations

from typing import List, Tuple

import numpy as np

from .risk_aware_los import RiskAwareLOS
from .risk_maps import RiskMaps


GridCell = Tuple[int, int]


def smooth_path(
    path: List[GridCell],
    occupancy: np.ndarray,
    risk_maps: RiskMaps,
    los_checker: RiskAwareLOS,
) -> List[GridCell]:
    if len(path) <= 2:
        return path
    smoothed = [path[0]]
    anchor_idx = 0
    while anchor_idx < len(path) - 1:
        next_idx = len(path) - 1
        while next_idx > anchor_idx + 1:
            if los_checker.check(path[anchor_idx], path[next_idx], occupancy, risk_maps.safety_mu, risk_maps.safety_sigma).accepted:
                break
            next_idx -= 1
        smoothed.append(path[next_idx])
        anchor_idx = next_idx
    return smoothed

