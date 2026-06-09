"""Risk-aware line-of-sight checks."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Iterable, List, Tuple

import numpy as np


@dataclass
class LOSResult:
    accepted: bool
    reason: str
    min_conservative_safety: float
    sampled_cells: List[Tuple[int, int]] = field(default_factory=list)


class RiskAwareLOS:
    def __init__(
        self,
        safety_threshold: float = 0.45,
        uncertainty_weight: float = 1.0,
        occupancy_threshold: float = 0.5,
        sample_step: float = 0.5,
    ) -> None:
        self.safety_threshold = safety_threshold
        self.uncertainty_weight = uncertainty_weight
        self.occupancy_threshold = occupancy_threshold
        self.sample_step = sample_step

    def check(
        self,
        start: Iterable[float],
        end: Iterable[float],
        occupancy: np.ndarray,
        safety_mu: np.ndarray,
        safety_sigma: np.ndarray,
    ) -> LOSResult:
        cells = self.sample_cells(start, end, occupancy.shape)
        if len(cells) == 0:
            return LOSResult(False, "empty_segment", 0.0, [])
        min_safety = 1.0
        for row, col in cells:
            if occupancy[row, col] >= self.occupancy_threshold:
                return LOSResult(False, "blocked_by_occupancy", 0.0, cells)
            conservative = float(safety_mu[row, col] - self.uncertainty_weight * safety_sigma[row, col])
            min_safety = min(min_safety, conservative)
            if conservative < self.safety_threshold:
                return LOSResult(False, "rejected_by_risk", min_safety, cells)
        return LOSResult(True, "accepted", min_safety, cells)

    def sample_cells(
        self,
        start: Iterable[float],
        end: Iterable[float],
        shape: Tuple[int, int],
    ) -> List[Tuple[int, int]]:
        s = np.asarray(list(start), dtype=np.float32)
        e = np.asarray(list(end), dtype=np.float32)
        dist = float(np.linalg.norm(e - s))
        steps = max(1, int(np.ceil(dist / max(self.sample_step, 1e-6))))
        rows = []
        for idx in range(steps + 1):
            p = s + (e - s) * (idx / steps)
            row = int(round(float(p[0])))
            col = int(round(float(p[1])))
            if 0 <= row < shape[0] and 0 <= col < shape[1]:
                cell = (row, col)
                if not rows or rows[-1] != cell:
                    rows.append(cell)
            else:
                return []
        return rows

