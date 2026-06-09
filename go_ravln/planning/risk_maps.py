"""Planning risk map container."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np


@dataclass
class RiskMaps:
    guide_cost: np.ndarray
    safety_mu: np.ndarray
    safety_sigma: np.ndarray
    metadata: dict | None = None

    @classmethod
    def safe_defaults(cls, occupancy: np.ndarray) -> "RiskMaps":
        shape = occupancy.shape
        guide_cost = np.ones(shape, dtype=np.float32)
        guide_cost = guide_cost + occupancy.astype(np.float32) * 100.0
        safety_mu = np.clip(1.0 - occupancy.astype(np.float32), 0.0, 1.0)
        safety_sigma = np.zeros(shape, dtype=np.float32)
        return cls(guide_cost, safety_mu, safety_sigma, {"source": "safe_defaults"})

