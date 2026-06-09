"""Motion cost model for WTRP frontier ordering."""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Iterable, Optional

import numpy as np

from go_ravln.frontier.frontier_dataclass import Frontier


@dataclass
class MotionCostConfig:
    length_weight: float = 1.0
    risk_weight: float = 1.0
    turn_weight: float = 0.2


class MotionCostModel:
    """Combines path length, risk cost, and turn cost."""

    def __init__(self, config: Optional[MotionCostConfig] = None) -> None:
        self.config = config or MotionCostConfig()

    def pair_cost(
        self,
        source_xy: Iterable[float],
        target: Frontier,
        previous_heading: Optional[float] = None,
    ) -> float:
        src = np.asarray(list(source_xy), dtype=np.float32)[:2]
        dst = target.xy
        delta = dst - src
        length = float(np.linalg.norm(delta))
        heading_cost = 0.0
        if previous_heading is not None and length > 1e-6:
            target_heading = math.atan2(float(delta[1]), float(delta[0]))
            heading_cost = abs(wrap_angle(target_heading - previous_heading))
        risk = float(target.risk_cost)
        target.path_cost = length
        target.turn_cost = heading_cost
        return (
            self.config.length_weight * length
            + self.config.risk_weight * risk
            + self.config.turn_weight * heading_cost
        )

    def path_segment_cost(
        self,
        source: Frontier | Iterable[float],
        target: Frontier,
        previous_heading: Optional[float] = None,
    ) -> float:
        if isinstance(source, Frontier):
            source_xy = source.xy
        else:
            source_xy = source
        return self.pair_cost(source_xy, target, previous_heading)


def wrap_angle(angle: float) -> float:
    return (angle + math.pi) % (2.0 * math.pi) - math.pi

